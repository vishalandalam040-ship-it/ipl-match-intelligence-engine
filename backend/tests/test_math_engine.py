"""
Unit tests verifying mathematical invariants and API validation for all 6 features.
"""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_metadata():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["offline_mode"] is True

    m = client.get("/api/v1/metadata")
    assert m.status_code == 200
    data = m.json()
    assert len(data["teams"]) == 10
    assert len(data["venues"]) == 10
    assert len(data["players"]) >= 32


def test_feature_1_linear_systems_convergence():
    r = client.post("/api/v1/features/1", json={
        "team_a": "CSK",
        "team_b": "MI",
        "venue": "MA Chidambaram Stadium, Chennai",
        "innings_mode": "bat_first",
    })
    assert r.status_code == 200
    proof = r.json()["proof"]
    assert len(proof["solvers"]) == 5
    for solver in proof["solvers"]:
        assert solver["converged"] is True
        assert solver["residual_norm"] < 1e-6


def test_feature_1_same_team_rejected():
    r = client.post("/api/v1/features/1", json={
        "team_a": "CSK",
        "team_b": "CSK",
        "venue": "MA Chidambaram Stadium, Chennai",
        "innings_mode": "bat_first",
    })
    assert r.status_code == 422


def test_feature_2_rank_nullity_and_scholar_writer_all_10_teams():
    m = client.get("/api/v1/metadata").json()
    active_names = {p["player_name"] for p in m["players"]}
    assert "MS Dhoni" not in active_names  # Mentor only in IPL 2027, not active XI

    required_keys = {
        "overall_squad_balance",
        "what_team_is_lacking",
        "what_it_can_improve",
        "in_what_kinds_of_things_it_can_improve",
        "pitches_can_win_easily",
        "pitches_can_lose",
        "situational_win_loss_scenarios",
    }
    for team in m["teams"]:
        r1 = client.post("/api/v1/features/2", json={"preset_team": team})
        r2 = client.post("/api/v1/features/2", json={"preset_team": team})
        assert r1.status_code == 200
        assert r1.json() == r2.json()  # deterministic
        body = r1.json()
        assert body["proof"]["rnt_verified"] is True
        assert body["proof"]["rank"] + body["proof"]["nullity"] == body["proof"]["num_columns"]
        sw = body["summary"]["scholar_writer"]
        for k in required_keys:
            assert isinstance(sw[k], str) and len(sw[k].strip()) > 0


def test_feature_3_per_player_fragility_and_validation():
    r_death = client.post("/api/v1/features/3", json={
        "team_name": "MI",
        "scenario": "bowler_out",
        "role_filter": "Bowler",
        "player_out": "Jasprit Bumrah",
    })
    r_bat = client.post("/api/v1/features/3", json={
        "team_name": "MI",
        "scenario": "batter_out",
        "role_filter": "Batter",
        "player_out": "Rohit Sharma",
    })
    assert r_death.status_code == 200
    assert r_bat.status_code == 200
    assert r_death.json()["proof"]["perturbed_matrix"] != r_bat.json()["proof"]["perturbed_matrix"]
    assert r_death.json()["summary"]["primary_vulnerable_phase"] == "Death Overs (16-20)"
    assert r_bat.json()["summary"]["primary_vulnerable_phase"] == "Powerplay (1-6)"
    assert r_death.json()["proof"]["inverse_verification_error"] < 1e-9
    assert r_death.json()["proof"]["condition_number"] > 1.0

    r_bad = client.post("/api/v1/features/3", json={
        "team_name": "MI",
        "scenario": "bowler_out",
        "player_out": "Ruturaj Gaikwad",  # belongs to CSK, not MI
    })
    assert r_bad.status_code == 422


def test_feature_4_eigen_diagonalization_and_determinism():
    payload = {
        "team_name": "CSK",
        "stadium_name": "MA Chidambaram Stadium, Chennai",
        "over": 15,
        "runs_needed": 58,
        "wickets_left": 6,
    }
    r1 = client.post("/api/v1/features/4", json=payload)
    r2 = client.post("/api/v1/features/4", json=payload)
    assert r1.status_code == 200
    assert r1.json() == r2.json()  # 100% deterministic
    body = r1.json()
    assert isinstance(body["summary"]["can_win"], bool)
    assert body["summary"]["win_verdict"] in {"Likely to Win", "Even Contest", "Uphill Climb"}
    assert body["proof"]["is_diagonalizable"] is True
    assert body["proof"]["diagonalization_error_fro"] < 1e-8


def test_feature_4_unknown_team_or_stadium_rejected():
    r_bad_team = client.post("/api/v1/features/4", json={
        "team_name": "FAKE",
        "stadium_name": "MA Chidambaram Stadium, Chennai",
        "over": 15,
        "runs_needed": 58,
        "wickets_left": 6,
    })
    assert r_bad_team.status_code == 422

    r_bad_stadium = client.post("/api/v1/features/4", json={
        "team_name": "CSK",
        "stadium_name": "Unknown Stadium",
        "over": 15,
        "runs_needed": 58,
        "wickets_left": 6,
    })
    assert r_bad_stadium.status_code == 422


def test_feature_5_death_economy_predictor_and_validation():
    payload = {
        "bowler_name": "Jasprit Bumrah",
        "stadium_name": "Wankhede Stadium, Mumbai",
        "pitch_condition": "Dew",
    }
    r1 = client.post("/api/v1/features/5", json=payload)
    r2 = client.post("/api/v1/features/5", json=payload)
    assert r1.status_code == 200
    assert r1.json() == r2.json()  # deterministic
    body = r1.json()
    assert body["summary"]["risk_badge"] in {"Tight", "Manageable", "High Leak"}
    assert body["proof"]["residual_norm"] < 1e-8

    r_bad = client.post("/api/v1/features/5", json={
        "bowler_name": "Unknown Bowler",
        "stadium_name": "Wankhede Stadium, Mumbai",
        "pitch_condition": "Dew",
    })
    assert r_bad.status_code == 422


def test_feature_6_root_transforms_and_parity_breakdown():
    r = client.post("/api/v1/features/6", json={"team": "CSK"})
    assert r.status_code == 200
    summary = r.json()["summary"]
    for key in ("home_chase", "away_chase", "home_defend", "away_defend"):
        assert "wins" in summary[key]
        assert "total" in summary[key]
        assert "pct" in summary[key]
    assert "target_explanation" in summary
    proof = r.json()["proof"]
    assert len(proof["transformed_polynomials"]["negated_x_to_minus_x"]) == 3
    assert len(proof["transformed_polynomials"]["shifted_x_minus_0_5"]) == 3
    assert len(proof["transformed_polynomials"]["scaled_2x"]) == 3
