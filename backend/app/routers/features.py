"""
Features router: /api/v1/features/1..6
Strict input validation, honest HTTP 400/404 errors, zero fabricated fallbacks.
"""

from fastapi import APIRouter, HTTPException
from ..data_loader import (
    load_bowler_death_stats,
    load_bowling_splits,
    load_ipl_2027_squads,
    load_phase_rates,
    load_player_profiles,
    load_tier_anchors,
    load_transition_states,
    load_venue_splits,
)
from ..math_engine.death_economy import predict_death_economy
from ..math_engine.eigen_momentum import analyze_momentum_regime
from ..math_engine.linear_systems import estimate_match_score
from ..math_engine.matrix_fragility import test_squad_fragility
from ..math_engine.rank_nullity import analyze_squad_roles
from ..math_engine.root_transforms import check_chase_parity
from ..schemas import (
    Feature1Request,
    Feature2Request,
    Feature3Request,
    Feature4Request,
    Feature5Request,
    Feature6Request,
    MathProofResponse,
)

router = APIRouter(prefix="/api/v1/features", tags=["Features"])


@router.post("/1", response_model=MathProofResponse)
def feature_1_score_estimator(req: Feature1Request):
    data = load_phase_rates()
    teams = data["teams"]
    venues = data["venues"]

    t_a = req.team_a.strip().upper()
    t_b = req.team_b.strip().upper()
    if t_a not in teams:
        raise HTTPException(status_code=404, detail=f"Team '{req.team_a}' not found in local dataset.")
    if t_b not in teams:
        raise HTTPException(status_code=404, detail=f"Team '{req.team_b}' not found in local dataset.")
    if req.venue not in venues:
        raise HTTPException(status_code=404, detail=f"Venue '{req.venue}' not found in local dataset.")

    try:
        return estimate_match_score(teams[t_a], teams[t_b], venues[req.venue], req.innings_mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/2", response_model=MathProofResponse)
def feature_2_squad_auditor(req: Feature2Request):
    all_players = load_player_profiles()
    by_name = {p["player_name"].lower(): p for p in all_players}

    selected = []
    if req.players:
        for name in req.players:
            key = name.strip().lower()
            if key not in by_name:
                raise HTTPException(status_code=404, detail=f"Player '{name}' not found in player_profiles.csv.")
            selected.append(by_name[key])
    elif req.preset_team:
        team_code = req.preset_team.strip().upper()
        selected = [p for p in all_players if p["team"] == team_code]
        if not selected:
            raise HTTPException(status_code=404, detail=f"No players found for preset team '{req.preset_team}'.")
    else:
        raise HTTPException(status_code=400, detail="Provide either 'preset_team' or a non-empty 'players' list.")

    try:
        return analyze_squad_roles(selected)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/3", response_model=MathProofResponse)
def feature_3_fragility_tester(req: Feature3Request):
    splits = load_bowling_splits()
    squads = load_ipl_2027_squads()
    team_code = req.team_name.strip().upper()
    if team_code not in splits or team_code not in squads:
        raise HTTPException(status_code=422, detail=f"Unknown team_name '{req.team_name}' in IPL 2027 dataset.")

    team_squad = squads[team_code]
    player_info = next((p for p in team_squad if p["name"].lower() == req.player_out.strip().lower()), None)
    if not player_info:
        raise HTTPException(
            status_code=422,
            detail=f"Player '{req.player_out}' is not in {team_code}'s IPL 2027 active squad.",
        )
    remaining = [p for p in team_squad if p["name"] != player_info["name"]]

    try:
        return test_squad_fragility(splits[team_code], req.scenario, player_info, remaining)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/4", response_model=MathProofResponse)
def feature_4_momentum_regime(req: Feature4Request):
    ts = load_transition_states()
    phase = load_phase_rates()
    splits = load_venue_splits()

    team_code = req.team_name.strip().upper()
    if team_code not in splits:
        raise HTTPException(status_code=422, detail=f"Unknown team_name '{req.team_name}' in local dataset.")
    if req.stadium_name not in phase["venues"]:
        raise HTTPException(status_code=422, detail=f"Unknown stadium_name '{req.stadium_name}' in local dataset.")

    home_chase_rate = splits[team_code]["home_chase_win_rate"]
    chase_factor = phase["venues"][req.stadium_name]["chase_factor"]

    try:
        return analyze_momentum_regime(
            ts["base_matrix"],
            ts["state_run_rates"],
            req.over,
            req.runs_needed,
            req.wickets_left,
            team_name=team_code,
            stadium_name=req.stadium_name,
            home_chase_rate=home_chase_rate,
            chase_factor=chase_factor,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/5", response_model=MathProofResponse)
def feature_5_death_economy(req: Feature5Request):
    death_stats = load_bowler_death_stats()
    phase = load_phase_rates()

    bowlers = death_stats["bowlers"]
    pitches = death_stats["pitch_conditions"]

    if req.bowler_name not in bowlers:
        raise HTTPException(status_code=422, detail=f"Unknown bowler_name '{req.bowler_name}' in local dataset.")
    if req.stadium_name not in phase["venues"]:
        raise HTTPException(status_code=422, detail=f"Unknown stadium_name '{req.stadium_name}' in local dataset.")
    if req.pitch_condition not in pitches:
        raise HTTPException(status_code=422, detail=f"Unknown pitch_condition '{req.pitch_condition}'.")

    try:
        return predict_death_economy(
            req.bowler_name,
            bowlers[req.bowler_name],
            req.stadium_name,
            phase["venues"][req.stadium_name],
            req.pitch_condition,
            pitches[req.pitch_condition],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/6", response_model=MathProofResponse)
def feature_6_parity_checker(req: Feature6Request):
    splits = load_venue_splits()
    team_record = None
    if req.home_chase is not None and req.away_defend is not None:
        home_chase = req.home_chase
        away_defend = req.away_defend
        par_target = 180.0
    elif req.team:
        team_code = req.team.strip().upper()
        if team_code not in splits:
            raise HTTPException(status_code=404, detail=f"Team '{req.team}' not found in venue_splits.csv.")
        team_record = splits[team_code]
        home_chase = team_record["home_chase_win_rate"]
        away_defend = team_record["away_defend_win_rate"]
        par_target = team_record["par_target"]
    else:
        raise HTTPException(status_code=400, detail="Provide either 'team' or both 'home_chase' and 'away_defend'.")

    try:
        return check_chase_parity(home_chase, away_defend, par_target, team_record=team_record)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
