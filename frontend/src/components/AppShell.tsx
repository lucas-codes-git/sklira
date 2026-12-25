import {
  Activity,
  Clock3,
  Dumbbell,
  House,
  ListChecks,
  LogOut,
  Moon,
  Sun,
} from "lucide-react";
import type { ReactNode } from "react";
import type { User } from "../types";

export type AppSection = "today" | "routines" | "exercises" | "history";

interface AppShellProps {
  user: User;
  section: AppSection;
  focused?: boolean;
  theme: "dark" | "light";
  onNavigate: (section: AppSection) => void;
  onToggleTheme: () => void;
  onLogout: () => void;
  children: ReactNode;
}

const navigation = [
  { id: "today", label: "Today", icon: House },
  { id: "routines", label: "Routines", icon: ListChecks },
  { id: "exercises", label: "Exercises", icon: Dumbbell },
  { id: "history", label: "History", icon: Clock3 },
] as const;

function Navigation({
  section,
  onNavigate,
  mobile = false,
}: {
  section: AppSection;
  onNavigate: (section: AppSection) => void;
  mobile?: boolean;
}) {
  return (
    <nav aria-label="Main navigation" className={mobile ? "bottom-nav" : "side-nav"}>
      {navigation.map(({ id, label, icon: Icon }) => (
        <button
          aria-current={section === id ? "page" : undefined}
          className={`nav-item ${section === id ? "is-current" : ""}`}
          key={id}
          onClick={() => onNavigate(id)}
          type="button"
        >
          <Icon size={20} strokeWidth={section === id ? 2.2 : 1.8} />
          <span>{label}</span>
        </button>
      ))}
    </nav>
  );
}

export function AppShell({
  user,
  section,
  focused = false,
  theme,
  onNavigate,
  onToggleTheme,
  onLogout,
  children,
}: AppShellProps) {
  const displayName = user.name?.trim() || user.email.split("@")[0] || "Athlete";

  return (
    <div className={`app-shell ${focused ? "is-focused" : ""}`}>
      {!focused && (
        <aside className="sidebar">
          <a aria-label="Sklira home" className="brand-lockup" href="/">
            <span className="brand-mark"><Activity size={20} /></span>
            <span>sklira</span>
          </a>
          <span className="sidebar-label">YOUR TRAINING</span>
          <Navigation onNavigate={onNavigate} section={section} />
          <div className="sidebar-bottom">
            <button className="user-card" onClick={onLogout} type="button">
              <span className="avatar">{displayName.slice(0, 1).toUpperCase()}</span>
              <span className="user-card-copy">
                <strong>{displayName}</strong>
                <small>Sign out</small>
              </span>
              <LogOut aria-hidden="true" size={17} />
            </button>
          </div>
        </aside>
      )}

      <div className="app-content">
        <header className="topbar">
          <div className="mobile-brand">
            <a aria-label="Sklira home" className="brand-lockup" href="/">
              <span className="brand-mark"><Activity size={19} /></span>
              <span>sklira</span>
            </a>
            {focused && <span className="topbar-context">Workout in progress</span>}
          </div>
          {!focused && <span className="topbar-greeting">Good to see you, {displayName}</span>}
          <div className="topbar-actions">
            <button
              aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
              className="icon-button"
              onClick={onToggleTheme}
              type="button"
            >
              {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            {!focused && (
              <button
                aria-label="Sign out"
                className="icon-button mobile-logout"
                onClick={onLogout}
                type="button"
              >
                <LogOut size={18} />
              </button>
            )}
          </div>
        </header>
        <main className="page-content">{children}</main>
      </div>

      {!focused && (
        <Navigation mobile onNavigate={onNavigate} section={section} />
      )}
    </div>
  );
}
