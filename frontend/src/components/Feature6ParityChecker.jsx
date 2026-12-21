import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature6ParityChecker({ metadata }) {
  const [team, setTeam] = useState(metadata.teams[0] || "CSK");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await runFeature(6, { team });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="flex flex-wrap items-end gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800">
        <div className="min-w-[200px]">
          <label className="block text-xs text-slate-400 mb-1">Select Team</label>
          <select value={team} onChange={(e) => setTeam(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {metadata.teams.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <button type="submit" className="px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
          Check Home/Away Parity
        </button>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div className="space-y-4">
          <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs text-slate-400">Parity Verdict</div>
              <div className="text-2xl font-bold text-emerald-400">{result.summary.verdict}</div>
            </div>
            <div className="text-sm text-slate-300 max-w-xl">{result.summary.summary_text}</div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Total Home Chase</div>
              <div className="text-2xl font-bold text-slate-100 mt-1">{result.summary.home_chase.pct}%</div>
              <div className="text-xs text-slate-400 mt-1">
                {result.summary.home_chase.wins} / {result.summary.home_chase.total} wins
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Away Chase</div>
              <div className="text-2xl font-bold text-slate-100 mt-1">{result.summary.away_chase.pct}%</div>
              <div className="text-xs text-slate-400 mt-1">
                {result.summary.away_chase.wins} / {result.summary.away_chase.total} wins
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Home Defend</div>
              <div className="text-2xl font-bold text-slate-100 mt-1">{result.summary.home_defend.pct}%</div>
              <div className="text-xs text-slate-400 mt-1">
                {result.summary.home_defend.wins} / {result.summary.home_defend.total} wins
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Away Defend</div>
              <div className="text-2xl font-bold text-slate-100 mt-1">{result.summary.away_defend.pct}%</div>
              <div className="text-xs text-slate-400 mt-1">
                {result.summary.away_defend.wins} / {result.summary.away_defend.total} wins
              </div>
            </div>
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 col-span-2 md:col-span-1">
              <div className="text-xs text-slate-400">Parity-Adjusted Target</div>
              <div className="text-2xl font-bold text-emerald-400 mt-1">{result.summary.parity_adjusted_target}</div>
              <div className="text-xs text-slate-400 mt-1">{result.summary.target_explanation}</div>
            </div>
          </div>

          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
