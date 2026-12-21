"""
Feature 3: Injury & Spell-Shock Fragility Tester (IPL 2027 Per-Player Perturbation)
Perturbs a 3x3 phase-interaction matrix (Powerplay, Middle, Death) based on
player_out's role, phase_tag, impact_weight, and scenario; computes determinant,
inverse via Gauss-Jordan row-reduction, ||A * A^-1 - I||_F, and condition number.
"""

from typing import Any, Dict, List
import numpy as np

PHASES = ["Powerplay (1-6)", "Middle Overs (7-15)", "Death Overs (16-20)"]

PHASE_INDEX = {
    "powerplay": 0,
    "top_order": 0,
    "middle": 1,
    "death": 2,
    "finisher": 2,
}


def _invert_row_reduction(A: np.ndarray) -> np.ndarray:
    n = A.shape[0]
    aug = np.hstack([A.astype(float), np.eye(n, dtype=float)])
    for i in range(n):
        pivot = int(np.argmax(np.abs(aug[i:, i])) + i)
        if abs(aug[pivot, i]) < 1e-10:
            raise ValueError("Perturbed interaction matrix is singular (non-invertible).")
        if pivot != i:
            aug[[i, pivot]] = aug[[pivot, i]]
        aug[i] = aug[i] / aug[i, i]
        for j in range(n):
            if j != i:
                aug[j] -= aug[j, i] * aug[i]
    return aug[:, n:]


def test_squad_fragility(
    base_matrix: List[List[float]],
    scenario: str,
    player_info: Dict[str, Any],
    remaining_squad: List[Dict[str, Any]],
) -> Dict[str, Any]:
    A = np.array(base_matrix, dtype=float)
    P = A.copy()

    impact = float(player_info["impact_weight"])
    phase_idx = PHASE_INDEX.get(player_info["phase_tag"], 1)
    scenario_mult = {
        "bowler_out": 1.15,
        "batter_out": 1.05,
        "pitch_shift": 0.90,
        "all_rounder_out": 1.20,
    }.get(scenario, 1.0)

    drop = min(0.65, impact * scenario_mult)
    P[phase_idx, phase_idx] *= (1.0 - drop)
    # Cross-phase spill-over stress
    for j in range(3):
        if j != phase_idx:
            P[phase_idx, j] *= (1.0 + 0.55 * drop)
            P[j, phase_idx] *= (1.0 + 0.45 * drop)

    det_base = float(np.linalg.det(A))
    det_pert = float(np.linalg.det(P))
    cond_pert = float(np.linalg.cond(P))

    if abs(det_pert) < 1e-8:
        raise ValueError(f"Shock '{scenario}' on {player_info['name']} makes the phase matrix singular (det = {det_pert:.3e}).")

    P_inv = _invert_row_reduction(P)
    inv_error = float(np.linalg.norm(P @ P_inv - np.eye(3), ord="fro"))

    diag_ratios = [P[i, i] / A[i, i] for i in range(3)]
    weakest_idx = int(np.argmin(diag_ratios))
    primary_vulnerable_phase = PHASES[weakest_idx]

    if cond_pert < 3.5 and det_pert > 15.0:
        fragility_verdict = "Resilient"
    elif cond_pert < 7.0 and det_pert > 6.0:
        fragility_verdict = "Tight"
    else:
        fragility_verdict = "Brittle"

    # Economy / run-rate delta estimate
    econ_or_rr_delta = round(impact * scenario_mult * 2.4, 2)
    delta_label = (
        f"+{econ_or_rr_delta} RPO conceded"
        if player_info["role"] == "Bowler"
        else f"-{econ_or_rr_delta} RPO scoring"
    )

    # Closest remaining IPL 2027 squad alternatives
    same_role = [
        p["name"] for p in remaining_squad
        if p["role"] == player_info["role"] or p["phase_tag"] == player_info["phase_tag"]
    ]
    backup_note = (
        f"Closest IPL 2027 cover: {', '.join(same_role[:3])}"
        if same_role
        else "No direct like-for-like cover in active core; requires Impact Player tactical shift."
    )

    return {
        "summary": {
            "fragility_verdict": fragility_verdict,
            "rating": fragility_verdict,
            "primary_vulnerable_phase": primary_vulnerable_phase,
            "economy_or_run_rate_delta": delta_label,
            "backup_coverage_note": backup_note,
            "player_out": player_info["name"],
            "player_role": player_info["role"],
            "scenario_applied": scenario.replace("_", " ").title(),
            "stability_drop_pct": round((1.0 - det_pert / det_base) * 100.0, 1),
        },
        "proof": {
            "perturbed_matrix": np.round(P, 4).tolist(),
            "inverse_matrix": np.round(P_inv, 4).tolist(),
            "det_base": round(det_base, 4),
            "det_perturbed": round(det_pert, 4),
            "condition_number": round(cond_pert, 4),
            "inverse_verification_error": inv_error,
        },
    }
