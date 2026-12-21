import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature1Estimator({ metadata }) {
  const [teamA, setTeamA] = useState(metadata.teams[0] || "CSK");
  const [teamB, setTeamB] = useState(metadata.teams[1] || "MI");
  const [venue, setVenue] = useState(metadata.venues[0] || "");
  const [mode, setMode] = useState("bat_first");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await runFeature(1, {
        team_a: teamA,
        team_b: teamB,
        venue,
        innings_mode: mode,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-4 gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Batting / Home Team</label>
          <select value={teamA} onChange={(e) => setTeamA(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {metadata.teams.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Bowling / Away Team</label>
          <select value={teamB} onChange={(e) => setTeamB(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {metadata.teams.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Venue</label>
          <select value={venue} onChange={(e) => setVenue(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {metadata.venues.map((v) => <option key={v} value={v}>{v}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Innings Mode</label>
          <div className="flex gap-2">
            <select value={mode} onChange={(e) => setMode(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
              <option value="bat_first">Bat First</option>
              <option value="chase">Chase</option>
            </select>
            <button type="submit" disabled={loading} className="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm whitespace-nowrap transition">
              {loading ? "..." : "Predict"}
            </button>
          </div>
        </div>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Projected Score Range</div>
              <div className="text-3xl font-bold text-emerald-400 mt-1">{result.summary.score_range}</div>
              <div className="text-xs text-slate-400 mt-1">Point estimate: {result.summary.projected_score} runs</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Conditions Verdict</div>
              <div className="text-xl font-semibold text-slate-100 mt-2">{result.summary.difficulty_label}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400 mb-2">Phase Breakdown</div>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between"><span className="text-slate-400">Powerplay (1-6)</span><span>{result.summary.phase_breakdown.powerplay}</span></div>
                <div className="flex justify-between"><span className="text-slate-400">Middle (7-15)</span><span>{result.summary.phase_breakdown.middle}</span></div>
                <div className="flex justify-between"><span className="text-slate-400">Death (16-20)</span><span>{result.summary.phase_breakdown.death}</span></div>
              </div>
            </div>
          </div>
          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
