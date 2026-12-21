import React, { useState } from "react";
import { runFeature } from "../api/client";
import ProofDrawer from "./ProofDrawer";

export default function Feature5CurveFitter({ metadata }) {
  const groups = metadata.tier_groups || [];
  const [groupId, setGroupId] = useState(groups[0]?.group_id || "death_bowlers_econ");
  const [a1, setA1] = useState(groups[0]?.anchors[0] ?? 7.5);
  const [a2, setA2] = useState(groups[0]?.anchors[1] ?? 9.0);
  const [a3, setA3] = useState(groups[0]?.anchors[2] ?? 10.5);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleGroupChange = (id) => {
    setGroupId(id);
    const found = groups.find((g) => g.group_id === id);
    if (found) {
      setA1(found.anchors[0]);
      setA2(found.anchors[1]);
      setA3(found.anchors[2]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await runFeature(5, {
        group_id: groupId,
        anchors: [Number(a1), Number(a2), Number(a3)],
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
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-400 mb-1">Player / Tier Group</label>
          <select value={groupId} onChange={(e) => handleGroupChange(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm">
            {groups.map((g) => <option key={g.group_id} value={g.group_id}>{g.label}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Anchor 1</label>
          <input type="number" step="0.1" value={a1} onChange={(e) => setA1(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1">Anchor 2</label>
          <input type="number" step="0.1" value={a2} onChange={(e) => setA2(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div className="flex gap-2">
          <div className="flex-1">
            <label className="block text-xs text-slate-400 mb-1">Anchor 3</label>
            <input type="number" step="0.1" value={a3} onChange={(e) => setA3(e.target.value)} className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm" />
          </div>
          <button type="submit" className="self-end px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
            Fit
          </button>
        </div>
      </form>

      {error && <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-sm">{error}</div>}

      {result && (
        <div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Detected Progression</div>
              <div className="text-xl font-bold text-emerald-400 mt-1">{result.summary.detected_pattern}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Estimated Next Tier ({result.summary.metric})</div>
              <div className="text-3xl font-bold text-slate-100 mt-1">{result.summary.estimated_next_tier}</div>
            </div>
            <div className="p-5 rounded-xl bg-slate-900 border border-slate-800">
              <div className="text-xs text-slate-400">Anomaly Check</div>
              <div className="text-lg font-semibold text-slate-200 mt-2">{result.summary.anomaly_flag}</div>
            </div>
          </div>
          <ProofDrawer proof={result.proof} />
        </div>
      )}
    </div>
  );
}
