from itertools import combinations

import networkx as nx

from app.services.interactions import SEVERITY_RANK, count_by_severity
from app.services.overview import load_medicines, load_patient
from app.services.safety import collect_alerts


def build_graph(conn, patient_id):
    patient = load_patient(conn, patient_id)
    if patient is None:
        return None

    medicines = load_medicines(conn, patient_id)
    alerts = collect_alerts(conn, patient, medicines)

    graph = nx.Graph()
    for med in medicines:
        graph.add_node(med["pm_id"])

    for alert in alerts:
        if alert["kind"] not in ("interaction", "duplicate"):
            continue
        for first, second in combinations(alert["pm_ids"], 2):
            current = graph.get_edge_data(first, second)
            if current and SEVERITY_RANK[current["alert"]["severity"]] >= SEVERITY_RANK[alert["severity"]]:
                continue
            graph.add_edge(first, second, alert=alert)

    component_of = {}
    for index, members in enumerate(nx.connected_components(graph)):
        for node in members:
            component_of[node] = index

    worst = {}
    for alert in alerts:
        for pm_id in alert["pm_ids"]:
            if SEVERITY_RANK[alert["severity"]] > SEVERITY_RANK.get(worst.get(pm_id), 0):
                worst[pm_id] = alert["severity"]

    profile_count = {}
    for alert in alerts:
        if alert["kind"] not in ("interaction", "duplicate"):
            profile_count[alert["pm_ids"][0]] = profile_count.get(alert["pm_ids"][0], 0) + 1

    nodes = [
        {
            "id": med["pm_id"],
            "brand": med["brand"],
            "salt": med["salt"],
            "strength": med["strength"],
            "connections": graph.degree(med["pm_id"]),
            "top_severity": worst.get(med["pm_id"]),
            "profile_alerts": profile_count.get(med["pm_id"], 0),
            "group": component_of[med["pm_id"]],
        }
        for med in medicines
    ]

    edges = []
    for first, second, data in graph.edges(data=True):
        alert = data["alert"]
        edges.append(
            {
                "id": f"{alert['id']}:{first}-{second}",
                "source": first,
                "target": second,
                "severity": alert["severity"],
                "kind": alert["kind"],
                "medicines": alert["medicines"] if alert["kind"] == "interaction" else [
                    next(m["brand"] for m in medicines if m["pm_id"] == first),
                    next(m["brand"] for m in medicines if m["pm_id"] == second),
                ],
                "salts": alert["salts"],
                "effect": alert["effect"],
                "advice": alert["advice"],
                "organs": alert["organs"],
                "confidence": alert["confidence"],
            }
        )
    edges.sort(key=lambda e: (-SEVERITY_RANK[e["severity"]], e["medicines"]))

    busiest = max(nodes, key=lambda n: n["connections"], default=None)
    return {
        "nodes": nodes,
        "edges": edges,
        "profile_alerts": [a for a in alerts if a["kind"] not in ("interaction", "duplicate")],
        "summary": {
            "medicines": len(nodes),
            "connections": len(edges),
            "severity_counts": count_by_severity(edges),
            "most_connected": busiest["brand"] if busiest and busiest["connections"] > 0 else None,
        },
    }
