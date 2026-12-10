import { motion } from "framer-motion";

const WIDTH = 760;
const HEIGHT = 560;
const CENTER_X = WIDTH / 2;
const CENTER_Y = HEIGHT / 2 - 5;
const RADIUS = 175;

const COLORS = {
  major: "var(--danger)",
  moderate: "var(--warn)",
  minor: "var(--ok)",
};
const WIDTHS = { major: 5, moderate: 3.5, minor: 2.5 };

function place(nodes) {
  const ordered = [...nodes].sort((a, b) => a.group - b.group || a.brand.localeCompare(b.brand));
  const positions = {};
  ordered.forEach((node, index) => {
    if (ordered.length === 1) {
      positions[node.id] = { x: CENTER_X, y: CENTER_Y, cos: 0, sin: 1 };
      return;
    }
    const angle = -Math.PI / 2 + (index * 2 * Math.PI) / ordered.length;
    positions[node.id] = {
      x: CENTER_X + RADIUS * Math.cos(angle),
      y: CENTER_Y + RADIUS * Math.sin(angle),
      cos: Math.cos(angle),
      sin: Math.sin(angle),
    };
  });
  return positions;
}

function anchorFor(cos) {
  if (cos > 0.3) return "start";
  if (cos < -0.3) return "end";
  return "middle";
}

export default function InteractionGraph({ nodes, edges, selected, onSelect }) {
  const positions = place(nodes);

  const activeEdges = new Set();
  const activeNodes = new Set();
  if (selected && selected.type === "edge") {
    const edge = edges.find((entry) => entry.id === selected.id);
    if (edge) {
      activeEdges.add(edge.id);
      activeNodes.add(edge.source);
      activeNodes.add(edge.target);
    }
  }
  if (selected && selected.type === "node") {
    activeNodes.add(selected.id);
    edges.forEach((edge) => {
      if (edge.source === selected.id || edge.target === selected.id) {
        activeEdges.add(edge.id);
        activeNodes.add(edge.source);
        activeNodes.add(edge.target);
      }
    });
  }
  const dimming = Boolean(selected);

  return (
    <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="group" aria-label="Interaction graph of the current medicines" className="h-auto w-full">
      <g>
        {edges.map((edge, index) => {
          const from = positions[edge.source];
          const to = positions[edge.target];
          const active = !dimming || activeEdges.has(edge.id);
          return (
            <g key={edge.id}>
              <motion.line
                x1={from.x}
                y1={from.y}
                x2={to.x}
                y2={to.y}
                strokeLinecap="round"
                style={{ stroke: COLORS[edge.severity], strokeWidth: WIDTHS[edge.severity] }}
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{ pathLength: 1, opacity: active ? 0.95 : 0.14 }}
                transition={{ duration: 0.7, delay: 0.1 + index * 0.06 }}
              />
              <line
                x1={from.x}
                y1={from.y}
                x2={to.x}
                y2={to.y}
                strokeWidth={22}
                stroke="transparent"
                strokeLinecap="round"
                className="cursor-pointer"
                onClick={() => onSelect({ type: "edge", id: edge.id })}
              >
                <title>
                  {edge.medicines.join(" and ")}: {edge.severity}
                </title>
              </line>
            </g>
          );
        })}
      </g>

      <g>
        {nodes.map((node, index) => {
          const point = positions[node.id];
          const active = !dimming || activeNodes.has(node.id);
          const ring = node.top_severity ? COLORS[node.top_severity] : "var(--line)";
          const labelX = point.x + point.cos * 44;
          const labelY = point.y + point.sin * 44 + (point.sin > 0.5 ? 10 : point.sin < -0.5 ? -4 : 4);
          return (
            <motion.g
              key={node.id}
              initial={{ opacity: 0, scale: 0.6 }}
              animate={{ opacity: active ? 1 : 0.35, scale: 1 }}
              transition={{ duration: 0.45, delay: index * 0.05 }}
              style={{ transformOrigin: `${point.x}px ${point.y}px` }}
              className="cursor-pointer"
              onClick={() => onSelect({ type: "node", id: node.id })}
              tabIndex={0}
              role="button"
              aria-label={`${node.brand}, ${node.connections} connections`}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  onSelect({ type: "node", id: node.id });
                }
              }}
            >
              <circle cx={point.x} cy={point.y} r={31} style={{ fill: "var(--page)" }} />
              <circle cx={point.x} cy={point.y} r={31} style={{ fill: "var(--well-bg)", stroke: ring, strokeWidth: 3 }} />
              <text x={point.x} y={point.y + 6} textAnchor="middle" className="fill-ink text-[18px] font-extrabold">
                {node.brand.charAt(0)}
              </text>
              <text x={labelX} y={labelY} textAnchor={anchorFor(point.cos)} className="fill-ink text-[15px] font-bold">
                {node.brand}
              </text>
              <text x={labelX} y={labelY + 16} textAnchor={anchorFor(point.cos)} className="fill-muted text-[12px] font-medium">
                {node.salt}
              </text>
            </motion.g>
          );
        })}
      </g>
    </svg>
  );
}
