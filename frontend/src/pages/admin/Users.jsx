import { Check, Copy, KeyRound, Lock, Plus, Search, ShieldOff, Trash2, UserCheck, UserCog } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Message, TextField, formatStamp } from "../../components/ui.jsx";
import {
  adminCreateUser,
  adminDeleteUser,
  adminUserAction,
  adminUserDetail,
  adminUsers,
} from "../../lib/api.js";
import { useAuth } from "../../lib/auth.jsx";
import { DataTable, Panel, fieldSmall } from "./shared.jsx";

const STATUS_TONE = { active: "tone-ok", locked: "tone-warn", disabled: "tone-danger" };

function Detail({ detail, onClose }) {
  return (
    <Panel
      title={`${detail.user.name} (${detail.user.username})`}
      note="Read only. Passwords are never shown to anyone. This view was written to the security log and the user can see it."
      action={
        <button type="button" onClick={onClose} className="chip cursor-pointer">
          Close
        </button>
      }
    >
      <div className="grid gap-4 lg:grid-cols-2">
        {detail.profiles.map((profile) => (
          <div key={profile.id} className="well p-4">
            <p className="text-sm font-extrabold">
              {profile.name} <span className="font-medium text-muted">{profile.age} years, {profile.sex}</span>
            </p>
            <p className="mt-2 text-xs text-muted">Conditions: {profile.conditions.join(", ") || "none"}</p>
            <p className="text-xs text-muted">Allergies: {profile.allergies.join(", ") || "none"}</p>
            <p className="mt-2 text-xs font-bold">Medicines ({profile.medicines.length})</p>
            <p className="text-xs text-muted">{profile.medicines.join(", ") || "none"}</p>
            <p className="mt-2 text-xs font-bold">Alerts ({profile.alert_count})</p>
            <ul className="text-xs text-muted">
              {profile.alerts.slice(0, 5).map((alert, index) => (
                <li key={index}>
                  {alert.severity}: {alert.title}
                </li>
              ))}
            </ul>
            <p className="mt-2 text-xs text-muted">Lab results saved: {profile.labs.length}</p>
          </div>
        ))}
        <div className="well p-4">
          <p className="text-sm font-extrabold">Uploaded reports and photos</p>
          <ul className="mt-2 space-y-1 text-xs text-muted">
            {detail.uploads.length === 0 && <li>None</li>}
            {detail.uploads.map((row, index) => (
              <li key={index}>
                {formatStamp(row.ts)}: {row.action} {row.target}
              </li>
            ))}
          </ul>
        </div>
        <div className="well p-4">
          <p className="text-sm font-extrabold">Assistant questions</p>
          <ul className="mt-2 space-y-1 text-xs text-muted">
            {detail.assistant_history.length === 0 && <li>None</li>}
            {detail.assistant_history.map((row, index) => (
              <li key={index}>
                {formatStamp(row.ts)}: {row.question}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </Panel>
  );
}

export default function Users() {
  const { user: me } = useAuth();
  const [rows, setRows] = useState(null);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("");
  const [detail, setDetail] = useState(null);
  const [message, setMessage] = useState({ tone: "ok", text: "" });
  const [form, setForm] = useState(null);
  const [codeInfo, setCodeInfo] = useState(null);
  const [copied, setCopied] = useState(false);

  const load = useCallback(() => {
    adminUsers({ q: query, status })
      .then((data) => setRows(data.users))
      .catch((failure) => setMessage({ tone: "danger", text: failure.message }));
  }, [query, status]);

  useEffect(() => {
    const timer = setTimeout(load, 200);
    return () => clearTimeout(timer);
  }, [load]);

  const act = async (action, label) => {
    setMessage({ tone: "ok", text: "" });
    try {
      const result = await action();
      if (result && result.users) setRows(result.users);
      else load();
      if (label) setMessage({ tone: "ok", text: label });
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const reset = async (row) => {
    try {
      const result = await adminUserAction(row.id, "reset-code");
      setCopied(false);
      setCodeInfo({ username: row.username, code: result.code, hours: result.valid_hours });
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const copyCode = async () => {
    try {
      await navigator.clipboard.writeText(codeInfo.code);
      setCopied(true);
    } catch (failure) {
      setCopied(false);
    }
  };

  const open = async (row) => {
    try {
      setDetail(await adminUserDetail(row.id));
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const create = async (event) => {
    event.preventDefault();
    try {
      const result = await adminCreateUser(form);
      setRows(result.users);
      setForm(null);
      setMessage({ tone: "ok", text: "User created." });
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const columns = [
    {
      key: "name",
      label: "User",
      render: (row) => (
        <span>
          <span className="font-bold">{row.name}</span>
          <span className="block text-xs text-muted">
            #{row.id} {row.username}
          </span>
        </span>
      ),
    },
    { key: "role", label: "Role", render: (row) => <span className="chip">{row.role}</span> },
    { key: "status", label: "Status", render: (row) => <span className={`chip ${STATUS_TONE[row.status]}`}>{row.status}</span> },
    { key: "created_at", label: "Created", render: (row) => <span className="text-xs">{formatStamp(row.created_at)}</span> },
    { key: "last_login", label: "Last login", render: (row) => <span className="text-xs">{formatStamp(row.last_login)}</span> },
    { key: "profiles", label: "Profiles", render: (row) => `${row.profiles} / ${row.medicines} meds` },
    {
      key: "actions",
      label: "Actions",
      render: (row) => {
        const self = row.id === me.id;
        return (
          <span className="flex flex-wrap gap-1.5">
            <button type="button" onClick={() => open(row)} className="chip cursor-pointer" title="View details">
              <Search size={13} />
              View
            </button>
            {row.status === "locked" && (
              <button type="button" onClick={() => act(() => adminUserAction(row.id, "unlock"), "Account unlocked.")} className="chip cursor-pointer">
                <Lock size={13} />
                Unlock
              </button>
            )}
            {!self && row.status !== "disabled" && (
              <button type="button" onClick={() => act(() => adminUserAction(row.id, "disable"), "User disabled.")} className="chip cursor-pointer">
                <ShieldOff size={13} />
                Disable
              </button>
            )}
            {!self && row.status === "disabled" && (
              <button type="button" onClick={() => act(() => adminUserAction(row.id, "enable"), "User enabled.")} className="chip cursor-pointer">
                <UserCheck size={13} />
                Enable
              </button>
            )}
            {!self && (
              <button
                type="button"
                onClick={() => act(() => adminUserAction(row.id, "role", { role: row.role === "admin" ? "user" : "admin" }), "Role changed.")}
                className="chip cursor-pointer"
              >
                <UserCog size={13} />
                Make {row.role === "admin" ? "user" : "admin"}
              </button>
            )}
            <button type="button" onClick={() => reset(row)} className="chip cursor-pointer">
              <KeyRound size={13} />
              Reset code
            </button>
            {!self && (
              <button
                type="button"
                onClick={() => {
                  if (window.confirm(`Delete ${row.username} and all their data?`)) act(() => adminDeleteUser(row.id), "User deleted.");
                }}
                className="chip cursor-pointer !text-danger"
              >
                <Trash2 size={13} />
                Delete
              </button>
            )}
          </span>
        );
      },
    },
  ];

  return (
    <div className="space-y-4">
      {codeInfo && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4" role="dialog" aria-modal="true" aria-label="Reset code">
          <div className="glass-card w-full max-w-md p-6">
            <h2 className="text-lg font-extrabold">Reset code for {codeInfo.username}</h2>
            <p className="mt-3 select-all rounded-xl border border-[var(--line)] px-4 py-3 text-center font-mono text-2xl font-extrabold tracking-widest">
              {codeInfo.code}
            </p>
            <p className="mt-3 text-sm leading-relaxed text-muted">
              Give this code to the user. It works once and expires in {codeInfo.hours} hours. The user opens the sign in page, taps the Forgot password tab and
              enters the username, this code and a new password. The code is not shown again.
            </p>
            <div className="mt-5 flex flex-wrap gap-3">
              <button type="button" onClick={copyCode} className="btn-accent cursor-pointer">
                {copied ? <Check size={16} /> : <Copy size={16} />}
                {copied ? "Copied" : "Copy code"}
              </button>
              <button type="button" onClick={() => setCodeInfo(null)} className="chip cursor-pointer">
                Close
              </button>
            </div>
          </div>
        </div>
      )}
      {detail && <Detail detail={detail} onClose={() => setDetail(null)} />}
      <Panel
        title="Users"
        note="Admins see user IDs and account details, never passwords. Use Reset code if someone forgets theirs."
        action={
          <button type="button" onClick={() => setForm(form ? null : { username: "", name: "", password: "", role: "user" })} className="btn-accent cursor-pointer">
            <Plus size={16} />
            New user
          </button>
        }
      >
        {form && (
          <form onSubmit={create} className="well mb-4 grid gap-3 p-4 md:grid-cols-2">
            <TextField id="nu-name" label="Name" value={form.name} onChange={(value) => setForm({ ...form, name: value })} maxLength={60} />
            <TextField id="nu-user" label="Username" value={form.username} onChange={(value) => setForm({ ...form, username: value })} maxLength={60} />
            <TextField id="nu-pass" label="Temporary password" type="password" hint="At least 8 characters, with a capital letter, a digit and a special character." value={form.password} onChange={(value) => setForm({ ...form, password: value })} />
            <div>
              <label htmlFor="nu-role" className="text-[13px] font-semibold text-muted">
                Role
              </label>
              <select id="nu-role" value={form.role} onChange={(event) => setForm({ ...form, role: event.target.value })} className="well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none">
                <option value="user">User</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <button type="submit" className="btn-accent cursor-pointer">
                Create user
              </button>
            </div>
          </form>
        )}
        <div className="mb-4 flex flex-wrap gap-3">
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search name or username" aria-label="Search users" className={`${fieldSmall} max-w-xs`} />
          <select value={status} onChange={(event) => setStatus(event.target.value)} aria-label="Filter by status" className={`${fieldSmall} max-w-[10rem]`}>
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="locked">Locked</option>
            <option value="disabled">Disabled</option>
          </select>
        </div>
        <div className="mb-3">
          <Message tone={message.tone}>{message.text}</Message>
        </div>
        {rows ? <DataTable columns={columns} rows={rows} rowKey={(row) => row.id} empty="No users match." /> : <div className="skeleton h-40" />}
      </Panel>
    </div>
  );
}
