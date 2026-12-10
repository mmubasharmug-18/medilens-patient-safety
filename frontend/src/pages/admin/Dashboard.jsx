import { Activity, FlaskConical, LogIn, MessageCircle, Pill, ShieldAlert, TriangleAlert, Users } from "lucide-react";
import AnimatedNumber from "../../components/AnimatedNumber.jsx";
import StatCard from "../../components/StatCard.jsx";
import { adminDashboard } from "../../lib/api.js";
import { useFetch } from "../../lib/hooks.js";
import { Loading } from "./shared.jsx";

export default function Dashboard() {
  const { data, error, reload } = useFetch(() => adminDashboard());
  if (!data) return <Loading error={error} reload={reload} />;
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard icon={Users} label="Total users" hint={`${data.admins} admin${data.admins === 1 ? "" : "s"}`}>
        <AnimatedNumber value={data.users} />
      </StatCard>
      <StatCard icon={Activity} label="Signed in now" tone="ok" hint="Users with a live session">
        <AnimatedNumber value={data.signed_in_now} />
      </StatCard>
      <StatCard icon={LogIn} label="Logins today" hint="Successful sign-ins">
        <AnimatedNumber value={data.logins_today} />
      </StatCard>
      <StatCard icon={ShieldAlert} label="Failed logins today" tone={data.failed_logins_today > 0 ? "warn" : "ok"} hint="Wrong passwords and locked accounts">
        <AnimatedNumber value={data.failed_logins_today} />
      </StatCard>
      <StatCard icon={TriangleAlert} label="Alerts raised" tone={data.alerts_raised > 0 ? "warn" : "ok"} hint="Across all user profiles">
        <AnimatedNumber value={data.alerts_raised} />
      </StatCard>
      <StatCard icon={Pill} label="Medicines stored" hint="In user profiles">
        <AnimatedNumber value={data.medicines} />
      </StatCard>
      <StatCard icon={FlaskConical} label="Medicines checked" hint="Check Before You Buy runs">
        <AnimatedNumber value={data.medicines_checked} />
      </StatCard>
      <StatCard icon={MessageCircle} label="Chatbot questions" hint="Asked to the Health Assistant">
        <AnimatedNumber value={data.chatbot_questions} />
      </StatCard>
    </div>
  );
}
