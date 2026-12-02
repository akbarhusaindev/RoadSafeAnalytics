import { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  BarChart3,
  BrainCircuit,
  Clock,
  Database,
  FileSpreadsheet,
  LayoutDashboard,
  MapPin,
  Menu,
  Moon,
  Settings,
  ShieldAlert,
  Sun,
  X,
} from "lucide-react";

const NAV_GROUPS = [
  {
    heading: "Monitoring",
    items: [
      { to: "/", label: "Overview", icon: LayoutDashboard },
      { to: "/accidents", label: "Incident Analysis", icon: BarChart3 },
      { to: "/time", label: "Temporal Patterns", icon: Clock },
    ],
  },
  {
    heading: "Geospatial & Risk",
    items: [
      { to: "/locations", label: "Map & Hotspots", icon: MapPin },
      { to: "/risk", label: "Risk Zones", icon: ShieldAlert },
      { to: "/ml", label: "Severity Models", icon: BrainCircuit },
    ],
  },
  {
    heading: "Data & Output",
    items: [
      { to: "/datasets", label: "Datasets & Sources", icon: Database },
      { to: "/reports", label: "Reports & Export", icon: FileSpreadsheet },
      { to: "/settings", label: "Settings", icon: Settings },
    ],
  },
];

export function DashboardLayout({
  children,
  activeDataset,
  datasets = [],
  activeDatasetId = "",
  onSelectDataset,
  resolvedTheme,
  onToggleTheme,
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navLinkClass = ({ isActive }) =>
    `flex items-center gap-2.5 rounded-md px-3 py-2 text-[13px] font-medium transition-colors border-l-2 ${
      isActive
        ? "border-blue-600 bg-blue-50/80 text-blue-700 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-400"
        : "border-transparent text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/60 dark:hover:text-slate-100"
    }`;

  return (
    <div className="min-h-screen flex bg-[#f4f6f8] dark:bg-[#0b0f17] text-slate-900 dark:text-slate-100">
      <a href="#main-content" className="skip-link visually-hidden">
        Skip to main content
      </a>

      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/50 lg:hidden"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}

      <aside
        className={`no-print fixed inset-y-0 left-0 z-50 w-60 shrink-0 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-[#121824] flex flex-col transition-transform duration-150 lg:static lg:translate-x-0 ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between gap-2 px-4 h-14 border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="h-7 w-7 rounded bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center text-xs font-bold tracking-tight">
              RS
            </div>
            <div className="leading-tight">
              <span className="block text-sm font-bold tracking-tight text-slate-900 dark:text-white">
                RoadSafe
              </span>
              <span className="block text-[10px] uppercase tracking-wider text-slate-500 dark:text-slate-400">
                Crash Analytics
              </span>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="lg:hidden rounded p-1 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
            aria-label="Close navigation menu"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <nav aria-label="Primary" className="flex-1 overflow-y-auto px-2.5 py-4 space-y-5">
          {NAV_GROUPS.map((group) => (
            <div key={group.heading}>
              <p className="px-3 mb-1.5 text-[10px] font-semibold uppercase tracking-widest text-slate-400 dark:text-slate-500">
                {group.heading}
              </p>
              <ul className="space-y-0.5">
                {group.items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <li key={item.to}>
                      <NavLink
                        to={item.to}
                        end={item.to === "/"}
                        onClick={() => setMobileOpen(false)}
                        className={navLinkClass}
                      >
                        <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                        <span>{item.label}</span>
                      </NavLink>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </nav>

        <div className="px-4 py-3 border-t border-slate-200 dark:border-slate-800 text-[11px] text-slate-500 dark:text-slate-400">
          <span>{datasets.length} country/custom datasets loaded</span>
        </div>
      </aside>

      <div className="flex-1 min-w-0 flex flex-col">
        <header className="no-print sticky top-0 z-30 h-14 border-b border-slate-200 dark:border-slate-800 bg-white/95 dark:bg-[#121824]/95 backdrop-blur px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded border border-slate-200 dark:border-slate-700 p-1.5 text-slate-600 dark:text-slate-300"
              aria-label="Open navigation menu"
            >
              <Menu className="h-4 w-4" />
            </button>

            <div className="flex items-center gap-2 min-w-0">
              <label htmlFor="topbar-dataset-select" className="text-xs font-medium text-slate-500 dark:text-slate-400 shrink-0 hidden sm:inline">
                Dataset:
              </label>
              {datasets.length > 0 && onSelectDataset ? (
                <select
                  id="topbar-dataset-select"
                  value={activeDatasetId}
                  onChange={(e) => onSelectDataset(e.target.value)}
                  className="max-w-[240px] sm:max-w-md rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1 text-xs sm:text-[13px] font-semibold text-slate-900 dark:text-slate-100"
                >
                  {datasets.map((ds) => (
                    <option key={ds.id} value={ds.id}>
                      {ds.name} ({ds.row_count_cleaned.toLocaleString()})
                    </option>
                  ))}
                </select>
              ) : (
                <span className="text-sm font-semibold truncate">Loading...</span>
              )}
              {activeDataset && (
                <span className="hidden md:inline-block text-[11px] text-slate-500 dark:text-slate-400 truncate max-w-xs">
                  {activeDataset.missing_coords_count === activeDataset.row_count_cleaned
                    ? "Non-GPS tabular schema"
                    : `${(activeDataset.row_count_cleaned - activeDataset.missing_coords_count).toLocaleString()} geocoded`}
                </span>
              )}
            </div>
          </div>

          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={resolvedTheme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-[#0b0f17] px-2.5 py-1.5 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
          >
            {resolvedTheme === "dark" ? (
              <>
                <Sun className="h-3.5 w-3.5 text-amber-400" aria-hidden="true" />
                <span className="hidden sm:inline">Light</span>
              </>
            ) : (
              <>
                <Moon className="h-3.5 w-3.5 text-slate-600" aria-hidden="true" />
                <span className="hidden sm:inline">Dark</span>
              </>
            )}
          </button>
        </header>

        <main id="main-content" tabIndex={-1} className="flex-1 p-4 sm:p-6 space-y-5 max-w-[1600px] w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
