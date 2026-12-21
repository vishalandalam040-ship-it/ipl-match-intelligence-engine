import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature4MomentumRegime({ metadata }) {
  const [teamName, setTeamName] = useState(metadata?.teams?.[0] || "CSK");
  const [stadiumName, setStadiumName] = useState(
    metadata?.venues?.[0] || "MA Chidambaram Stadium, Chennai"
  );
  const [over, setOver] = useState(15);
  const [runsNeeded, setRunsNeeded] = useState(54);
  const [wicketsLeft, setWicketsLeft] = useState(6);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await runFeature(4, {
        team_name: teamName,
        stadium_name: stadiumName,
        over: Number(over),
        runs_needed: Number(runsNeeded),
        wickets_left: Number(wicketsLeft),
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800 items-end">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Team</label>
          <select value={teamName} onChange={(e) => setTeamName(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {(metadata?.teams || []).map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div className="sm:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Stadium</label>
          <select value={stadiumName} onChange={(e) => setStadiumName(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {(metadata?.venues || []).map((v) => <option key={v} value={v}>{v}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Over (1–20)</label>
          <input type="number" min={1} max={20} value={over} onChange={(e) => setOver(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Runs Needed</label>
          <input type="number" min={0} max={350} value={runsNeeded} onChange={(e) => setRunsNeeded(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Wickets Left (1–10)</label>
          <input type="number" min={1} max={10} value={wicketsLeft} onChange={(e) => setWicketsLeft(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div className="sm:col-span-2 lg:col-span-6 flex justify-end">
          <button type="submit" className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
            Predict Win Probability
          </button>
        </div>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">{result.summary.team_name} Win Verdict</div>
              <div className={`text-2xl font-bold tabular-nums mt-1 ${result.summary.can_win ? "text-emerald-400" : "text-rose-400"}`}>
                {result.summary.win_verdict} ({result.summary.win_probability_pct}%)
              </div>
              <div className="mt-2 h-2 w-full rounded-full bg-rose-500/30 overflow-hidden">
                <div
                  className="h-full bg-emerald-400 transition-all duration-500"
                  style={{ width: `${Math.min(100, Math.max(0, result.summary.win_probability_pct))}%` }}
                />
              </div>
              <div className="text-xs text-slate-400 mt-1.5 tabular-nums">
                Req RR: {result.summary.required_run_rate} • Venue Adj: {result.summary.team_venue_adjustment}
              </div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Dominant Regime</div>
              <div className="text-xl font-semibold text-slate-100 mt-2">{result.summary.dominant_regime}</div>
              <div className="text-xs text-slate-400 mt-1">Steady Tempo: {result.summary.steady_state_tempo} RPO</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400 mb-2">Steady-State Split</div>
              <div className="space-y-1 text-sm">
                {Object.entries(result.summary.state_distribution_pct).map(([k, v]) => (
                  <div key={k} className="flex justify-between">
                    <span className="text-slate-400">{k}</span>
                    <span>{v}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
