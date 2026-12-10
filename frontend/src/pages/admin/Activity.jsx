import { Download } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Message, formatStamp } from "../../components/ui.jsx";
import { adminActivity, adminActivityCsv } from "../../lib/api.js";
import { DataTable, Panel, fieldSmall } from "./shared.jsx";

export default function Activity() {
  const [filters, setFilters] = useState({ user_id: "", action: "", date_from: "", date_to: "" });
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  const params = useCallback(() => {
    const out = {};
    Object.entries(filters).forEach(([key, value]) => {
      if (value) out[key] = value;
    });
    return out;
  }, [filters]);

  useEffect(() => {
    const timer = setTimeout(() => {
      adminActivity(params())
        .then((data) => {
          setRows(data.rows);
          setError("");
        })
        .catch((failure) => setError(failure.message));
    }, 250);
    return () => clearTimeout(timer);
  }, [params]);

  const set = (key) => (event) => setFilters({ ...filters, [key]: event.target.value });

  const columns = [
    { key: "ts", label: "Time", render: (row) => <span className="text-xs">{formatStamp(row.ts)}</span> },
    { key: "username", label: "User", render: (row) => row.username || "-" },
    { key: "action", label: "Action", render: (row) => <span className="chip">{row.action}</span> },
    { key: "target", label: "Detail", render: (row) => <span className="text-xs text-muted">{row.target}</span> },
    { key: "result", label: "Result" },
  ];

  return (
    <Panel
      title="Activity log"
      note="Every sign-in, upload, check and admin action is recorded here."
      action={
        <button type="button" onClick={() => adminActivityCsv(params()).catch((failure) => setError(failure.message))} className="chip cursor-pointer">
          <Download size={13} />
          Download CSV
        </button>
      }
    >
      <div className="mb-4 flex flex-wrap gap-3">
        <input value={filters.user_id} onChange={set("user_id")} inputMode="numeric" placeholder="User ID" aria-label="User ID" className={`${fieldSmall} max-w-[8rem]`} />
        <input value={filters.action} onChange={set("action")} placeholder="Action, e.g. login" aria-label="Action" className={`${fieldSmall} max-w-[12rem]`} />
        <input type="date" value={filters.date_from} onChange={set("date_from")} aria-label="From date" className={`${fieldSmall} max-w-[10rem]`} />
        <input type="date" value={filters.date_to} onChange={set("date_to")} aria-label="To date" className={`${fieldSmall} max-w-[10rem]`} />
      </div>
      <div className="mb-3">
        <Message tone="danger">{error}</Message>
      </div>
      {rows ? <DataTable columns={columns} rows={rows} empty="No activity matches." /> : <div className="skeleton h-40" />}
    </Panel>
  );
}
