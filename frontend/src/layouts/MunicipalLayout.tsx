import { useState } from "react";
import { NavLink, Outlet, useLocation, Link } from "react-router-dom";
import {
  BarChart3,
  Bell,
  Building2,
  ChevronRight,
  ClipboardList,
  Construction,
  Droplets,
  FileText,
  LayoutDashboard,
  MapPin,
  Menu,
  Plus,
  Search,
  Settings,
  Trash2,
  Users,
  X,
} from "lucide-react";
import { Badge, Button } from "@/components/ui";
import { cn } from "@/utils/cn";

export const MUNICIPAL_NAV_ITEMS = [
  { label: "Overview", to: "/app/overview", icon: LayoutDashboard },
  { label: "City Map", to: "/app/map", icon: MapPin },
  { label: "Complaints", to: "/app/complaints", icon: ClipboardList },
  { label: "Waste Management", to: "/app/waste", icon: Trash2 },
  { label: "Water Management", to: "/app/water", icon: Droplets },
  { label: "Road Infrastructure", to: "/app/roads", icon: Construction },
  { label: "Department Management", to: "/app/departments", icon: Building2 },
  { label: "Field Operations", to: "/app/field-operations", icon: Users },
  { label: "Analytics", to: "/app/analytics", icon: BarChart3 },
  { label: "Reports", to: "/app/reports", icon: FileText },
  { label: "Notifications", to: "/app/notifications", icon: Bell },
  { label: "Settings", to: "/app/settings", icon: Settings },
];

export function MunicipalLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const location = useLocation();

  const segments = location.pathname.split("/").filter(Boolean);
  const currentLabel =
    MUNICIPAL_NAV_ITEMS.find((item) => location.pathname.startsWith(item.to))
      ?.label ?? "Console";

  return (
    <div className="min-h-screen bg-canvas flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-ink/30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 w-64 bg-surface border-r border-violet-border flex flex-col transition-transform duration-200 lg:static lg:translate-x-0",
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="h-16 px-5 border-b border-violet-border flex items-center justify-between">
          <Link to="/app/overview" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-primary text-white font-bold text-sm flex items-center justify-center">
              UP
            </div>
            <div>
              <span className="font-bold text-sm text-ink block leading-none">
                UrbanPulse
              </span>
              <span className="text-[11px] text-ink-secondary">
                Municipal Console
              </span>
            </div>
          </Link>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden text-ink-secondary hover:text-ink"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto p-3 space-y-1">
          {MUNICIPAL_NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  cn(
                    "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                    isActive
                      ? "bg-primary-soft text-primary"
                      : "text-ink-secondary hover:bg-canvas hover:text-ink"
                  )
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-4 border-t border-violet-border">
          <Link
            to="/"
            className="block text-xs font-medium text-primary hover:underline"
          >
            Switch to Citizen Portal →
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-surface border-b border-violet-border px-4 lg:px-6 flex items-center justify-between gap-4 sticky top-0 z-20">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg text-ink-secondary hover:bg-canvas"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <nav aria-label="Breadcrumb" className="hidden sm:flex items-center gap-1.5 text-xs text-ink-secondary">
              <span>UrbanPulse</span>
              {segments.length > 0 && <ChevronRight className="h-3.5 w-3.5" />}
              <span className="font-medium text-ink">{currentLabel}</span>
            </nav>
          </div>

          <div className="flex-1 max-w-md hidden md:block">
            <div className="relative">
              <Search className="h-4 w-4 text-ink-muted absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search complaints, zones, officers... (Ctrl+K)"
                className="w-full h-9 pl-9 pr-3 rounded-lg border border-violet-border bg-canvas/70 text-sm text-ink placeholder:text-ink-muted focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
              />
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <Link to="/portal/complaints/new">
              <Button size="sm" variant="secondary" className="hidden sm:inline-flex">
                <Plus className="h-3.5 w-3.5" />
                New Issue
              </Button>
            </Link>
            <Link
              to="/app/notifications"
              className="relative p-2 rounded-lg text-ink-secondary hover:bg-canvas hover:text-ink"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
            </Link>
            <div className="flex items-center gap-2 pl-2 border-l border-violet-border">
              <div className="w-8 h-8 rounded-full bg-primary-soft text-primary text-xs font-semibold flex items-center justify-center">
                CA
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-xs font-medium text-ink leading-none">Municipal User</p>
                <Badge variant="default" className="mt-1 text-[10px] py-0 px-1.5">
                  City Admin
                </Badge>
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-[1440px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
