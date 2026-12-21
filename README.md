# IPL & T20 Match-Intelligence Engine

**A Zero-Jargon Cricket Predictor Using Linear Systems, Rank-Nullity, Eigen-Analysis, and Theory of Equations**

- **100% Offline & Deterministic:** Zero `random`, zero external APIs, zero scraping. All calculations read from `backend/data/` and execute deterministic NumPy/Python linear algebra.
- **Zero-Jargon Main UI + Evaluator Proof Drawer:** Plain-English cards for users, with a toggleable **Evaluator / Math Proof Drawer** on every feature showing exact matrices, residuals (`||Ax - b||`, `|P(r)|`), iteration counts, rank/nullity, determinants, condition numbers, eigenvalues, diagonalization error (`||T - P D P^-1||_F`), and Vieta checks.

---

## Quick Start

### 1. One-Command Run (Windows PowerShell)
```powershell
.\run.ps1
```

### 2. Manual Run
**Backend:**
```powershell
python scripts/seed_data.py
cd backend
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```powershell
cd frontend
npm install
npm run dev
```
Open `http://127.0.0.1:5173` in your browser.

### 3. Run Math Verification Tests
```powershell
cd backend
pytest -v
```

---

## Viva Cheat-Sheet: Endpoint-to-Syllabus Mapping

| Feature | Endpoint | Linear Algebra / Theory of Equations Topic | Key Invariants Verified |
| :--- | :--- | :--- | :--- |
| **1. Score & Chase Estimator** | `POST /api/v1/features/1` | Linear Systems `Ax = b`: Gaussian Elimination, Gauss-Jordan, LU Decomposition, Jacobi, Gauss-Seidel | `||Ax - b|| < 1e-6`, direct vs. iterative convergence |
| **2. Squad Role Auditor** | `POST /api/v1/features/2` | Vector Spaces: Span, Basis, Dimension, Rank, Nullity, **Rank-Nullity Theorem** | `rank(M^T) + nullity(M^T) == n_players` |
| **3. Injury & Shock Fragility** | `POST /api/v1/features/3` | Matrix Algebra: Determinant, Inverse via Row-Reduction, Condition Number | `||P * P^-1 - I||_F < 1e-9`, `det(P) != 0` |
| **4. Momentum & Win Prob** | `POST /api/v1/features/4` | Eigen-Analysis: Eigenvalues, Eigenvectors, Eigenspaces, Diagonalization | `||T - P D P^-1||_F < 1e-8` |
| **5. Bowler Death Economy** | `POST /api/v1/features/5` | Coupled Linear System `Ax = b` (Bowler baseline, Venue delta, Pitch condition) | `||Ax - b|| < 1e-8`, `det(A) != 0` |
| **6. Home-Away Parity** | `POST /api/v1/features/6` | Theory of Equations: Root Transformations (Shift, Scale, Negation) & Reciprocal Equations | Transformed polynomial coefficients & reciprocal gap |
