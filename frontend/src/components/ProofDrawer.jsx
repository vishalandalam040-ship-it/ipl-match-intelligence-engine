import React, { useState } from "react";
import { ChevronDown, ChevronUp, Sigma, Copy, Check } from "lucide-react";

export default function ProofDrawer({ title = "Evaluator / Math Proof Drawer", proof }) {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  if (!proof) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(JSON.stringify(proof, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="mt-6 rounded-xl surface-elevated overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-3 text-left text-sm font-medium text-emerald-400 hover:bg-white/5 transition"
      >
        <span className="flex items-center gap-2">
          <Sigma className="w-4 h-4" />
          <span>{title}</span>
          <span className="text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/25 text-emerald-400">
            Linear Algebra Proof
          </span>
        </span>
        {open ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
      </button>

      {open && (
        <div className="border-t border-[var(--border-hairline)] p-4 text-xs font-mono space-y-4 overflow-x-auto">
          <div className="flex items-center justify-between">
            <span className="text-[11px] text-[var(--text-muted)]">
              Deterministic NumPy / Python Verification Payload
            </span>
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-sans font-medium surface-card hover:opacity-80 transition"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              {copied ? "Copied" : "Copy JSON"}
            </button>
          </div>

          {proof.solvers && Array.isArray(proof.solvers) && (
            <div>
              <div className="text-[var(--text-muted)] mb-1.5 font-sans font-semibold">
                Solver Comparison (Ax = b)
              </div>
              <table className="w-full text-left border-collapse tabular-nums">
                <thead>
                  <tr className="border-b border-[var(--border-hairline)] text-[var(--text-muted)]">
                    <th className="py-1.5 pr-3">Method</th>
                    <th className="py-1.5 pr-3">Type</th>
                    <th className="py-1.5 pr-3">Iters</th>
                    <th className="py-1.5 pr-3">Converged</th>
                    <th className="py-1.5 pr-3">||Ax - b||</th>
                    <th className="py-1.5">x</th>
                  </tr>
                </thead>
                <tbody>
                  {proof.solvers.map((s) => (
                    <tr key={s.method} className="border-b border-[var(--border-hairline)]">
                      <td className="py-1.5 pr-3 font-medium">{s.method}</td>
                      <td className="py-1.5 pr-3">{s.type}</td>
                      <td className="py-1.5 pr-3">{s.iterations}</td>
                      <td className="py-1.5 pr-3">{s.converged ? "Yes" : "No"}</td>
                      <td className="py-1.5 pr-3 text-emerald-400">
                        {Number(s.residual_norm).toExponential(2)}
                      </td>
                      <td className="py-1.5">[{s.x.join(", ")}]</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <pre className="whitespace-pre-wrap break-words opacity-90">
            {JSON.stringify(proof, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
