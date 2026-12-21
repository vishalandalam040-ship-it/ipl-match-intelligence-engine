"""
Feature 4: Match-Momentum & Win-Probability Regime Finder
Computes eigenvalues, eigenvectors, eigenspaces, and diagonalization
A = P D P^-1 with Frobenius residual ||A - P D P^-1||_F.
"""

from typing import Any, Dict, List
import numpy as np


def analyze_momentum_regime(
    base_matrix: List[List[float]],
    state_run_rates: List[float],
    over: int,
    runs_needed: int,
    wickets_left: int,
    team_name: str = "CSK",
    stadium_name: str = "MA Chidambaram Stadium, Chennai",
    home_chase_rate: float = 0.60,
    chase_factor: float = 1.00,
) -> Dict[str, Any]:
    A = np.array(base_matrix, dtype=float)

    # Adjust transition matrix slightly based on match pressure (deterministic)
    overs_left = max(1, 21 - over)
    req_rr = runs_needed / overs_left
    pressure = min(1.0, max(0.0, (req_rr - 7.5) / 8.0 + (10 - wickets_left) * 0.04))

    # Deterministic team + stadium venue-bias adjustment
    team_venue_adjustment = round((home_chase_rate - 0.55) * 1.8 + (chase_factor - 1.0) * 12.0, 4)

    # Shift probability mass toward Attacking/Defensive depending on pressure
    T = A.copy()
    T[2, 1] = min(0.45, T[2, 1] + 0.08 * pressure)
    T[1, 1] = max(0.25, T[1, 1] - 0.08 * pressure)
    # Re-normalize columns to keep stochasticity
    T = T / np.sum(T, axis=0, keepdims=True)

    eigvals, eigvecs = np.linalg.eig(T)
    # Sort by descending magnitude
    order = np.argsort(-np.abs(eigvals))
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]

    # Diagonalization check: T = P D P^-1
    P = eigvecs
    D = np.diag(eigvals)
    P_inv = np.linalg.inv(P)
    diag_error = float(np.linalg.norm(T - P @ D @ P_inv, ord="fro"))

    # Dominant eigenvector (steady-state distribution)
    steady = np.real(eigvecs[:, 0])
    steady = np.abs(steady) / np.sum(np.abs(steady))

    steady_tempo = float(np.dot(steady, np.array(state_run_rates, dtype=float)))
    # Win-probability shift estimate with deterministic team+stadium adjustment and strong wicket-scarcity penalty
    wicket_penalty = (5 - wickets_left) * 0.45 if wickets_left < 5 else (5 - wickets_left) * 0.18
    runs_per_wicket_pressure = max(0.0, (runs_needed / max(1, wickets_left)) - 18.0) * 0.08
    win_prob = 1.0 / (
        1.0 + np.exp(0.42 * (req_rr - (steady_tempo + team_venue_adjustment)) + wicket_penalty + runs_per_wicket_pressure)
    )
    win_prob_pct = round(float(win_prob * 100.0), 1)
    can_win = win_prob_pct >= 50.0
    if win_prob_pct >= 60.0:
        win_verdict = "Likely to Win"
    elif win_prob_pct >= 42.0:
        win_verdict = "Even Contest"
    else:
        win_verdict = "Uphill Climb"

    regime = "Attacking Surge" if steady[0] >= 0.42 else ("Balanced Control" if steady[1] >= 0.36 else "Collapse Risk")

    return {
        "summary": {
            "team_name": team_name,
            "stadium_name": stadium_name,
            "can_win": can_win,
            "win_verdict": win_verdict,
            "win_probability_pct": win_prob_pct,
            "team_venue_adjustment": team_venue_adjustment,
            "required_run_rate": round(req_rr, 2),
            "steady_state_tempo": round(steady_tempo, 2),
            "dominant_regime": regime,
            "state_distribution_pct": {
                "Attacking": round(float(steady[0] * 100), 1),
                "Balanced": round(float(steady[1] * 100), 1),
                "Defensive": round(float(steady[2] * 100), 1),
            },
        },
        "proof": {
            "team_venue_adjustment": team_venue_adjustment,
            "home_chase_rate": home_chase_rate,
            "venue_chase_factor": chase_factor,
            "transition_matrix": np.round(T, 4).tolist(),
            "eigenvalues": [round(float(np.real(v)), 5) for v in eigvals],
            "eigenvectors": np.round(np.real(eigvecs), 4).tolist(),
            "diagonalization_error_fro": diag_error,
            "is_diagonalizable": diag_error < 1e-8,
        },
    }
