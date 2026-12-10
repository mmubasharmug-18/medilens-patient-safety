import { AnimatePresence } from "framer-motion";
import { useEffect, useRef } from "react";
import { Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import BottomNav from "./components/BottomNav.jsx";
import PageTransition from "./components/PageTransition.jsx";
import ReminderWatcher from "./components/ReminderWatcher.jsx";
import Sidebar from "./components/Sidebar.jsx";
import TopBar from "./components/TopBar.jsx";
import { useAuth } from "./lib/auth.jsx";
import { useLanguage } from "./lib/language.jsx";
import { usePatients } from "./lib/patients.jsx";
import { navItems } from "./nav.js";
import ComingSoon from "./pages/ComingSoon.jsx";
import Check from "./pages/Check.jsx";
import Reminders from "./pages/Reminders.jsx";
import Graph from "./pages/Graph.jsx";
import Labs from "./pages/Labs.jsx";
import Medicines from "./pages/Medicines.jsx";
import Organs from "./pages/Organs.jsx";
import Overview from "./pages/Overview.jsx";
import Settings from "./pages/Settings.jsx";
import Admin from "./pages/Admin.jsx";
import Assistant from "./pages/Assistant.jsx";
import Landing from "./pages/Landing.jsx";
import Login from "./pages/Login.jsx";

const pages = {
  "/medicines": Medicines,
  "/graph": Graph,
  "/labs": Labs,
  "/organs": Organs,
  "/check": Check,
  "/reminders": Reminders,
  "/assistant": Assistant,
  "/settings": Settings,
  "/admin": Admin,
};

export default function App() {
  const { user, loading } = useAuth();
  const location = useLocation();
  const { activeId } = usePatients();
  const navigate = useNavigate();
  const seenUser = useRef(undefined);
  const { bindUser } = useLanguage();

  useEffect(() => {
    if (loading) return;
    bindUser(user ? String(user.id) : null);
  }, [user, loading, bindUser]);

  useEffect(() => {
    if (loading) return;
    const current = user ? user.id : null;
    if (seenUser.current === undefined) {
      seenUser.current = current;
      return;
    }
    if (seenUser.current !== current) {
      seenUser.current = current;
      navigate("/", { replace: true });
    }
  }, [user, loading, navigate]);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);

  if (loading) {
    return (
      <div className="relative grid min-h-screen place-items-center">
          <p className="relative z-10 text-sm font-semibold text-muted" role="status">
          Loading MEDILENS
        </p>
      </div>
    );
  }

  if (!user) {
    if (location.pathname === "/") return <Landing />;
    if (["/login", "/signup", "/reset"].includes(location.pathname)) return <Login path={location.pathname} />;
    return <Navigate to="/" replace />;
  }

  return (
    <div className="relative min-h-screen">
      <div className="relative z-10 mx-auto flex max-w-[1600px] gap-6 p-4 sm:p-6 lg:gap-10 lg:pl-3">
        <Sidebar />
        <div className="min-w-0 flex-1 pb-28 lg:pb-6">
          <TopBar />
          <AnimatePresence mode="wait">
            <PageTransition key={`${location.pathname}-${activeId}`}>
              <Routes location={location}>
                <Route path="/" element={<Overview />} />
                {navItems
                  .filter((entry) => entry.path !== "/")
                  .map((entry) => {
                    const Page = pages[entry.path];
                    if (entry.adminOnly && user.role !== "admin") return null;
                    return (
                      <Route key={entry.path} path={entry.path} element={Page ? <Page /> : <ComingSoon entry={entry} />} />
                    );
                  })}
                <Route path="/family" element={<Navigate to="/reminders" replace />} />
                <Route path="/account" element={<Navigate to="/settings" replace />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </PageTransition>
          </AnimatePresence>
        </div>
      </div>
      <ReminderWatcher />
      <BottomNav />
    </div>
  );
}
