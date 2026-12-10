import { motion } from "framer-motion";
import { ArrowLeft, Bot, Check, Loader2, X, FlaskConical, KeyRound, LogIn, Pill, PlayCircle, ShieldCheck, UserPlus, WifiOff } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import PasswordRules, { passwordIsStrong } from "../components/PasswordRules.jsx";
import { Message, Tabs, TextField } from "../components/ui.jsx";
import { checkUsername, fetchAuthConfig, resetPassword } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const TABS = [
  { key: "login", label: "Sign in", icon: LogIn },
  { key: "register", label: "Create account", icon: UserPlus },
  { key: "reset", label: "Forgot password", icon: KeyRound },
];

function SignIn({ onForgot }) {
  const { login, loginDemo } = useAuth();
  const [demo, setDemo] = useState(false);

  useEffect(() => {
    fetchAuthConfig().then((data) => setDemo(Boolean(data.demo))).catch(() => {});
  }, []);

  const tryDemo = async () => {
    setBusy(true);
    setError("");
    try {
      await loginDemo();
    } catch (failure) {
      setError(failure.message);
      setBusy(false);
    }
  };

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await login(username.trim(), password);
    } catch (failure) {
      setError(failure.message);
      setBusy(false);
    }
  };

  return (
    <form onSubmit={submit} className="space-y-4">
      <TextField id="login-user" label="Username" value={username} onChange={setUsername} autoComplete="username" maxLength={60} />
      <TextField id="login-pass" label="Password" type="password" value={password} onChange={setPassword} autoComplete="current-password" />
      <Message>{error}</Message>
      <p className="text-xs leading-relaxed text-muted">
        Got a reset code from the admin? Do not type it here.{" "}
        <button type="button" onClick={onForgot} className="cursor-pointer font-bold text-accent underline">
          Use it on the Forgot password tab
        </button>
        .
      </p>
      <button type="submit" disabled={busy} className="btn-accent w-full cursor-pointer justify-center disabled:opacity-60">
        <LogIn size={16} />
        {busy ? "Signing in" : "Sign in"}
      </button>
      {demo && (
        <div className="well p-4 text-center">
          <p className="text-xs leading-relaxed text-muted">Just looking around? The demo account has a sample patient. Your own account starts empty.</p>
          <button type="button" onClick={tryDemo} disabled={busy} className="chip mt-3 cursor-pointer disabled:opacity-60">
            <PlayCircle size={14} />
            Try the demo account
          </button>
        </div>
      )}
    </form>
  );
}

function UsernameStatus({ state }) {
  if (state.kind === "idle") return <p className="mt-1 text-xs text-muted">3 to 60 characters, no spaces.</p>;
  if (state.kind === "checking")
    return (
      <p className="mt-1 flex items-center gap-1.5 text-xs font-semibold text-muted">
        <Loader2 size={13} className="animate-spin" />
        Checking
      </p>
    );
  if (state.kind === "ok")
    return (
      <p className="mt-1 flex items-center gap-1.5 text-xs font-bold text-ok">
        <span className="grid h-4 w-4 place-items-center rounded-full bg-ok text-white">
          <Check size={11} strokeWidth={4} />
        </span>
        Your username is unique
      </p>
    );
  return (
    <p className="mt-1 flex items-start gap-1.5 text-xs font-bold text-danger">
      <X size={14} strokeWidth={3} className="mt-px shrink-0" />
      {state.message}
    </p>
  );
}

function Register() {
  const { register } = useAuth();
  const [form, setForm] = useState({ name: "", username: "", password: "", again: "", age: "", sex: "Male", agree: false });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [name, setName] = useState({ kind: "idle", message: "" });
  const set = (key, value) => setForm((previous) => ({ ...previous, [key]: value }));

  useEffect(() => {
    const text = form.username.trim();
    if (!text) {
      setName({ kind: "idle", message: "" });
      return undefined;
    }
    if (text.length < 3 || /\s/.test(text)) {
      setName({ kind: "taken", message: text.length < 3 ? "Username needs at least 3 characters" : "Username cannot contain spaces" });
      return undefined;
    }
    setName({ kind: "checking", message: "" });
    let live = true;
    const timer = setTimeout(() => {
      checkUsername(text)
        .then((data) => live && setName(data.available ? { kind: "ok", message: "" } : { kind: "taken", message: data.message.replace(/\.?$/, ".") }))
        .catch(() => live && setName({ kind: "idle", message: "" }));
    }, 400);
    return () => {
      live = false;
      clearTimeout(timer);
    };
  }, [form.username]);

  const strong = passwordIsStrong(form.password);
  const matches = form.again === "" || form.password === form.again;

  const submit = async (event) => {
    event.preventDefault();
    if (name.kind === "taken") {
      setError("This username already exists. Choose another name.");
      return;
    }
    if (!strong) {
      setError("Your password does not meet all the rules yet");
      return;
    }
    if (form.password !== form.again) {
      setError("The two passwords do not match");
      return;
    }
    setBusy(true);
    setError("");
    try {
      await register({ name: form.name, username: form.username.trim(), password: form.password, age: Number(form.age), sex: form.sex });
    } catch (failure) {
      setError(failure.message);
      setBusy(false);
    }
  };

  const ready = form.agree && form.age && name.kind !== "taken" && strong && form.password === form.again;

  return (
    <form onSubmit={submit} className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-2">
        <TextField id="reg-name" label="Your name" value={form.name} onChange={(value) => set("name", value)} maxLength={60} autoComplete="name" />
        <div>
          <TextField id="reg-user" label="Username" value={form.username} onChange={(value) => set("username", value)} maxLength={60} autoComplete="username" />
          <UsernameStatus state={name} />
        </div>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <TextField id="reg-pass" label="Password" type="password" value={form.password} onChange={(value) => set("password", value)} autoComplete="new-password" />
        <div>
          <TextField id="reg-again" label="Repeat password" type="password" value={form.again} onChange={(value) => set("again", value)} autoComplete="new-password" />
          {!matches && <p className="mt-1 text-xs font-bold text-danger">Passwords do not match</p>}
        </div>
      </div>
      <PasswordRules value={form.password} />
      <div className="grid grid-cols-2 gap-3">
        <TextField id="reg-age" label="Your age" type="number" value={form.age} onChange={(value) => set("age", value)} />
        <div>
          <label htmlFor="reg-sex" className="text-[13px] font-semibold text-muted">
            Sex
          </label>
          <select id="reg-sex" value={form.sex} onChange={(event) => set("sex", event.target.value)} className="well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none">
            <option value="Male">Male</option>
            <option value="Female">Female</option>
          </select>
        </div>
      </div>
      <div className="well px-3.5 py-3 text-[11.5px] leading-snug text-muted">
        <p className="font-bold text-ink">Privacy notice</p>
        <p className="mt-1">
          Everything stays on this computer. Nothing is sent to the internet. Your password is stored only as a hash, so nobody can read it.
          The person who runs this laptop (the admin) can see account activity and, to give support, the profiles you add. Every time an admin
          opens your data it is logged and shown in My Account.
        </p>
      </div>
      <label className="flex cursor-pointer items-start gap-3 text-sm font-semibold">
        <input type="checkbox" checked={form.agree} onChange={(event) => set("agree", event.target.checked)} className="mt-1" required />
        I have read the privacy notice
      </label>
      <Message>{error}</Message>
      <button type="submit" disabled={busy || !ready} className="btn-accent w-full cursor-pointer justify-center disabled:opacity-60">
        <UserPlus size={16} />
        {busy ? "Creating account" : "Create account"}
      </button>
    </form>
  );
}

function Reset() {
  const [form, setForm] = useState({ username: "", code: "", password: "", again: "" });
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);
  const set = (key, value) => setForm((previous) => ({ ...previous, [key]: value }));

  const submit = async (event) => {
    event.preventDefault();
    if (!passwordIsStrong(form.password)) {
      setError("Your password does not meet all the rules yet");
      return;
    }
    if (form.password !== form.again) {
      setError("The two passwords do not match");
      return;
    }
    setError("");
    try {
      await resetPassword({ username: form.username.trim(), code: form.code.trim(), new_password: form.password });
      setDone(true);
    } catch (failure) {
      setError(failure.message);
    }
  };

  if (done) return <Message tone="ok">Password changed. Go to Sign in and use your new password.</Message>;

  return (
    <form onSubmit={submit} className="space-y-4">
      <p className="text-sm leading-relaxed text-muted">
        This app works offline, so there is no email reset. Ask the admin for a one-time reset code, then enter it here.
      </p>
      <TextField id="reset-user" label="Username" value={form.username} onChange={(value) => set("username", value)} maxLength={60} />
      <TextField id="reset-code" label="Reset code" value={form.code} onChange={(value) => set("code", value)} maxLength={20} />
      <TextField id="reset-pass" label="New password" type="password" value={form.password} onChange={(value) => set("password", value)} autoComplete="new-password" />
      <PasswordRules value={form.password} />
      <TextField id="reset-again" label="Repeat new password" type="password" value={form.again} onChange={(value) => set("again", value)} autoComplete="new-password" />
      <Message>{error}</Message>
      <button type="submit" className="btn-accent w-full cursor-pointer justify-center">
        <KeyRound size={16} />
        Set new password
      </button>
    </form>
  );
}

const POINTS = [
  { icon: Pill, title: "Catches unsafe medicine mixes", text: "Checks every medicine you take, by ingredient, in a second." },
  { icon: FlaskConical, title: "Reads your reports", text: "Lab results and prescription photos turn into plain warnings." },
  { icon: Bot, title: "Health Assistant", text: "Ask in English, Urdu or Roman Urdu. Answers come with sources." },
  { icon: WifiOff, title: "Private and offline", text: "Everything stays on this computer. No internet needed." },
];

function BrandPanel() {
  return (
    <aside
      className="relative flex flex-col justify-between gap-8 overflow-hidden rounded-[1.5rem] px-6 py-8 sm:px-10 lg:px-12 lg:py-10"
      style={{ background: "var(--panel)", color: "var(--ink)", border: "1px solid var(--line)" }}
    >
      <div className="flex items-center gap-3">
        <span className="brand-mark">
          <ShieldCheck size={22} strokeWidth={2.4} />
        </span>
        <span className="text-lg font-extrabold tracking-tight">MEDILENS</span>
      </div>
      <div>
        <h2 className="text-3xl font-extrabold leading-[1.1] tracking-tight sm:text-4xl">
          Know your medicines.
          <br />
          <span style={{ color: "var(--panel-accent)" }}>Stay safe.</span>
        </h2>
        <p className="mt-2 max-w-md text-sm leading-snug" style={{ color: "var(--muted)" }}>
          MEDILENS is an offline patient safety dashboard. It checks medicines and lab results for risks and explains them in simple words.
        </p>
      </div>
      <ul className="hidden gap-3 sm:grid sm:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
        {POINTS.map(({ icon: Icon, title, text }) => (
          <li key={title} className="flex gap-3">
            <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-xl" style={{ background: "var(--card-bg)", color: "var(--panel-accent)" }}>
              <Icon size={16} aria-hidden="true" />
            </span>
            <span>
              <span className="block text-sm font-bold">{title}</span>
              <span className="block text-xs leading-snug" style={{ color: "var(--muted)" }}>
                {text}
              </span>
            </span>
          </li>
        ))}
      </ul>
    </aside>
  );
}

const PATH_TABS = { "/login": "login", "/signup": "register", "/reset": "reset" };
const TAB_PATHS = { login: "/login", register: "/signup", reset: "/reset" };

export default function Login({ path = "/login" }) {
  const navigate = useNavigate();
  const tab = PATH_TABS[path] || "login";
  const setTab = (key) => navigate(TAB_PATHS[key], { replace: true });

  return (
    <div className="relative min-h-screen">
      <div className="grid min-h-screen gap-4 p-3 sm:p-4 lg:grid-cols-2 lg:gap-6 lg:p-5">
        <BrandPanel />
        <main className="relative flex flex-col justify-center px-2 py-6 sm:px-8 lg:px-12">
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }} className={`mx-auto w-full ${tab === "register" ? "max-w-xl" : "max-w-md"}`}>
            <Link to="/" className="mb-5 inline-flex items-center gap-2 text-sm font-bold text-muted hover:text-ink">
              <ArrowLeft size={16} />
              Back to home
            </Link>
            <h1 className="text-3xl font-extrabold tracking-tight">
              {tab === "login" ? "Sign in" : tab === "register" ? "Create your account" : "Reset your password"}
            </h1>
            <p className="mt-1 text-sm text-muted">
              {tab === "login" ? "Welcome back. Enter your details to continue." : tab === "register" ? "It takes a minute. Your data stays on this computer." : "Use the one-time code from your admin."}
            </p>
            <div className="mt-4">
              <Tabs tabs={TABS} value={tab} onChange={setTab} label="Account options" />
            </div>
            <div className="mt-5">{tab === "login" ? <SignIn onForgot={() => setTab("reset")} /> : tab === "register" ? <Register /> : <Reset />}</div>
            <p className="mt-5 text-center text-xs text-muted">MEDILENS is a safety helper. It does not replace a doctor or pharmacist.</p>
          </motion.div>
        </main>
      </div>
    </div>
  );
}
