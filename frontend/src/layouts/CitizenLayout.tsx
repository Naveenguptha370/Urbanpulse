import { Link, NavLink, Outlet } from "react-router-dom";
import { Building2, ClipboardCheck, Home, PlusCircle, User } from "lucide-react";
import { Button } from "@/components/ui";
import { cn } from "@/utils/cn";

export function CitizenLayout() {
  return (
    <div className="min-h-screen bg-canvas flex flex-col">
      <header className="bg-surface border-b border-violet-border sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-primary text-white font-bold text-sm flex items-center justify-center">
              UP
            </div>
            <div>
              <span className="font-bold text-base text-ink block leading-none">
                UrbanPulse
              </span>
              <span className="text-[11px] text-ink-secondary">
                Citizen Services Portal
              </span>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {[
              { to: "/", label: "Home", icon: Home, end: true },
              { to: "/portal/complaints", label: "My Complaints", icon: ClipboardCheck },
              { to: "/portal/complaints/new", label: "Report Issue", icon: PlusCircle },
              { to: "/portal/profile", label: "Profile", icon: User },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    cn(
                      "inline-flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors",
                      isActive
                        ? "bg-primary-soft text-primary"
                        : "text-ink-secondary hover:bg-canvas hover:text-ink"
                    )
                  }
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </NavLink>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            <Link to="/app/overview">
              <Button variant="outline" size="sm">
                <Building2 className="h-3.5 w-3.5" />
                Municipal Console
              </Button>
            </Link>
            <Link to="/login">
              <Button size="sm">Sign In</Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8">
        <Outlet />
      </main>

      <footer className="bg-surface border-t border-violet-border py-6 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-ink-secondary">
          <p>UrbanPulse — Empowering Cities. Connecting Communities.</p>
          <p>Local Smart City Intelligence Platform</p>
        </div>
      </footer>
    </div>
  );
}
