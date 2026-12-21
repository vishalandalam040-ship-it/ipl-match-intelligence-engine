import React, { useEffect, useState } from "react";
import {
  Activity,
  ShieldAlert,
  TrendingUp,
  Users,
  Calculator,
  Scale,
  Command,
  PanelLeftClose,
  PanelLeftOpen,
  Radio,
} from "lucide-react";
import { fetchMetadata } from "./api/client";
import StadiumBackground from "./components/StadiumBackground";
import Feature1Estimator from "./components/Feature1Estimator";
import Feature2SquadAuditor from "./components/Feature2SquadAuditor";
import Feature3FragilityTester from "./components/Feature3FragilityTester";
import Feature4MomentumRegime from "./components/Feature4MomentumRegime";
import Feature5DeathEconomy from "./components/Feature5DeathEconomy";
import Feature6ParityChecker from "./components/Feature6ParityChecker";

const TABS = [
  { id: 1, label: "Score & Chase Estimator", desc: "Linear Systems Ax = b", icon: Calculator },
  { id: 2, label: "Squad Role Auditor", desc: "Rank-Nullity & Scholar", icon: Users },
  { id: 3, label: "Injury & Shock Fragility", desc: "IPL 2027 Perturbation", icon: ShieldAlert },
  { id: 4, label: "Momentum & Win Prob", desc: "Eigen-Analysis & Regime", icon: Activity },
  { id: 5, label: "Bowler Death Economy", desc: "Overs 16–20 Predictor", icon: TrendingUp },
  { id: 6, label: "Home-Away Parity", desc: "Root Transforms & Splits", icon: Scale },
];

const THEMES = [
  { id: "obsidian", label: "Obsidian" },
  { id: "gold", label: "Auction Gold" },
  { id: "turf", label: "Daylight Turf" },
];

const FILTERS = [
  { id: "clean", label: "Clean" },
  { id: "bloom", label: "Floodlight" },
  { id: "grid", label: "Tactical Grid" },
];

export default function App() {
  const [activeTab, setActiveTab] = useState(1);
  const [metadata, setMetadata] = useState(null);
  const [error, setError] = useState("");
  const [theme, setTheme] = useState(() => localStorage.getItem("ipl_theme") || "obsidian");
  const [filterMode, setFilterMode] = useState("bloom");
  const [railCollapsed, setRailCollapsed] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    if (theme === "turf") {
      document.documentElement.classList.remove("dark");
    } else {
      document.documentElement.classList.add("dark");
    }
    localStorage.setItem("ipl_theme", theme);
  }, [theme]);

  useEffect(() => {
    const onKeyDown = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((v) => !v);
      } else if (e.key === "Escape") {
        setCmdOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  useEffect(() => {
    fetchMetadata()
      .then(setMetadata)
      .catch((err) => setError(`Backend unavailable: ${err.message}`));
  }, []);

  const currentTab = TABS.find((t) => t.id === activeTab) || TABS[0];

  return (
    <div className="relative min-h-screen overflow-x-hidden">
      <StadiumBackground filterMode={filterMode} />

      {/* Command Header */}
      <header className="sticky top-0 z-30 border-b border-[var(--border-hairline)] bg-[var(--bg-canvas)]/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-emerald-500/15 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
              <Radio className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-display text-base sm:text-lg font-bold tracking-tight">
                IPL &amp; T20 Match-Intelligence Engine
              </h1>
              <p className="text-[11px] text-[var(--text-muted)]">
                IPL 2027 Broadcast Telemetry • 100% Offline Deterministic
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Theme Switcher */}
            <div className="flex items-center rounded-lg p-0.5 surface-elevated text-xs">
              {THEMES.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setTheme(t.id)}
                  className={`px-2.5 py-1 rounded-md font-medium transition ${
                    theme === t.id
                      ? "bg-emerald-500 text-slate-950 font-semibold"
                      : "text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {/* Broadcast Filter */}
            <select
              value={filterMode}
              onChange={(e) => setFilterMode(e.target.value)}
              aria-label="Broadcast Filter"
              className="hidden sm:block rounded-lg px-2.5 py-1.5 text-xs surface-elevated text-[var(--text-primary)]"
            >
              {FILTERS.map((f) => (
                <option key={f.id} value={f.id}>
                  Filter: {f.label}
                </option>
              ))}
            </select>

            {/* Quick-Jump Trigger */}
            <button
              type="button"
              onClick={() => setCmdOpen(true)}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs surface-elevated text-[var(--text-muted)] hover:text-[var(--text-primary)] transition"
            >
              <Command className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Quick Jump</span>
              <kbd className="font-mono text-[10px] px-1 rounded bg-black/20">⌘K</kbd>
            </button>
          </div>
        </div>
      </header>

      {/* Main Workspace: Collapsible Left Rail + Primary Telemetry Stage */}
      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 py-6 flex flex-col lg:flex-row gap-6">
        <aside className={`shrink-0 transition-all duration-200 ${railCollapsed ? "lg:w-20" : "lg:w-72"}`}>
          <div className="lg:sticky lg:top-20 rounded-xl surface-card p-2.5">
            <div className="flex items-center justify-between px-2 py-1.5 mb-1">
              {!railCollapsed && (
                <span className="text-[11px] font-mono uppercase tracking-wider text-[var(--text-muted)]">
                  Telemetry Modules
                </span>
              )}
              <button
                type="button"
                onClick={() => setRailCollapsed(!railCollapsed)}
                className="hidden lg:inline-flex p-1 rounded hover:bg-white/5 text-[var(--text-muted)]"
                title={railCollapsed ? "Expand rail" : "Collapse rail"}
              >
                {railCollapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
              </button>
            </div>

            <nav className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-1 gap-1.5">
              {TABS.map((tab) => {
                const Icon = tab.icon;
                const active = activeTab === tab.id;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`relative w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all ${
                      active
                        ? "bg-emerald-500/15 text-emerald-400 border border-emerald-500/40"
                        : "text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-white/5 border border-transparent"
                    }`}
                  >
                    <Icon className="w-4 h-4 shrink-0" />
                    {!railCollapsed && (
                      <div className="min-w-0 flex-1">
                        <div className="text-sm font-semibold truncate">{tab.label}</div>
                        <div className="text-[11px] opacity-75 truncate">{tab.desc}</div>
                      </div>
                    )}
                    {active && (
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 shrink-0" />
                    )}
                  </button>
                );
              })}
            </nav>
          </div>
        </aside>

        <main className="flex-1 min-w-0">
          {error && (
            <div className="mb-4 p-4 rounded-xl bg-rose-950/60 border border-rose-800 text-rose-200 text-sm">
              {error}
            </div>
          )}

          {!metadata && !error && (
            <div className="p-12 text-center text-[var(--text-muted)] text-sm rounded-xl surface-card">
              Loading local IPL 2027 dataset...
            </div>
          )}

          {metadata && (
            <section key={activeTab} className="animate-stage-enter rounded-xl surface-card p-5 sm:p-6">
              <div className="mb-5 pb-4 border-b border-[var(--border-hairline)] flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="font-display text-lg sm:text-xl font-bold">{currentTab.label}</h2>
                  <p className="text-xs text-[var(--text-muted)]">{currentTab.desc}</p>
                </div>
                <span className="font-mono text-[11px] px-2.5 py-1 rounded-md surface-elevated text-[var(--text-muted)]">
                  /api/v1/features/{activeTab}
                </span>
              </div>

              {activeTab === 1 && <Feature1Estimator metadata={metadata} />}
              {activeTab === 2 && <Feature2SquadAuditor metadata={metadata} />}
              {activeTab === 3 && <Feature3FragilityTester metadata={metadata} />}
              {activeTab === 4 && <Feature4MomentumRegime metadata={metadata} />}
              {activeTab === 5 && <Feature5DeathEconomy metadata={metadata} />}
              {activeTab === 6 && <Feature6ParityChecker metadata={metadata} />}
            </section>
          )}
        </main>
      </div>

      {/* Quick-Jump Modal (⌘K) */}
      {cmdOpen && (
        <div
          className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-start justify-center pt-24 px-4"
          onClick={() => setCmdOpen(false)}
        >
          <div
            className="w-full max-w-md rounded-xl surface-card p-3 shadow-2xl space-y-1"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="px-3 py-1.5 text-xs font-mono uppercase text-[var(--text-muted)]">
              Jump to Module
            </div>
            {TABS.map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.id}
                  onClick={() => {
                    setActiveTab(t.id);
                    setCmdOpen(false);
                  }}
                  className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left hover:bg-emerald-500/15 transition"
                >
                  <Icon className="w-4 h-4 text-emerald-400" />
                  <div>
                    <div className="text-sm font-semibold">{t.label}</div>
                    <div className="text-xs text-[var(--text-muted)]">{t.desc}</div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
