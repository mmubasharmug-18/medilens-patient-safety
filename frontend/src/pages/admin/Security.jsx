import { Message, formatStamp } from "../../components/ui.jsx";
import { adminSecurity } from "../../lib/api.js";
import { useFetch } from "../../lib/hooks.js";
import { DataTable, Loading, Panel } from "./shared.jsx";

export default function Security() {
  const { data, error, reload } = useFetch(() => adminSecurity());
  if (!data) return <Loading error={error} reload={reload} />;
  const columns = [
    { key: "ts", label: "Time", render: (row) => <span className="text-xs">{formatStamp(row.ts)}</span> },
    { key: "kind", label: "Event", render: (row) => <span className="chip">{row.kind.replaceAll("_", " ")}</span> },
    { key: "username", label: "Account", render: (row) => row.username || "-" },
    { key: "actor", label: "Done by", render: (row) => row.actor || "-" },
    { key: "detail", label: "Detail", render: (row) => <span className="text-xs text-muted">{row.detail}</span> },
  ];
  return (
    <Panel title="Security events" note="Lockouts, password changes, reset codes, role changes and every time an admin opened a user's data.">
      <DataTable columns={columns} rows={data.rows} empty="No security events yet." />
    </Panel>
  );
}
