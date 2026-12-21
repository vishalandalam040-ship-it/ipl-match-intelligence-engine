"""
Feature 1: First-Innings & Chase Target Estimator
Solves Ax = b using:
  1. Gaussian Elimination (with partial pivoting)
  2. Gauss-Jordan Elimination
  3. LU Decomposition (Doolittle)
  4. Jacobi Iterative Method
  5. Gauss-Seidel Iterative Method
"""

from typing import Any, Dict, List
import numpy as np


def _check_singular(A: np.ndarray) -> None:
    det = float(np.linalg.det(A))
    if abs(det) < 1e-10:
        raise ValueError(f"System matrix A is singular or near-singular (det(A) = {det:.3e}).")


def gaussian_elimination(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(b)
    M = np.hstack([A.astype(float), b.astype(float).reshape(-1, 1)])
    for i in range(n):
        pivot = int(np.argmax(np.abs(M[i:, i])) + i)
        if abs(M[pivot, i]) < 1e-12:
            raise ValueError("Zero pivot encountered in Gaussian elimination.")
        if pivot != i:
            M[[i, pivot]] = M[[pivot, i]]
        for j in range(i + 1, n):
            factor = M[j, i] / M[i, i]
            M[j, i:] -= factor * M[i, i:]
    x = np.zeros(n, dtype=float)
    for i in range(n - 1, -1, -1):
        x[i] = (M[i, -1] - np.dot(M[i, i + 1 : n], x[i + 1 : n])) / M[i, i]
    return x


def gauss_jordan(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(b)
    M = np.hstack([A.astype(float), b.astype(float).reshape(-1, 1)])
    for i in range(n):
        pivot = int(np.argmax(np.abs(M[i:, i])) + i)
        if abs(M[pivot, i]) < 1e-12:
            raise ValueError("Zero pivot encountered in Gauss-Jordan elimination.")
        if pivot != i:
            M[[i, pivot]] = M[[pivot, i]]
        M[i] = M[i] / M[i, i]
        for j in range(n):
            if j != i:
                M[j] -= M[j, i] * M[i]
    return M[:, -1]


def lu_decomposition_solve(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(b)
    L = np.eye(n, dtype=float)
    U = np.zeros((n, n), dtype=float)
    for i in range(n):
        for k in range(i, n):
            U[i, k] = A[i, k] - sum(L[i, j] * U[j, k] for j in range(i))
        if abs(U[i, i]) < 1e-12:
            raise ValueError("Zero pivot encountered in LU decomposition.")
        for k in range(i + 1, n):
            L[k, i] = (A[k, i] - sum(L[k, j] * U[j, i] for j in range(i))) / U[i, i]
    y = np.zeros(n, dtype=float)
    for i in range(n):
        y[i] = b[i] - sum(L[i, j] * y[j] for j in range(i))
    x = np.zeros(n, dtype=float)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(U[i, j] * x[j] for j in range(i + 1, n))) / U[i, i]
    return x


def jacobi_solve(A: np.ndarray, b: np.ndarray, tol: float = 1e-8, max_iter: int = 200) -> Dict[str, Any]:
    n = len(b)
    x = np.zeros(n, dtype=float)
    D = np.diag(A)
    if np.any(np.abs(D) < 1e-12):
        raise ValueError("Zero diagonal entry encountered in Jacobi method.")
    R = A - np.diagflat(D)
    converged = False
    iters = 0
    for it in range(1, max_iter + 1):
        x_new = (b - np.dot(R, x)) / D
        iters = it
        if np.linalg.norm(x_new - x, ord=np.inf) < tol:
            x = x_new
            converged = True
            break
        x = x_new
    return {"x": x, "iterations": iters, "converged": converged}


def gauss_seidel_solve(A: np.ndarray, b: np.ndarray, tol: float = 1e-8, max_iter: int = 200) -> Dict[str, Any]:
    n = len(b)
    x = np.zeros(n, dtype=float)
    converged = False
    iters = 0
    for it in range(1, max_iter + 1):
        x_new = x.copy()
        for i in range(n):
            if abs(A[i, i]) < 1e-12:
                raise ValueError("Zero diagonal entry encountered in Gauss-Seidel method.")
            s1 = np.dot(A[i, :i], x_new[:i])
            s2 = np.dot(A[i, i + 1 :], x[i + 1 :])
            x_new[i] = (b[i] - s1 - s2) / A[i, i]
        iters = it
        if np.linalg.norm(x_new - x, ord=np.inf) < tol:
            x = x_new
            converged = True
            break
        x = x_new
    return {"x": x, "iterations": iters, "converged": converged}


def estimate_match_score(
    team_a_rates: Dict[str, float],
    team_b_rates: Dict[str, float],
    venue_data: Dict[str, float],
    innings_mode: str,
) -> Dict[str, Any]:
    """
    Formulates a strictly diagonally dominant 3x3 linear system Ax = b
    representing Powerplay, Middle, and Death phase scoring equilibrium.
    x = [pp_score, mid_score, death_score]
    """
    if innings_mode == "bat_first":
        bat, bowl = team_a_rates, team_b_rates
        chase_mult = 1.0
    else:
        bat, bowl = team_b_rates, team_a_rates
        chase_mult = venue_data["chase_factor"]

    # Diagonally dominant phase-coupling matrix A
    A = np.array([
        [1.0 + 0.04 * bowl["bowl_pp"], -0.12, -0.05],
        [-0.14, 1.0 + 0.04 * bowl["bowl_mid"], -0.10],
        [-0.04, -0.15, 1.0 + 0.035 * bowl["bowl_death"]],
    ], dtype=float)

    # Right-hand side b: phase par + batting aggression
    b = np.array([
        0.55 * venue_data["par_pp"] + 3.2 * bat["pp_rr"],
        0.55 * venue_data["par_mid"] + 4.8 * bat["mid_rr"],
        0.55 * venue_data["par_death"] + 2.8 * bat["death_rr"],
    ], dtype=float) * chase_mult

    _check_singular(A)

    x_gauss = gaussian_elimination(A, b)
    x_gj = gauss_jordan(A, b)
    x_lu = lu_decomposition_solve(A, b)
    jac = jacobi_solve(A, b)
    gs = gauss_seidel_solve(A, b)

    solvers = [
        {"method": "Gaussian Elimination", "type": "Direct", "iterations": 1, "converged": True,
         "x": np.round(x_gauss, 4).tolist(), "residual_norm": float(np.linalg.norm(A @ x_gauss - b))},
        {"method": "Gauss-Jordan", "type": "Direct", "iterations": 1, "converged": True,
         "x": np.round(x_gj, 4).tolist(), "residual_norm": float(np.linalg.norm(A @ x_gj - b))},
        {"method": "LU Decomposition", "type": "Direct", "iterations": 1, "converged": True,
         "x": np.round(x_lu, 4).tolist(), "residual_norm": float(np.linalg.norm(A @ x_lu - b))},
        {"method": "Jacobi Iterative", "type": "Iterative", "iterations": jac["iterations"], "converged": jac["converged"],
         "x": np.round(jac["x"], 4).tolist(), "residual_norm": float(np.linalg.norm(A @ jac["x"] - b))},
        {"method": "Gauss-Seidel Iterative", "type": "Iterative", "iterations": gs["iterations"], "converged": gs["converged"],
         "x": np.round(gs["x"], 4).tolist(), "residual_norm": float(np.linalg.norm(A @ gs["x"] - b))},
    ]

    projected_total = float(np.sum(x_lu))
    low = int(round(projected_total - 7))
    high = int(round(projected_total + 7))

    if innings_mode == "bat_first":
        difficulty = "High-Scoring Pitch" if projected_total >= 188 else ("Balanced Surface" if projected_total >= 170 else "Bowling-Friendly")
    else:
        difficulty = "Tough Chase" if projected_total >= 190 else ("Manageable Chase" if projected_total >= 172 else "Favorable Chase")

    return {
        "summary": {
            "projected_score": round(projected_total, 1),
            "score_range": f"{low} – {high}",
            "phase_breakdown": {
                "powerplay": round(float(x_lu[0]), 1),
                "middle": round(float(x_lu[1]), 1),
                "death": round(float(x_lu[2]), 1),
            },
            "difficulty_label": difficulty,
        },
        "proof": {
            "matrix_A": np.round(A, 4).tolist(),
            "vector_b": np.round(b, 4).tolist(),
            "determinant": float(np.linalg.det(A)),
            "condition_number": float(np.linalg.cond(A)),
            "solvers": solvers,
        },
    }
