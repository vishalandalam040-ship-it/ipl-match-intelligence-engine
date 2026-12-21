"""
Feature 5: Bowler Death Economy Predictor
Solves a deterministic 3x3 coupled linear system Ax = b for:
  x = [bowler_component, venue_component, pitch_component]
and computes predicted death-over (16-20) economy, 4-over spell range,
risk badge, and main driver explanation.
"""

from typing import Any, Dict
import numpy as np


def predict_death_economy(
    bowler_name: str,
    bowler_info: Dict[str, Any],
    stadium_name: str,
    venue_data: Dict[str, float],
    pitch_condition: str,
    pitch_info: Dict[str, Any],
) -> Dict[str, Any]:
    base_econ = float(bowler_info["base_death_econ"])
    # Stadium death par is around 56; normalize to an economy delta
    venue_delta = (float(venue_data["par_death"]) - 56.0) * 0.14
    pitch_delta = float(pitch_info["econ_delta"])

    # Coupled 3x3 diagonally dominant system Ax = b
    A = np.array([
        [1.00, 0.10, 0.05],
        [0.08, 1.00, 0.12],
        [0.04, 0.10, 1.00],
    ], dtype=float)
    b = np.array([base_econ, venue_delta, pitch_delta], dtype=float)

    x = np.linalg.solve(A, b)
    residual_norm = float(np.linalg.norm(A @ x - b))
    det_A = float(np.linalg.det(A))

    predicted_econ = round(float(np.sum(x)), 2)
    spell_mid = predicted_econ * 4.0
    spell_low = int(round(spell_mid - 4))
    spell_high = int(round(spell_mid + 4))

    if predicted_econ < 8.2:
        risk_badge = "Tight"
    elif predicted_econ <= 9.6:
        risk_badge = "Manageable"
    else:
        risk_badge = "High Leak"

    # Determine main driver
    drivers = {
        "Bowler Baseline": abs(base_econ - 8.5),
        "Stadium Pace & Boundaries": abs(venue_delta),
        "Pitch Condition": abs(pitch_delta),
    }
    main_driver = max(drivers, key=drivers.get)
    driver_explanation = (
        f"Driven primarily by {main_driver} ({bowler_name} base {base_econ} RPO, "
        f"{stadium_name} delta {venue_delta:+.2f}, {pitch_condition} pitch {pitch_delta:+.2f})."
    )

    return {
        "summary": {
            "bowler_name": bowler_name,
            "bowler_type": bowler_info["type"],
            "stadium_name": stadium_name,
            "pitch_condition": pitch_condition,
            "predicted_death_economy": predicted_econ,
            "four_over_spell_range": f"{spell_low} – {spell_high} runs",
            "risk_badge": risk_badge,
            "main_driver": main_driver,
            "explanation": driver_explanation,
        },
        "proof": {
            "matrix_A": np.round(A, 4).tolist(),
            "vector_b": np.round(b, 4).tolist(),
            "solution_x": np.round(x, 4).tolist(),
            "determinant": round(det_A, 6),
            "residual_norm": residual_norm,
        },
    }
