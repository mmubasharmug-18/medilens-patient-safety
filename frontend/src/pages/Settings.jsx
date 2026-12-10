import { motion } from "framer-motion";
import { Camera, Check, Globe, Layers, Moon, Palette, Pencil, Plus, Sparkles, Trash2, UserRound, Users } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import Avatar from "../components/Avatar.jsx";
import { Activity, MyData, Privacy, Security } from "../components/AccountCards.jsx";
import GlassCard from "../components/GlassCard.jsx";
import ProfileForm from "../components/ProfileForm.jsx";
import { Message, TextField } from "../components/ui.jsx";
import { container, item } from "../components/motion.js";
import { createPatient, deletePatient, fetchAccount, removeAvatar, saveAccountName, updatePatient, uploadAvatar } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { useFetch } from "../lib/hooks.js";
import { LANGUAGES, useLanguage } from "../lib/language.jsx";
import { usePatients } from "../lib/patients.jsx";
import { THEMES, useTheme } from "../lib/theme.jsx";

const THEME_ICONS = { dark: Moon, light: Sparkles };

function Heading({ icon: Icon, title, hint }) {
  return (
    <div className="flex items-center gap-3">
      <span className="icon-orb">
        <Icon size={20} />
      </span>
      <div>
        <h2 className="text-lg font-extrabold">{title}</h2>
        {hint && <p className="text-sm text-muted">{hint}</p>}
      </div>
    </div>
  );
}

function ProfileCard({ account, onSaved }) {
  const demo = account.user.is_demo;
  const picker = useRef(null);
  const [name, setName] = useState(account.user.name);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const report = (failure) => {
    setError(failure.message);
    setNote("");
  };

  const saveName = async (event) => {
    event.preventDefault();
    setError("");
    try {
      onSaved(await saveAccountName(name));
      setNote("Saved");
    } catch (failure) {
      report(failure);
    }
  };

  const pick = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setBusy(true);
    setError("");
    try {
      onSaved(await uploadAvatar(file));
      setNote("Saved");
    } catch (failure) {
      report(failure);
    } finally {
      setBusy(false);
    }
  };

  const clear = async () => {
    setBusy(true);
    setError("");
    try {
      onSaved(await removeAvatar());
      setNote("Saved");
    } catch (failure) {
      report(failure);
    } finally {
      setBusy(false);
    }
  };

  return (
    <GlassCard className="p-6">
      <Heading icon={UserRound} title="Profile and photo" />
      <div className="mt-5 flex flex-wrap items-center gap-4">
        <Avatar user={account.user} size={84} />
        <div className="min-w-0">
          <p data-notranslate className="truncate text-base font-extrabold">
            {account.user.name}
          </p>
          <p className="text-sm text-muted">
            <span data-notranslate>{account.user.username}</span>
            <span className="chip ml-2">{account.user.role}</span>
          </p>
          {!demo && (
            <div className="mt-3 flex flex-wrap gap-2">
              <input ref={picker} type="file" accept="image/*" onChange={pick} className="hidden" aria-label="Choose a photo" />
              <button type="button" disabled={busy} onClick={() => picker.current?.click()} className="chip cursor-pointer disabled:opacity-50">
                <Camera size={14} />
                {account.user.avatar_version ? "Change photo" : "Upload photo"}
              </button>
              {account.user.avatar_version && (
                <button type="button" disabled={busy} onClick={clear} className="chip cursor-pointer !text-danger disabled:opacity-50">
                  <Trash2 size={14} />
                  Remove photo
                </button>
              )}
            </div>
          )}
        </div>
      </div>
      {!demo && (
        <form onSubmit={saveName} className="mt-5 space-y-3">
          <TextField id="acc-name" label="Name" value={name} onChange={setName} maxLength={60} />
          <button type="submit" className="btn-accent cursor-pointer">
            Save name
          </button>
        </form>
      )}
      <Message>{error}</Message>
      <Message tone="ok">{note}</Message>
    </GlassCard>
  );
}

function LanguageCard() {
  const { lang, setLang } = useLanguage();
  return (
    <GlassCard className="p-6">
      <Heading icon={Globe} title="Language" hint="Choose the language of the whole app." />
      <div role="radiogroup" aria-label="Language" className="mt-4 grid gap-2">
        {LANGUAGES.map((option) => (
          <button
            key={option.id}
            type="button"
            role="radio"
            aria-checked={lang === option.id}
            onClick={() => setLang(option.id)}
            className={`well flex cursor-pointer items-center justify-between px-4 py-3 text-left ${lang === option.id ? "ring-1 ring-accent" : ""}`}
          >
            <span data-notranslate className={`text-sm font-bold ${option.id === "ur" ? "font-urdu" : ""}`}>
              {option.native}
            </span>
            {lang === option.id && <Check size={16} className="text-accent" />}
          </button>
        ))}
      </div>
    </GlassCard>
  );
}

function ThemeCard() {
  const { theme, setTheme } = useTheme();
  return (
    <GlassCard className="p-6">
      <Heading icon={Palette} title="Theme" hint="Choose how the app looks." />
      <div role="radiogroup" aria-label="Theme" className="mt-4 grid gap-2">
        {THEMES.map((option) => {
          const Icon = THEME_ICONS[option.id];
          return (
            <button
              key={option.id}
              type="button"
              role="radio"
              aria-checked={theme === option.id}
              onClick={() => setTheme(option.id)}
              className={`well flex cursor-pointer items-center justify-between px-4 py-3 text-left ${theme === option.id ? "ring-1 ring-accent" : ""}`}
            >
              <span className="flex items-center gap-2.5 text-sm font-bold">
                <Icon size={16} />
                {option.label}
              </span>
              {theme === option.id && <Check size={16} className="text-accent" />}
            </button>
          );
        })}
      </div>
    </GlassCard>
  );
}

function PeopleCard() {
  const { patients, activeId, select, refresh } = usePatients();
  const [failure, setFailure] = useState("");
  const [editingId, setEditingId] = useState(null);
  const [adding, setAdding] = useState(false);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function remove(patient) {
    setFailure("");
    try {
      await deletePatient(patient.id);
      const list = await refresh();
      if (patient.id === activeId && list.length > 0) select(list[0].id);
    } catch (problem) {
      setFailure(problem.message);
    }
  }

  async function create(payload) {
    const result = await createPatient(payload);
    await refresh();
    select(result.id);
    setAdding(false);
  }

  async function save(id, payload) {
    await updatePatient(id, payload);
    await refresh();
    setEditingId(null);
  }

  return (
    <GlassCard className="p-6 lg:col-span-2">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Heading icon={Users} title="People and accounts" hint="One profile for each person. Every check, lab result and reminder follows the selected profile." />
        <button type="button" onClick={() => setAdding((value) => !value)} className="chip cursor-pointer !border-accent !text-accent">
          <Plus size={14} />
          Add a profile
        </button>
      </div>
      {adding && (
        <div className="well mt-4 p-4">
          <ProfileForm idPrefix="new" onSubmit={create} onCancel={() => setAdding(false)} />
        </div>
      )}
      <ul className="mt-4 grid gap-3 lg:grid-cols-2">
        {patients.map((patient) => (
          <li key={patient.id} className={`well flex flex-wrap items-center gap-3 p-4 ${patient.id === activeId ? "ring-1 ring-accent" : ""}`}>
            <span className="icon-orb !h-10 !w-10 !rounded-xl">
              <UserRound size={18} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-bold">
                <span data-notranslate>{patient.name}</span>
                {patient.name === "Demo Patient" ? " (sample data)" : ""}{" "}
                <span className="font-medium text-muted">{patient.age} years, {patient.sex}</span>
              </p>
              <p className="text-xs text-muted">
                {patient.medicine_count} medicines, {patient.alert_count} alerts
                {patient.major_alerts > 0 ? `, ${patient.major_alerts} major` : ""}
              </p>
              {(patient.conditions.length > 0 || patient.allergies.length > 0) && (
                <p data-notranslate className="mt-1 text-xs text-muted">
                  {[...patient.conditions, ...patient.allergies.map((allergy) => `Allergy: ${allergy}`)].join(", ")}
                </p>
              )}
            </div>
            {patient.id === activeId ? (
              <span className="chip text-ok">Selected</span>
            ) : (
              <button type="button" onClick={() => select(patient.id)} className="chip cursor-pointer !border-accent !text-accent">
                Switch
              </button>
            )}
            <button type="button" onClick={() => setEditingId(patient.id)} aria-label="Edit" className="chip cursor-pointer">
              <Pencil size={13} />
              Edit
            </button>
            {patients.length > 1 && (
              <button type="button" onClick={() => remove(patient)} aria-label="Remove" className="chip cursor-pointer">
                <Trash2 size={13} />
              </button>
            )}
            {editingId === patient.id && (
              <div className="w-full border-t border-[var(--line)] pt-3">
                <ProfileForm
                  idPrefix={`edit-${patient.id}`}
                  submitLabel="Save changes"
                  initial={{
                    name: patient.name,
                    age: String(patient.age),
                    sex: patient.sex,
                    conditions: patient.conditions.join(", "),
                    allergies: patient.allergies.join(", "),
                  }}
                  onSubmit={(payload) => save(patient.id, payload)}
                  onCancel={() => setEditingId(null)}
                />
              </div>
            )}
          </li>
        ))}
      </ul>
      {failure && <p className="mt-3 text-sm font-semibold text-danger">{failure}</p>}
    </GlassCard>
  );
}

export default function Settings() {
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
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Settings</h1>
        <p className="mt-1.5 text-sm text-muted">Settings and account</p>
      </motion.div>
      <div className="grid gap-4 lg:grid-cols-2">
        <ProfileCard account={account} onSaved={saved} />
        <div className="grid content-start gap-4">
          <LanguageCard />
          <ThemeCard />
        </div>
        <PeopleCard />
        {account.user.is_demo ? (
          <GlassCard className="p-6">
            <h2 className="text-lg font-extrabold">Demo account</h2>
            <p className="mt-2 text-sm leading-relaxed text-muted">
              This is the shared demo account with sample data. Its password and photo cannot be changed and the account cannot be deleted here. Create your own
              account to keep your real information.
            </p>
          </GlassCard>
        ) : (
          <Security
            account={account}
            reload={() => {
              setOverride(null);
              reload();
            }}
          />
        )}
        <Privacy account={account} onSaved={saved} />
        {!account.user.is_demo && <MyData />}
        <Activity account={account} />
      </div>
    </motion.div>
  );
}
