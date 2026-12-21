import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature5DeathEconomy({ metadata }) {
  const bowlers = metadata?.bowlers || [];
  const stadiums = metadata?.venues || [];
  const conditions = metadata?.pitch_conditions || ["Dew", "Dry", "Green", "Neutral"];

  const [bowlerName, setBowlerName] = useState(bowlers[0] || "Jasprit Bumrah");
  const [stadiumName, setStadiumName] = useState(stadiums[0] || "MA Chidambaram Stadium, Chennai");
  const [pitchCondition, setPitchCondition] = useState("Neutral");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await runFeature(5, {
        bowler_name: bowlerName,
        stadium_name: stadiumName,
        pitch_condition: pitchCondition,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800 items-end">
        <div>
          <label className="block text-xs text-slate-400 mb-1">Bowler</label>
          <select value={bowlerName} onChange={(e) => setBowlerName(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {bowlers.map((b) => <option key={b} value={b}>{b}</option>)}
          </select>
        </div>
        <div className="sm:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Stadium</label>
          <select value={stadiumName} onChange={(e) => setStadiumName(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {stadiums.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Pitch Condition</label>
          <select value={pitchCondition} onChange={(e) => setPitchCondition(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {conditions.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div className="sm:col-span-2 lg:col-span-4 flex justify-end">
          <button type="submit" className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
            Predict Death Economy
          </button>
        </div>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Predicted Death Economy (16–20)</div>
              <div className="text-3xl font-bold tabular-nums text-emerald-400 mt-1">
                {result.summary.predicted_death_economy} RPO
              </div>
              <div className="mt-2 h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                <div
                  className={`h-full transition-all duration-500 ${
                    result.summary.risk_badge === "Tight" ? "bg-emerald-400" :
                    result.summary.risk_badge === "Manageable" ? "bg-amber-400" : "bg-rose-400"
                  }`}
                  style={{ width: `${Math.min(100, Math.max(10, (result.summary.predicted_death_economy / 14) * 100))}%` }}
                />
              </div>
              <div className="text-xs text-slate-400 mt-1.5 tabular-nums">
                4-Over Spell: {result.summary.four_over_spell_range}
              </div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Risk Rating</div>
              <div className={`text-2xl font-bold mt-1 ${
                result.summary.risk_badge === "Tight" ? "text-emerald-400" :
                result.summary.risk_badge === "Manageable" ? "text-amber-400" : "text-rose-400"
              }`}>
                {result.summary.risk_badge}
              </div>
              <div className="text-xs text-slate-400 mt-1">Main Driver: {result.summary.main_driver}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Breakdown</div>
              <div className="text-sm text-slate-200 mt-2">{result.summary.explanation}</div>
            </div>
          </div>
          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
