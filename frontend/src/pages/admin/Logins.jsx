import { LogOut } from "lucide-react";
import { useEffect, useState } from "react";
import { Message, formatStamp } from "../../components/ui.jsx";
import { adminEndSession, adminLogins } from "../../lib/api.js";
import { DataTable, Loading, Panel } from "./shared.jsx";

const EVENT_TONE = { login: "tone-ok", logout: "", failed: "tone-warn", locked: "tone-danger" };

export default function Logins() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState("");

  const load = () => {
    adminLogins().then(setData).catch(setError);
  };
  useEffect(load, []);

  if (!data) return <Loading error={error} reload={load} />;

  const end = async (row) => {
    try {
      const result = await adminEndSession(row.handle);
      setData({ ...data, sessions: result.sessions });
      setMessage("");
    } catch (failure) {
      setMessage(failure.message);
    }
  };

  const sessionColumns = [
    { key: "username", label: "User" },
    { key: "device", label: "Device" },
    { key: "created_at", label: "Started", render: (row) => <span className="text-xs">{formatStamp(row.created_at)}</span> },
    { key: "expires_at", label: "Expires", render: (row) => <span className="text-xs">{formatStamp(row.expires_at)}</span> },
    {
      key: "end",
      label: "",
      render: (row) => (
        <button type="button" onClick={() => end(row)} className="chip cursor-pointer">
          <LogOut size={13} />
          End session
        </button>
      ),
    },
  ];

  const historyColumns = [
    { key: "ts", label: "Time", render: (row) => <span className="text-xs">{formatStamp(row.ts)}</span> },
    { key: "username", label: "User", render: (row) => row.username || "-" },
    { key: "event", label: "Event", render: (row) => <span className={`chip ${EVENT_TONE[row.event] || ""}`}>{row.event}</span> },
    { key: "device", label: "Device", render: (row) => <span className="text-xs text-muted">{row.device}</span> },
  ];

  return (
    <div className="space-y-4">
      <Panel title="Signed-in sessions" note="Ending a session signs that person out straight away.">
        <div className="mb-3">
          <Message tone="danger">{message}</Message>
        </div>
        <DataTable columns={sessionColumns} rows={data.sessions} empty="Nobody is signed in." rowKey={(row) => row.handle} />
      </Panel>
      <Panel title="Login history">
        <DataTable columns={historyColumns} rows={data.rows} empty="No logins yet." />
      </Panel>
    </div>
  );
}
