import PasswordRules from "./PasswordRules.jsx";
import { Download, FileText, LogOut, MonitorSmartphone, ShieldCheck, Trash2 } from "lucide-react";
import { useState } from "react";
import GlassCard from "./GlassCard.jsx";
import { Message, Switch, TextField, formatStamp } from "./ui.jsx";
import {
  changePassword,
  deleteAccount,
  endAllSessions,
  exportMyData,
  exportMyReport,
  saveAssistantSetting,
} from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const ACTION_WORDS = {
  "medicine.add": "Added a medicine",
  "medicine.remove": "Removed a medicine",
  "medicine.edit": "Edited a medicine",
  "check.run": "Ran Check Before You Buy",
  "lab.upload": "Uploaded a lab report",
  "lab.save": "Saved lab results",
  "lab.delete": "Deleted a lab result",
  "prescription.read": "Read a prescription photo",
  "pill.identify": "Identified a pill photo",
  "profile.add": "Added a profile",
  "profile.edit": "Edited a profile",
  "profile.delete": "Deleted a profile",
  "assistant.ask": "Asked the Health Assistant",
  "assistant.clear_history": "Cleared assistant history",
  "account.register": "Created the account",
  "account.name": "Changed name",
  "account.password": "Changed password",
  "account.export": "Exported my data",
  "account.assistant_setting": "Changed assistant setting",
  "account.avatar": "Changed profile picture",
  "account.sign_out_everywhere": "Signed out of all devices",
};

export function Security({ account, reload }) {
  const { logout } = useAuth();
  const [form, setForm] = useState({ current: "", next: "", again: "" });
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const set = (key, value) => setForm((previous) => ({ ...previous, [key]: value }));

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setNote("");
    if (form.next !== form.again) {
      setError("The two new passwords do not match");
      return;
    }
    try {
      await changePassword({ current_password: form.current, new_password: form.next });
      setForm({ current: "", next: "", again: "" });
      setNote("Password changed. Other devices were signed out.");
      reload();
    } catch (failure) {
      setError(failure.message);
    }
  };

  const signOutEverywhere = async () => {
    try {
      await endAllSessions();
    } catch (failure) {}
    await logout();
  };

  return (
    <GlassCard className="p-6">
      <div className="flex items-center gap-3">
        <span className="icon-orb">
          <ShieldCheck size={20} />
        </span>
        <h2 className="text-lg font-extrabold">Security</h2>
      </div>
      <form onSubmit={submit} className="mt-4 space-y-3">
        <TextField id="pw-current" label="Current password" type="password" value={form.current} onChange={(value) => set("current", value)} autoComplete="current-password" />
        <TextField id="pw-next" label="New password" type="password" value={form.next} onChange={(value) => set("next", value)} autoComplete="new-password" />
        <PasswordRules value={form.next} />
        <TextField id="pw-again" label="Repeat new password" type="password" value={form.again} onChange={(value) => set("again", value)} autoComplete="new-password" />
        <Message>{error}</Message>
        <Message tone="ok">{note}</Message>
        <button type="submit" className="btn-accent cursor-pointer">
          Change password
        </button>
      </form>

      <h3 className="mt-6 flex items-center gap-2 text-sm font-extrabold">
        <MonitorSmartphone size={16} />
        Signed-in devices
      </h3>
      <ul className="mt-3 space-y-2">
        {account.sessions.map((session) => (
          <li key={session.id} className="well flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 text-sm">
            <span className="font-semibold">
              {session.device}
              {session.current && <span className="chip ml-2 !border-accent !text-accent">This device</span>}
            </span>
            <span className="text-xs text-muted">Since {formatStamp(session.created_at)}</span>
          </li>
        ))}
      </ul>
      <button type="button" onClick={signOutEverywhere} className="chip mt-4 cursor-pointer">
        <LogOut size={14} />
        Sign out of all devices
      </button>
    </GlassCard>
  );
}

export function Privacy({ account, onSaved }) {
  const [busy, setBusy] = useState(false);

  const toggle = async (value) => {
    setBusy(true);
    try {
      onSaved(await saveAssistantSetting(value));
    } finally {
      setBusy(false);
    }
  };

  return (
    <GlassCard className="p-6">
      <h2 className="text-lg font-extrabold">Privacy</h2>
      <div className="well mt-4 flex items-center justify-between gap-4 p-4">
        <div>
          <p className="text-sm font-bold">Personalise assistant answers</p>
          <p className="mt-1 text-xs leading-relaxed text-muted">
            When on, the Health Assistant may use the medicines, allergies and conditions of the profile you choose. When off, it answers in general terms.
          </p>
        </div>
        <Switch checked={account.user.assistant_personalise} onChange={toggle} label="Personalise assistant answers" />
      </div>
      {busy && <p className="mt-2 text-xs text-muted">Saving</p>}
      <p className="mt-4 text-sm leading-relaxed text-muted">
        Your password is stored only as a hash. An admin can reset or disable your account but can never read your password. Admins can open your
        profiles to give support, and every time they do it appears below.
      </p>
      <h3 className="mt-4 text-sm font-extrabold">Times an admin opened my data</h3>
      {account.admin_views.length === 0 ? (
        <p className="well mt-2 p-4 text-sm text-muted">No admin has opened your data.</p>
      ) : (
        <ul className="mt-2 space-y-2">
          {account.admin_views.map((view, index) => (
            <li key={`${view.ts}-${index}`} className="well flex justify-between gap-2 px-4 py-2.5 text-sm">
              <span className="font-semibold">{view.admin}</span>
              <span className="text-xs text-muted">{formatStamp(view.ts)}</span>
            </li>
          ))}
        </ul>
      )}
    </GlassCard>
  );
}

export function MyData() {
  const { logout } = useAuth();
  const [open, setOpen] = useState(false);
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [note, setNote] = useState("");

  const exportData = async () => {
    setNote("");
    try {
      await exportMyData();
      setNote("Your file was downloaded.");
    } catch (failure) {
      setError(failure.message);
    }
  };

  const exportReport = async () => {
    setNote("");
    setError("");
    try {
      await exportMyReport();
      setNote("Your report was downloaded.");
    } catch (failure) {
      setError(failure.message);
    }
  };

  const remove = async (event) => {
    event.preventDefault();
    setError("");
    try {
      await deleteAccount(password);
      await logout();
    } catch (failure) {
      setError(failure.message);
    }
  };

  return (
    <GlassCard className="p-6">
      <h2 className="text-lg font-extrabold">My data</h2>
      <p className="mt-1 text-sm text-muted">Take a copy of everything, or remove the account and all its data from this computer.</p>
      <div className="mt-4 flex flex-wrap gap-2">
        <button type="button" onClick={exportReport} className="btn-accent cursor-pointer">
          <FileText size={16} />
          Download PDF report
        </button>
        <button type="button" onClick={exportData} className="chip cursor-pointer">
          <Download size={14} />
          Export raw data (JSON)
        </button>
        <button type="button" onClick={() => setOpen((value) => !value)} className="chip cursor-pointer !text-danger">
          <Trash2 size={14} />
          Delete my account
        </button>
      </div>
      <Message tone="ok">{note}</Message>
      {open && (
        <form onSubmit={remove} className="well mt-4 space-y-3 p-4">
          <p className="text-sm font-semibold text-danger">This cannot be undone. All profiles, medicines, lab results and chats are deleted.</p>
          <TextField id="del-pass" label="Type your password to confirm" type="password" value={password} onChange={setPassword} autoComplete="current-password" />
          <Message>{error}</Message>
          <button type="submit" className="btn-accent cursor-pointer !bg-[var(--danger)]">
            Delete everything
          </button>
        </form>
      )}
      {!open && <Message>{error}</Message>}
    </GlassCard>
  );
}

export function Activity({ account }) {
  return (
    <GlassCard className="p-6 lg:col-span-2">
      <h2 className="text-lg font-extrabold">My activity</h2>
      <p className="mt-1 text-sm text-muted">The latest things done with this account.</p>
      {account.activity.length === 0 ? (
        <p className="well mt-4 p-4 text-sm text-muted">Nothing yet.</p>
      ) : (
        <ul className="mt-4 grid gap-2 md:grid-cols-2">
          {account.activity.slice(0, 40).map((row, index) => (
            <li key={`${row.ts}-${index}`} className="well flex items-center justify-between gap-3 px-4 py-2.5 text-sm">
              <span className="min-w-0">
                <span className="font-semibold">{ACTION_WORDS[row.action] || row.action}</span>
                {row.target && row.action !== "account.avatar" && <span className="ml-2 truncate text-muted">{row.target}</span>}
              </span>
              <span className="shrink-0 text-xs text-muted">{formatStamp(row.ts)}</span>
            </li>
          ))}
        </ul>
      )}
    </GlassCard>
  );
}
