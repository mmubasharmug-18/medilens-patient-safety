import { motion } from "framer-motion";
import { Download, LogOut, MonitorSmartphone, ShieldCheck, Trash2, UserRound } from "lucide-react";
import { useState } from "react";
import GlassCard from "../components/GlassCard.jsx";
import { Message, Switch, TextField, formatStamp } from "../components/ui.jsx";
import { container, item } from "../components/motion.js";
import {
  changePassword,
  deleteAccount,
  endAllSessions,
  exportMyData,
  fetchAccount,
  saveAccountName,
  saveAssistantSetting,
} from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { useFetch } from "../lib/hooks.js";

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
  "account.sign_out_everywhere": "Signed out of all devices",
};

function Profile({ account, onSaved }) {
  const [name, setName] = useState(account.user.name);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");

  const save = async (event) => {
    event.preventDefault();
    setError("");
    try {
      const data = await saveAccountName(name);
      onSaved(data);
      setNote("Saved");
    } catch (failure) {
      setError(failure.message);
      setNote("");
    }
  };

  return (
    <GlassCard className="p-6">
      <div className="flex items-center gap-3">
        <span className="icon-orb">
          <UserRound size={20} />
        </span>
        <div>
          <h2 className="text-lg font-extrabold">Profile</h2>
          <p className="text-sm text-muted">
            Signed in as <span className="font-bold text-ink">{account.user.username}</span>
            <span className="chip ml-2">{account.user.role}</span>
          </p>
        </div>
      </div>
      <form onSubmit={save} className="mt-4 space-y-3">
        <TextField id="acc-name" label="Name" value={name} onChange={setName} maxLength={60} />
        <Message>{error}</Message>
        <Message tone="ok">{note}</Message>
        <button type="submit" className="btn-accent cursor-pointer">
          Save name
        </button>
      </form>
      <p className="mt-4 text-xs text-muted">
        Allergies and health conditions are kept on each profile in Family and Reminders. The safety rules and the assistant use them.
      </p>
    </GlassCard>
  );
}

function Security({ account, reload }) {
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
        <TextField id="pw-next" label="New password" type="password" hint="At least 10 characters." value={form.next} onChange={(value) => set("next", value)} autoComplete="new-password" />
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

function Privacy({ account, onSaved }) {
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

function MyData() {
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
        <button type="button" onClick={exportData} className="btn-accent cursor-pointer">
          <Download size={16} />
          Export my data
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

function Activity({ account }) {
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
                {row.target && <span className="ml-2 truncate text-muted">{row.target}</span>}
              </span>
              <span className="shrink-0 text-xs text-muted">{formatStamp(row.ts)}</span>
            </li>
          ))}
        </ul>
      )}
    </GlassCard>
  );
}

export default function Account() {
  const { data, loading, error, reload } = useFetch(() => fetchAccount());
  const { setUser } = useAuth();
  const [override, setOverride] = useState(null);
  const account = override || data;

  const saved = (next) => {
    setOverride(next);
    setUser(next.user);
  };

  if (loading && !account) return <div className="skeleton h-96" aria-busy="true" />;
  if (error || !account) {
    return (
      <GlassCard className="p-8 text-center">
        <p className="text-sm text-muted">Account details could not be loaded.</p>
        <button type="button" onClick={reload} className="btn-accent mt-4 cursor-pointer">
          Try again
        </button>
      </GlassCard>
    );
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">My Account</h1>
        <p className="mt-1.5 text-sm text-muted">Your profile, security and privacy in one place.</p>
      </motion.div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Profile account={account} onSaved={saved} />
        {account.user.is_demo ? (
          <GlassCard className="p-6">
            <h2 className="text-lg font-extrabold">Demo account</h2>
            <p className="mt-2 text-sm leading-relaxed text-muted">
              This is the shared demo account with sample data. Its password cannot be changed and the account cannot be deleted here. Create your own account to
              keep your real information.
            </p>
          </GlassCard>
        ) : (
          <Security account={account} reload={() => { setOverride(null); reload(); }} />
        )}
        <Privacy account={account} onSaved={saved} />
        {!account.user.is_demo && <MyData />}
        <Activity account={account} />
      </div>
    </motion.div>
  );
}
