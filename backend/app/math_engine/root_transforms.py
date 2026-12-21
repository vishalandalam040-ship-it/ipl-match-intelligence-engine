"""
Feature 6: Home-Away & Chase-Parity Checker
Computes detailed Home/Away Chase & Defend splits from local data,
plus root transformations (shifting, scaling, negation) and reciprocal-equation checks.
"""

from typing import Any, Dict, Optional


def _pct(wins: int, total: int) -> float:
    return round((wins / total) * 100.0, 1) if total > 0 else 0.0


def check_chase_parity(
    home_chase: float,
    away_defend: float,
    par_target: float = 180.0,
    team_record: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not (0.0 < home_chase < 1.0 and 0.0 < away_defend < 1.0):
        raise ValueError("Win rates must be strictly between 0 and 1.")

    if team_record:
        hc_w, hc_t = int(team_record["home_chase_wins"]), int(team_record["home_chase_total"])
        ac_w, ac_t = int(team_record["away_chase_wins"]), int(team_record["away_chase_total"])
        hd_w, hd_t = int(team_record["home_defend_wins"]), int(team_record["home_defend_total"])
        ad_w, ad_t = int(team_record["away_defend_wins"]), int(team_record["away_defend_total"])
    else:
        hc_w, hc_t = round(home_chase * 20), 20
        ac_w, ac_t = round(home_chase * 18), 20
        hd_w, hd_t = round(away_defend * 20), 20
        ad_w, ad_t = round(away_defend * 20), 20

    # Convert win rates to odds-ratio roots: r1 = home_chase / (1 - home_chase), r2 = away_defend / (1 - away_defend)
    r1 = home_chase / (1.0 - home_chase)
    r2 = away_defend / (1.0 - away_defend)

    # Original quadratic: x^2 - (r1 + r2)x + r1*r2 = 0
    a, b, c = 1.0, -(r1 + r2), r1 * r2
    reciprocal_gap = abs(a - c)
    is_reciprocal = reciprocal_gap < 0.15

    negated_coeffs = [a, -b, c]
    shifted_coeffs = [a, b - 1.0, 0.25 - 0.5 * b + c]
    scaled_coeffs = [4.0 * a, 2.0 * b, c]

    diff = home_chase - away_defend
    if abs(diff) <= 0.08 and is_reciprocal:
        verdict = "Balanced"
        summary_text = "Team performs consistently across home chases and away defenses."
    elif diff > 0.10:
        verdict = "Chase-Skewed"
        summary_text = "Stronger chasing at home than defending away; target is adjusted upward."
    elif diff < -0.10:
        verdict = "Defend-Skewed"
        summary_text = "Stronger defending totals away than chasing at home."
    else:
        verdict = "Venue-Dependent"
        summary_text = "Moderate home-away split; venue conditions drive parity."

    parity_adjusted_target = round(par_target * (1.0 + 0.15 * diff), 1)
    shift_runs = round(parity_adjusted_target - par_target, 1)
    target_explanation = (
        f"Base par {par_target} shifted by {shift_runs:+.1f} runs due to "
        f"{round(diff * 100, 1):+.1f}% home-chase vs. away-defend skew."
    )

    return {
        "summary": {
            "verdict": verdict,
            "summary_text": summary_text,
            "home_chase": {"wins": hc_w, "total": hc_t, "pct": _pct(hc_w, hc_t)},
            "away_chase": {"wins": ac_w, "total": ac_t, "pct": _pct(ac_w, ac_t)},
            "home_defend": {"wins": hd_w, "total": hd_t, "pct": _pct(hd_w, hd_t)},
            "away_defend": {"wins": ad_w, "total": ad_t, "pct": _pct(ad_w, ad_t)},
            "home_chase_pct": round(home_chase * 100, 1),
            "away_defend_pct": round(away_defend * 100, 1),
            "parity_adjusted_target": parity_adjusted_target,
            "target_explanation": target_explanation,
        },
        "proof": {
            "odds_roots": [round(r1, 4), round(r2, 4)],
            "base_polynomial": [round(a, 4), round(b, 4), round(c, 4)],
            "reciprocal_gap": round(reciprocal_gap, 4),
            "is_reciprocal_symmetric": is_reciprocal,
            "transformed_polynomials": {
                "negated_x_to_minus_x": [round(v, 4) for v in negated_coeffs],
                "shifted_x_minus_0_5": [round(v, 4) for v in shifted_coeffs],
                "scaled_2x": [round(v, 4) for v in scaled_coeffs],
            },
        },
    }
