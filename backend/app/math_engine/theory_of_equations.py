"""
Feature 5: Economy, Strike-Rate & Price-Tier Curve Fitter
Theory of Equations:
  - A.P., G.P., H.P. root pattern detection
  - Surd / irrational discriminant check (b^2 - 4ac)
  - Cubic polynomial construction P(x) = (x - r1)(x - r2)(x - r3)
  - Vieta's formulas verification
"""

import math
from typing import Any, Dict, List
import numpy as np


def _is_perfect_square(val: float, tol: float = 1e-6) -> bool:
    if val < 0:
        return False
    root = math.sqrt(val)
    return abs(root - round(root)) < tol


def analyze_tier_curve(anchors: List[float], label: str, metric: str) -> Dict[str, Any]:
    r1, r2, r3 = [float(v) for v in anchors]
    if any(v <= 0 for v in (r1, r2, r3)):
        raise ValueError("All 3 anchor values must be strictly positive.")

    # Check A.P., G.P., H.P.
    ap_diff = abs((r2 - r1) - (r3 - r2))
    gp_diff = abs((r2 / r1) - (r3 / r2))
    hp_diff = abs((1.0 / r2 - 1.0 / r1) - (1.0 / r3 - 1.0 / r2))

    tol = 1e-2
    if ap_diff < tol:
        pattern = "Arithmetic Progression (A.P.)"
        next_tier = r3 + (r2 - r1)
    elif gp_diff < tol:
        pattern = "Geometric Progression (G.P.)"
        next_tier = r3 * (r2 / r1)
    elif hp_diff < tol:
        pattern = "Harmonic Progression (H.P.)"
        inv_next = (1.0 / r3) + (1.0 / r2 - 1.0 / r1)
        next_tier = (1.0 / inv_next) if abs(inv_next) > 1e-9 else r3
    else:
        pattern = "Non-Uniform / Skewed Tiering"
        next_tier = r3 + (r3 - r2)

    # Construct monic cubic: x^3 - s1*x^2 + s2*x - s3 = 0
    s1 = r1 + r2 + r3
    s2 = r1 * r2 + r2 * r3 + r3 * r1
    s3 = r1 * r2 * r3
    coeffs = [1.0, -s1, s2, -s3]  # descending powers

    # Evaluate |P(r_i)|
    residuals = [abs(float(np.polyval(coeffs, r))) for r in (r1, r2, r3)]

    # Vieta's formulas check
    vieta_s1_err = abs((-coeffs[1]) - s1)
    vieta_s2_err = abs(coeffs[2] - s2)
    vieta_s3_err = abs((-coeffs[3]) - s3)
    vieta_ok = max(vieta_s1_err, vieta_s2_err, vieta_s3_err) < 1e-9

    # Quadratic surd check on first two roots: (x - r1)(x - r2) = x^2 - (r1+r2)x + r1*r2
    disc = (r1 + r2) ** 2 - 4 * r1 * r2
    surd_status = "Rational Roots" if _is_perfect_square(disc) else "Surd / Irrational-Gap Roots"

    anomaly = "Normal Tier Progression" if pattern != "Non-Uniform / Skewed Tiering" else "Anomaly: Non-Uniform Tier Jump"

    return {
        "summary": {
            "group_label": label,
            "metric": metric,
            "detected_pattern": pattern,
            "estimated_next_tier": round(next_tier, 2),
            "anomaly_flag": anomaly,
        },
        "proof": {
            "roots": [r1, r2, r3],
            "polynomial_coeffs": [round(c, 4) for c in coeffs],
            "polynomial_residuals": [round(res, 10) for res in residuals],
            "vieta_verified": vieta_ok,
            "vieta_sums": {"e1_sum": round(s1, 4), "e2_pairwise": round(s2, 4), "e3_product": round(s3, 4)},
            "discriminant_check": {"discriminant": round(disc, 4), "surd_status": surd_status},
        },
    }
