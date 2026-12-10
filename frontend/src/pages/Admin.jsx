import { Activity as ActivityIcon, BookOpen, Database, Gauge, KeyRound, ServerCog, ShieldAlert, Users as UsersIcon } from "lucide-react";
import { useState } from "react";
import Activity from "./admin/Activity.jsx";
import Dashboard from "./admin/Dashboard.jsx";
import Drugs from "./admin/Drugs.jsx";
import Knowledge from "./admin/Knowledge.jsx";
import Logins from "./admin/Logins.jsx";
import Security from "./admin/Security.jsx";
import System from "./admin/System.jsx";
import Users from "./admin/Users.jsx";

const SECTIONS = [
  { id: "dashboard", label: "Dashboard", icon: Gauge, view: Dashboard },
  { id: "users", label: "Users", icon: UsersIcon, view: Users },
  { id: "activity", label: "Activity", icon: ActivityIcon, view: Activity },
  { id: "logins", label: "Logins", icon: KeyRound, view: Logins },
  { id: "security", label: "Security", icon: ShieldAlert, view: Security },
  { id: "drugs", label: "Drug data", icon: Database, view: Drugs },
  { id: "knowledge", label: "Knowledge base", icon: BookOpen, view: Knowledge },
  { id: "system", label: "System", icon: ServerCog, view: System },
];

export default function Admin() {
  const [active, setActive] = useState("dashboard");
  const View = SECTIONS.find((section) => section.id === active).view;
  return (
    <div className="space-y-5">
      <div role="tablist" aria-label="Admin sections" className="flex gap-2 overflow-x-auto pb-1">
        {SECTIONS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={active === id}
            onClick={() => setActive(id)}
            className={`chip shrink-0 cursor-pointer ${active === id ? "!border-transparent !bg-[var(--button-bg)] !text-white shadow-[var(--button-shadow)]" : ""}`}
          >
            <Icon size={14} aria-hidden="true" />
            {label}
          </button>
        ))}
      </div>
      <View />
    </div>
  );
}
