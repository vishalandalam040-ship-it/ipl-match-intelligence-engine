import React, { useMemo, useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

const SCENARIOS = [
  { id: "bowler_out", label: "Bowler Out" },
  { id: "batter_out", label: "Batter Out" },
  { id: "all_rounder_out", label: "All-Rounder Out" },
  { id: "pitch_shift", label: "Pitch Shift" },
];

const ROLES = ["All", "Bowler", "Batter", "All-Rounder", "Wicket-Keeper"];

export default function Feature3FragilityTester({ metadata }) {
  const squads = metadata.ipl_2027_squads || {};
  const [teamName, setTeamName] = useState(metadata.teams[0] || "CSK");
  const [scenario, setScenario] = useState("bowler_out");
  const [roleFilter, setRoleFilter] = useState("All");

  const filteredPlayers = useMemo(() => {
    const teamList = squads[teamName] || [];
    if (roleFilter === "All") return teamList;
    return teamList.filter((p) => p.role === roleFilter);
  }, [squads, teamName, roleFilter]);

  const [playerOut, setPlayerOut] = useState(filteredPlayers[0]?.name || "");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleTeamChange = (newTeam) => {
    setTeamName(newTeam);
    const list = squads[newTeam] || [];
    const nextList = roleFilter === "All" ? list : list.filter((p) => p.role === roleFilter);
    setPlayerOut(nextList[0]?.name || list[0]?.name || "");
  };

  const handleRoleChange = (newRole) => {
    setRoleFilter(newRole);
    const list = squads[teamName] || [];
    const nextList = newRole === "All" ? list : list.filter((p) => p.role === newRole);
    setPlayerOut(nextList[0]?.name || "");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await runFeature(3, {
        team_name: teamName,
        scenario,
        role_filter: roleFilter,
        player_out: playerOut,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-5 gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800 items-end">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Team</label>
          <select value={teamName} onChange={(e) => handleTeamChange(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {metadata.teams.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Scenario</label>
          <select value={scenario} onChange={(e) => setScenario(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {SCENARIOS.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Role Filter</label>
          <select value={roleFilter} onChange={(e) => handleRoleChange(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Player Out (IPL 2027)</label>
          <select value={playerOut} onChange={(e) => setPlayerOut(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {filteredPlayers.map((p) => (
              <option key={p.name} value={p.name}>{p.name} ({p.role})</option>
            ))}
          </select>
        </div>
        <button type="submit" disabled={!playerOut} className="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-slate-950 font-semibold rounded-lg text-sm transition">
          Test Fragility
        </button>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Fragility Verdict</div>
              <div className={`text-3xl font-bold mt-1 ${
                result.summary.fragility_verdict === "Resilient" ? "text-emerald-400" :
                result.summary.fragility_verdict === "Tight" ? "text-amber-400" : "text-rose-400"
              }`}>
                {result.summary.fragility_verdict}
              </div>
              <div className="mt-2 h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-amber-400 transition-all duration-500"
                  style={{ width: `${Math.min(100, Math.max(5, result.summary.stability_drop_pct))}%` }}
                />
              </div>
              <div className="text-xs text-slate-400 mt-1.5 tabular-nums">Stability Drop: {result.summary.stability_drop_pct}%</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Primary Vulnerable Phase</div>
              <div className="text-lg font-semibold text-slate-100 mt-2">{result.summary.primary_vulnerable_phase}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Expected Delta Impact</div>
              <div className="text-lg font-semibold text-amber-300 mt-2">{result.summary.economy_or_run_rate_delta}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Backup Coverage</div>
              <div className="text-sm text-slate-200 mt-2">{result.summary.backup_coverage_note}</div>
            </div>
          </div>
          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
