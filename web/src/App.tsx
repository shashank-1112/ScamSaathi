import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { Navigate, NavLink, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { api, ApiError } from "./api";
import type { Me } from "./types";
import Login from "./pages/Login";
import OverviewPage from "./pages/OverviewPage";
import MemberPage from "./pages/MemberPage";
import AlertPage from "./pages/AlertPage";
import AlertsPage from "./pages/AlertsPage";
import FamilyPage from "./pages/FamilyPage";
import SettingsPage from "./pages/SettingsPage";

interface Session {
  me: Me;
  refresh: () => Promise<void>;
}

const SessionContext = createContext<Session | null>(null);

export function useSession(): Session {
  const s = useContext(SessionContext);
  if (!s) throw new Error("useSession outside a logged-in page");
  return s;
}

function Protected({ children }: { children: React.ReactNode }) {
  const [me, setMe] = useState<Me | null>(null);
  const [state, setState] = useState<"loading" | "ready" | "out" | "error">("loading");
  const [error, setError] = useState("");
  const location = useLocation();

  const refresh = useCallback(async () => {
    try {
      setMe(await api.me());
      setState("ready");
    } catch (e) {
      if (e instanceof ApiError && (e.status === 401 || e.status === 404)) setState("out");
      else {
        setError(e instanceof Error ? e.message : "Could not load your dashboard.");
        setState("error");
      }
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  if (state === "loading") return <div className="page-loading" aria-busy="true">Loading your family…</div>;
  if (state === "out") return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (state === "error" || !me) return <div className="page-loading">{error}</div>;
  return (
    <SessionContext.Provider value={{ me, refresh }}>
      <Shell>{children}</Shell>
    </SessionContext.Provider>
  );
}

function Shell({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const logout = async () => {
    await api.logout().catch(() => undefined);
    navigate("/login", { replace: true });
  };
  return (
    <div className="shell">
      <header className="topbar">
        <div className="topbar-inner">
          <NavLink to="/" className="brand" aria-label="ScamSaathi home">
            <img src="/icon.svg" alt="" width={28} height={28} />
            <span>ScamSaathi</span>
          </NavLink>
          <nav className="nav" aria-label="Main">
            <NavLink to="/" end>Overview</NavLink>
            <NavLink to="/alerts">Alerts</NavLink>
            <NavLink to="/family">Family</NavLink>
            <NavLink to="/settings">Settings</NavLink>
          </nav>
          <button className="btn-quiet logout" onClick={logout}>Log out</button>
        </div>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Protected><OverviewPage /></Protected>} />
      <Route path="/alerts" element={<Protected><AlertsPage /></Protected>} />
      <Route path="/alerts/:id" element={<Protected><AlertPage /></Protected>} />
      <Route path="/members/:id" element={<Protected><MemberPage /></Protected>} />
      <Route path="/family" element={<Protected><FamilyPage /></Protected>} />
      <Route path="/settings" element={<Protected><SettingsPage /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
