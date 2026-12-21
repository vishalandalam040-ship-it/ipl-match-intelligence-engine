import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature2SquadAuditor({ metadata }) {
  const [presetTeam, setPresetTeam] = useState("CSK");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const squadTeams = Array.from(new Set(metadata.players.map((p) => p.team)));

  const handleAudit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await runFeature(2, { preset_team: presetTeam });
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
      <form onSubmit={handleAudit} className="flex flex-wrap items-end gap-4 bg-slate-900/60 p-5 rounded-xl border border-slate-800">
        <div className="min-w-[220px]">
          <label className="block text-xs text-slate-400 mb-1">Select Squad Preset</label>
          <select value={presetTeam} onChange={(e) => setPresetTeam(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {squadTeams.map((t) => <option key={t} value={t}>{t} Core Squad</option>)}
          </select>
        </div>
        <button type="submit" disabled={loading} className="px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
          {loading ? "..." : "Audit Squad Balance"}
        </button>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Squad Verdict</div>
              <div className={`text-2xl font-bold mt-1 ${result.summary.verdict === "Balanced XI" ? "text-emerald-400" : "text-amber-400"}`}>
                {result.summary.verdict}
              </div>
              <div className="text-xs text-slate-400 mt-1">
                {result.summary.unique_role_dimensions} unique skill dimensions across {result.summary.squad_size} players
              </div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Core Basis Players</div>
              <div className="text-sm text-slate-200 mt-2">{result.summary.basis_players.join(", ")}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Overlapping / Redundant Slots ({result.summary.redundant_slots})</div>
              <div className="text-sm text-amber-300 mt-2">
                {result.summary.redundant_players.length > 0 ? result.summary.redundant_players.join(", ") : "None"}
              </div>
            </div>
          </div>

          {result.summary.scholar_writer && (
            <div className="mt-6 p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                <h3 className="text-sm font-semibold text-emerald-400">
                  Scholar Writer — IPL 2027 Squad Synthesis
                </h3>
                <span className="text-[11px] text-slate-400">
                  {result.summary.scholar_writer.disclaimer}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">1. Overall Squad Balance</div>
                  <p className="text-slate-200">{result.summary.scholar_writer.overall_squad_balance}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">2. What the Team Is Lacking</div>
                  <p className="text-slate-200">{result.summary.scholar_writer.what_team_is_lacking}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">3. What It Can Improve</div>
                  <p className="text-slate-200">{result.summary.scholar_writer.what_it_can_improve}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">4. Tactical Execution Levers</div>
                  <p className="text-slate-200">{result.summary.scholar_writer.in_what_kinds_of_things_it_can_improve}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">5. Pitches It Can Win Easily</div>
                  <p className="text-emerald-300">{result.summary.scholar_writer.pitches_can_win_easily}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80">
                  <div className="text-xs font-semibold text-slate-400 mb-1">6. Pitches It Can Lose</div>
                  <p className="text-rose-300">{result.summary.scholar_writer.pitches_can_lose}</p>
                </div>
                <div className="p-3.5 rounded-lg bg-slate-950/70 border border-slate-800/80 md:col-span-2">
                  <div className="text-xs font-semibold text-slate-400 mb-1">7. Situational Win/Loss Scenarios</div>
                  <p className="text-slate-200">{result.summary.scholar_writer.situational_win_loss_scenarios}</p>
                </div>
              </div>
            </div>
          )}

          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
