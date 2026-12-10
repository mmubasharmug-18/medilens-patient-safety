import { motion } from "framer-motion";
import {
  ArrowRight,
  Bell,
  Bot,
  Camera,
  Check,
  ChevronDown,
  FlaskConical,
  Lock,
  Network,
  Pill,
  ShieldCheck,
  UserPlus,
  Users,
  WifiOff,
  Copy,
  Activity,
  ClipboardList,
  HeartPulse,
} from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { BODY_PHOTO } from "../lib/bodyPhoto.js";
import { LANGUAGES, useLanguage } from "../lib/language.jsx";

const NAV = [
  { href: "#features", label: "Features" },
  { href: "#benefits", label: "Benefits" },
  { href: "#how", label: "How it works" },
  { href: "#faq", label: "Questions" },
];

const STATS = [
  { value: "130+", label: "Active ingredients" },
  { value: "170+", label: "Brand names" },
  { value: "750+", label: "Known interactions" },
  { value: "0", label: "Internet needed" },
];

const FEATURES = [
  { icon: Network, title: "Interaction checker", text: "Every medicine is compared with every other one by its ingredient. Major, moderate and minor risks come with a clear reason." },
  { icon: Copy, title: "Duplicate detection", text: "Two brands can hold the same salt. MEDILENS warns you before you take the same ingredient twice." },
  { icon: FlaskConical, title: "Lab report reader", text: "Add lab values and see which are high or low, and which of your medicines they affect." },
  { icon: Camera, title: "Prescription and pill photos", text: "Take a photo of a prescription or a pill. The medicines are read for you and you confirm each one." },
  { icon: Activity, title: "Organ stress meter", text: "See how much load your kidneys, liver and stomach carry from your current medicines." },
  { icon: Bell, title: "Reminders", text: "Set dose times and get a reminder when it is time to take a medicine." },
  { icon: Bot, title: "Health Assistant", text: "Ask questions in English, Urdu or Roman Urdu. Answers come with their sources." },
  { icon: Users, title: "Family profiles", text: "Keep a separate medicine list for every person in the family." },
];

const BENEFITS = [
  { icon: ShieldCheck, title: "Safer medicine use", text: "Unsafe mixes and double doses are caught before they cause harm." },
  { icon: Lock, title: "Private by design", text: "Nothing is sent to the internet. Your data and your passwords stay on this computer." },
  { icon: WifiOff, title: "Works offline", text: "No signal needed. It works in a clinic, at home or anywhere else." },
  { icon: HeartPulse, title: "Simple words, three languages", text: "Every alert is written in plain words, in English, Urdu and Roman Urdu." },
];

const STEPS = [
  { icon: UserPlus, title: "Create your account", text: "Sign up with a username and password. It takes one minute." },
  { icon: ClipboardList, title: "Add a patient profile", text: "Enter age and sex. Add more profiles for family members." },
  { icon: Pill, title: "Add the medicines", text: "Type a name, or use a prescription photo or a pill photo." },
  { icon: ShieldCheck, title: "Read the alerts", text: "See the safety score, the interaction alerts and the organ load." },
  { icon: Bell, title: "Stay on track", text: "Turn on reminders, add lab results and ask the assistant." },
];

const FAQ = [
  { q: "Does MEDILENS need the internet?", a: "No. It runs fully on this computer, so it works without any connection." },
  { q: "Is my data shared with anyone?", a: "No. Your data is stored on this computer only. The person who runs the laptop can help with support, and every time they open your data it is logged." },
  { q: "Can it replace my doctor?", a: "No. It is a safety helper. Always check with a doctor or pharmacist before changing a medicine." },
  { q: "Which languages does it support?", a: "English, Urdu and Roman Urdu. You can switch at any time from the top of the page." },
];

const reveal = {
  initial: { opacity: 0, y: 18 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: "-60px" },
  transition: { duration: 0.45, ease: "easeOut" },
};

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-2.5" aria-label="MEDILENS">
      <span className="brand-mark !h-9 !w-9 !rounded-xl">
        <ShieldCheck size={19} strokeWidth={2.4} />
      </span>
      <span data-notranslate className="text-[17px] font-extrabold tracking-tight">
        MEDILENS
      </span>
    </Link>
  );
}

function LanguagePicker() {
  const { lang, setLang } = useLanguage();
  return (
    <div role="radiogroup" aria-label="Language" className="flex rounded-xl p-0.5" style={{ background: "var(--chip)" }}>
      {LANGUAGES.map((option) => (
        <button
          key={option.id}
          type="button"
          role="radio"
          aria-checked={lang === option.id}
          onClick={() => setLang(option.id)}
          data-notranslate
          className={`cursor-pointer rounded-[10px] px-2.5 py-1.5 text-xs font-bold transition-colors ${
            lang === option.id ? "bg-[var(--card-bg)] text-ink shadow-sm" : "text-muted hover:text-ink"
          }`}
        >
          {option.id === "en" ? "EN" : option.id === "ur" ? "اردو" : "RO"}
        </button>
      ))}
    </div>
  );
}

function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b" style={{ background: "color-mix(in srgb, var(--page) 88%, transparent)", borderColor: "var(--line)", backdropFilter: "blur(14px)" }}>
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
        <Logo />
        <nav aria-label="Sections" className="hidden items-center gap-1 md:flex">
          {NAV.map((entry) => (
            <a key={entry.href} href={entry.href} className="rounded-lg px-3.5 py-2 text-sm font-semibold text-muted transition-colors hover:text-ink">
              {entry.label}
            </a>
          ))}
        </nav>
        <div className="flex items-center gap-2 sm:gap-3">
          <LanguagePicker />
          <Link to="/login" className="hidden rounded-xl px-3.5 py-2 text-sm font-bold text-ink hover:bg-[var(--chip)] sm:block">
            Sign in
          </Link>
          <Link to="/signup" className="btn-accent !px-4 !py-2">
            Sign up
          </Link>
        </div>
      </div>
    </header>
  );
}

function PreviewRing() {
  const radius = 46;
  const circumference = 2 * Math.PI * radius;
  return (
    <svg width="120" height="120" viewBox="0 0 120 120" aria-hidden="true">
      <circle cx="60" cy="60" r={radius} fill="none" stroke="var(--track)" strokeWidth="10" />
      <circle
        cx="60"
        cy="60"
        r={radius}
        fill="none"
        stroke="var(--ok)"
        strokeWidth="10"
        strokeLinecap="round"
        strokeDasharray={`${circumference * 0.92} ${circumference}`}
        transform="rotate(-90 60 60)"
      />
      <text x="60" y="66" textAnchor="middle" fontSize="28" fontWeight="800" fill="var(--ink)">
        92
      </text>
    </svg>
  );
}

function HeroPreview() {
  return (
    <div className="relative mx-auto w-full max-w-[34rem]">
      <div className="absolute -inset-6 -z-10 rounded-[2.5rem]" style={{ background: "linear-gradient(145deg, color-mix(in srgb, var(--accent) 14%, transparent), transparent 70%)" }} />
      <div className="glass-card p-5 sm:p-6 sm:pb-12">
        <div className="flex items-center justify-between">
          <p className="text-sm font-extrabold">Medicine safety check</p>
          <span className="chip">
            <span className="status-dot status-online" />
            Live preview
          </span>
        </div>
        <div className="mt-4 grid grid-cols-[auto_1fr] items-center gap-5">
          <PreviewRing />
          <div>
            <p className="text-xs font-semibold text-muted">Safety score</p>
            <p className="text-2xl font-extrabold">Good</p>
            <div className="mt-3 space-y-2">
              {[
                { name: "Kidney", value: 15, tone: "var(--ok)" },
                { name: "Liver", value: 38, tone: "var(--warn)" },
                { name: "Stomach", value: 22, tone: "var(--ok)" },
              ].map((row) => (
                <div key={row.name} className="flex items-center gap-2.5">
                  <span className="w-14 text-[11px] font-semibold text-muted">{row.name}</span>
                  <span className="h-1.5 flex-1 overflow-hidden rounded-full" style={{ background: "var(--track)" }}>
                    <span className="block h-full rounded-full" style={{ width: `${row.value}%`, background: row.tone }} />
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
        <div className="mt-5 space-y-2.5">
          <div className="alert-row sev-major">
            <p className="text-sm font-bold">
              <span data-notranslate>Warfarin + Ibuprofen</span>
            </p>
            <p className="mt-0.5 text-xs text-muted">May raise the risk of bleeding.</p>
          </div>
          <div className="alert-row sev-minor">
            <p className="text-sm font-bold">
              <span data-notranslate>Panadol 500 mg</span>
            </p>
            <p className="mt-0.5 text-xs text-muted">No known interactions with the other medicines.</p>
          </div>
        </div>
      </div>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5, duration: 0.5 }}
        className="glass-card absolute -bottom-6 -left-3 hidden items-center sm:flex gap-3 px-4 py-3 sm:-left-8"
      >
        <span className="icon-orb tone-ok !h-10 !w-10">
          <WifiOff size={18} />
        </span>
        <span className="text-sm font-bold">No internet needed</span>
      </motion.div>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.7, duration: 0.5 }}
        className="glass-card absolute -bottom-6 -right-2 hidden items-center sm:flex gap-3 px-4 py-3 sm:-right-6"
      >
        <span className="icon-orb tone-accent !h-10 !w-10">
          <Lock size={18} />
        </span>
        <span className="text-sm font-bold">Data stays on your computer</span>
      </motion.div>
    </div>
  );
}

function Hero() {
  return (
    <section className="relative overflow-hidden" style={{ background: "var(--hero)" }}>
      <div className="mx-auto grid max-w-6xl items-center gap-14 px-4 pb-24 pt-14 sm:px-6 lg:grid-cols-[1.05fr_1fr] lg:pb-28 lg:pt-20">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
          <span className="chip !bg-[var(--card-bg)] !text-accent">
            <ShieldCheck size={13} />
            Offline patient safety dashboard
          </span>
          <h1 className="mt-5 text-4xl font-extrabold leading-[1.08] tracking-tight sm:text-5xl lg:text-[3.5rem]">
            Know your medicines.
            <span className="block text-accent">Stay safe.</span>
          </h1>
          <p className="mt-5 max-w-xl text-base leading-relaxed text-muted sm:text-lg">
            MEDILENS checks your medicines, lab results and prescriptions on your own computer, and explains every risk in plain English, Urdu or Roman Urdu.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link to="/signup" className="btn-accent !px-6 !py-3.5 !text-[15px]">
              Get started free
              <ArrowRight size={17} />
            </Link>
            <a href="#how" className="inline-flex items-center gap-2 rounded-xl border px-6 py-3.5 text-[15px] font-bold transition-colors hover:bg-[var(--card-bg)]" style={{ borderColor: "var(--line)" }}>
              See how it works
            </a>
          </div>
          <dl className="mt-12 grid max-w-xl grid-cols-2 gap-x-8 gap-y-6 sm:grid-cols-4">
            {STATS.map((stat) => (
              <div key={stat.label}>
                <dt className="text-2xl font-extrabold tracking-tight">{stat.value}</dt>
                <dd className="mt-0.5 text-xs font-semibold leading-snug text-muted">{stat.label}</dd>
              </div>
            ))}
          </dl>
        </motion.div>
        <HeroPreview />
      </div>
    </section>
  );
}

function SectionHead({ eyebrow, title }) {
  return (
    <motion.div {...reveal} className="mx-auto max-w-2xl text-center">
      <p className="text-xs font-extrabold uppercase tracking-[0.14em] text-accent">{eyebrow}</p>
      <h2 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">{title}</h2>
    </motion.div>
  );
}

function Features() {
  return (
    <section id="features" className="scroll-mt-20 py-20 sm:py-24">
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <SectionHead eyebrow="What it does" title="Everything you need to take medicines safely" />
        <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map(({ icon: Icon, title, text }, index) => (
            <motion.article key={title} {...reveal} transition={{ ...reveal.transition, delay: (index % 4) * 0.06 }} className="glass-card interactive p-6">
              <span className="icon-orb tone-accent">
                <Icon size={21} />
              </span>
              <h3 className="mt-5 text-[17px] font-extrabold">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted">{text}</p>
            </motion.article>
          ))}
        </div>
      </div>
    </section>
  );
}

function OrganShowcase() {
  const markers = [
    { x: BODY_PHOTO.spots.liver.x, y: BODY_PHOTO.spots.liver.y, tone: "var(--ok)", n: 1 },
    { x: BODY_PHOTO.spots.stomach.x, y: BODY_PHOTO.spots.stomach.y, tone: "var(--danger)", n: 2 },
    { x: BODY_PHOTO.spots.kidney.x, y: BODY_PHOTO.spots.kidney.y, tone: "var(--warn)", n: 1 },
  ];
  return (
    <section className="py-6 sm:py-10">
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="glass-card grid items-center gap-8 overflow-hidden p-6 sm:p-10 lg:grid-cols-2">
          <motion.div {...reveal}>
            <p className="text-xs font-extrabold uppercase tracking-[0.14em] text-accent">Organ stress meter</p>
            <h2 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">See the load on your organs</h2>
            <p className="mt-4 text-base leading-relaxed text-muted">
              Every medicine puts some work on the kidneys, liver or stomach. MEDILENS adds it up and shows it on a body map, so you can see which organ needs care.
            </p>
            <ul className="mt-6 space-y-3">
              {["Tap an organ to see what adds load", "Medicines, lab results and age all count", "Low, moderate and high in simple colours"].map((line) => (
                <li key={line} className="flex items-start gap-3 text-sm font-semibold">
                  <span className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full" style={{ background: "color-mix(in srgb, var(--ok) 16%, transparent)", color: "var(--ok)" }}>
                    <Check size={12} strokeWidth={3} />
                  </span>
                  {line}
                </li>
              ))}
            </ul>
            <Link to="/signup" className="btn-accent mt-8 !px-5 !py-3">
              Create account
              <ArrowRight size={16} />
            </Link>
          </motion.div>
          <motion.div {...reveal} className="rounded-2xl" style={{ background: "radial-gradient(60% 60% at 50% 45%, var(--card-bg), var(--well-bg))" }}>
            <svg viewBox="0 0 400 800" role="img" aria-label="Body map showing kidney, liver and stomach load" className="mx-auto block h-[30rem] w-full">
              <image href={BODY_PHOTO.src} x="0" y="0" width="400" height="800" preserveAspectRatio="xMidYMid meet" />
              {markers.map((marker) => (
                <g key={marker.x}>
                  <circle cx={marker.x} cy={marker.y} r="15" fill={marker.tone} stroke="#fff" strokeWidth="3.5" />
                  <text x={marker.x} y={marker.y + 4.5} textAnchor="middle" fontSize="13" fontWeight="800" fill="#fff">
                    {marker.n}
                  </text>
                </g>
              ))}
            </svg>
          </motion.div>
        </div>
      </div>
    </section>
  );
}

function Benefits() {
  return (
    <section id="benefits" className="scroll-mt-20 py-20 sm:py-24">
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <SectionHead eyebrow="Why it helps" title="Built to prevent mistakes at home" />
        <div className="mt-14 grid gap-x-10 gap-y-10 sm:grid-cols-2">
          {BENEFITS.map(({ icon: Icon, title, text }) => (
            <motion.div key={title} {...reveal} className="flex gap-5">
              <span className="icon-orb tone-ok !h-12 !w-12 !rounded-2xl">
                <Icon size={22} />
              </span>
              <div>
                <h3 className="text-lg font-extrabold">{title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-muted">{text}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

function HowItWorks() {
  return (
    <section id="how" className="scroll-mt-20 py-20 sm:py-24" style={{ background: "var(--card-bg)" }}>
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <SectionHead eyebrow="Five steps" title="From sign up to safe medicines" />
        <ol className="relative mt-16 grid gap-10 lg:grid-cols-5 lg:gap-6">
          <span aria-hidden="true" className="absolute left-0 right-0 top-7 hidden h-px lg:block" style={{ background: "var(--line)", margin: "0 10%" }} />
          {STEPS.map(({ icon: Icon, title, text }, index) => (
            <motion.li key={title} {...reveal} transition={{ ...reveal.transition, delay: index * 0.07 }} className="relative flex gap-5 lg:block lg:text-center">
              <span className="relative z-10 grid h-14 w-14 shrink-0 place-items-center rounded-2xl text-white lg:mx-auto" style={{ background: "var(--button-bg)", boxShadow: "var(--button-shadow)" }}>
                <Icon size={22} />
                <span data-notranslate className="absolute -right-2 -top-2 grid h-6 w-6 place-items-center rounded-full border-2 text-[11px] font-extrabold text-ink" style={{ background: "var(--card-bg)", borderColor: "var(--page)" }}>
                  {index + 1}
                </span>
              </span>
              <div className="lg:mt-5">
                <h3 className="text-base font-extrabold">{title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-muted">{text}</p>
              </div>
            </motion.li>
          ))}
        </ol>
      </div>
    </section>
  );
}

function Faq() {
  const [open, setOpen] = useState(0);
  return (
    <section id="faq" className="scroll-mt-20 py-20 sm:py-24">
      <div className="mx-auto max-w-3xl px-4 sm:px-6">
        <SectionHead eyebrow="Questions" title="Common questions" />
        <div className="mt-12 space-y-3">
          {FAQ.map((entry, index) => {
            const isOpen = open === index;
            return (
              <div key={entry.q} className="glass-card overflow-hidden">
                <button
                  type="button"
                  aria-expanded={isOpen}
                  onClick={() => setOpen(isOpen ? -1 : index)}
                  className="flex w-full cursor-pointer items-center justify-between gap-4 px-6 py-5 text-left"
                >
                  <span className="text-[15px] font-extrabold">{entry.q}</span>
                  <ChevronDown size={18} className={`shrink-0 text-muted transition-transform ${isOpen ? "rotate-180" : ""}`} />
                </button>
                {isOpen && <p className="px-6 pb-5 text-sm leading-relaxed text-muted">{entry.a}</p>}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

function CallToAction() {
  return (
    <section className="px-4 pb-20 sm:px-6">
      <motion.div {...reveal} className="mx-auto max-w-6xl overflow-hidden rounded-[1.75rem] px-6 py-14 text-center text-white sm:px-12" style={{ background: "linear-gradient(135deg, #1e40af, #2563eb 55%, #0ea5e9)" }}>
        <h2 className="mx-auto max-w-2xl text-3xl font-extrabold tracking-tight sm:text-4xl">Start checking your medicines today</h2>
        <p className="mx-auto mt-3 max-w-lg text-base text-white/80">It is free, private and takes one minute to set up.</p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Link to="/signup" className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3.5 text-[15px] font-bold text-[#1e40af] transition-transform hover:-translate-y-0.5">
            Create account
            <ArrowRight size={16} />
          </Link>
          <Link to="/login" className="inline-flex items-center gap-2 rounded-xl border border-white/40 px-6 py-3.5 text-[15px] font-bold text-white transition-colors hover:bg-white/10">
            Sign in
          </Link>
        </div>
      </motion.div>
    </section>
  );
}

function Footer() {
  return (
    <footer className="border-t py-10" style={{ borderColor: "var(--line)" }}>
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 text-center sm:px-6 md:flex-row md:text-left">
        <Logo />
        <p className="max-w-xl text-xs leading-relaxed text-muted">MEDILENS is a safety helper. It does not replace a doctor or pharmacist.</p>
        <p className="text-xs font-semibold text-muted">Built by Muhammad Mubashar</p>
      </div>
    </footer>
  );
}

export default function Landing() {
  return (
    <div className="min-h-screen">
      <Navbar />
      <main>
        <Hero />
        <Features />
        <OrganShowcase />
        <Benefits />
        <HowItWorks />
        <Faq />
        <CallToAction />
      </main>
      <Footer />
    </div>
  );
}
