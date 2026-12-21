"""
Cached local dataset loader for backend/data/.
Zero external APIs, zero scraping, zero randomness.
"""

import csv
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_phase_rates() -> Dict[str, Any]:
    with open(DATA_DIR / "phase_rates.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_bowling_splits() -> Dict[str, List[List[float]]]:
    with open(DATA_DIR / "bowling_splits.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_transition_states() -> Dict[str, Any]:
    with open(DATA_DIR / "transition_states.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_player_profiles() -> List[Dict[str, Any]]:
    players: List[Dict[str, Any]] = []
    with open(DATA_DIR / "player_profiles.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            players.append({
                "player_name": row["player_name"],
                "team": row["team"],
                "primary_role": row["primary_role"],
                "features": [
                    float(row["powerplay_bat"]),
                    float(row["middle_anchor"]),
                    float(row["death_finisher"]),
                    float(row["pace_bowl"]),
                    float(row["spin_bowl"]),
                    float(row["wicket_keeper"]),
                ],
            })
    return players


@lru_cache(maxsize=1)
def load_tier_anchors() -> List[Dict[str, Any]]:
    groups: List[Dict[str, Any]] = []
    with open(DATA_DIR / "tier_anchors.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            groups.append({
                "group_id": row["group_id"],
                "label": row["label"],
                "metric": row["metric"],
                "anchors": [float(row["anchor_1"]), float(row["anchor_2"]), float(row["anchor_3"])],
            })
    return groups


@lru_cache(maxsize=1)
def load_venue_splits() -> Dict[str, Dict[str, float]]:
    splits: Dict[str, Dict[str, float]] = {}
    with open(DATA_DIR / "venue_splits.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            splits[row["team"]] = {
                "home_chase_wins": int(row["home_chase_wins"]),
                "home_chase_total": int(row["home_chase_total"]),
                "away_chase_wins": int(row["away_chase_wins"]),
                "away_chase_total": int(row["away_chase_total"]),
                "home_defend_wins": int(row["home_defend_wins"]),
                "home_defend_total": int(row["home_defend_total"]),
                "away_defend_wins": int(row["away_defend_wins"]),
                "away_defend_total": int(row["away_defend_total"]),
                "home_chase_win_rate": float(row["home_chase_win_rate"]),
                "away_defend_win_rate": float(row["away_defend_win_rate"]),
                "par_target": float(row["par_target"]),
            }
    return splits


@lru_cache(maxsize=1)
def load_bowler_death_stats() -> Dict[str, Any]:
    with open(DATA_DIR / "bowler_death_stats.json", "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_ipl_2027_squads() -> Dict[str, List[Dict[str, Any]]]:
    with open(DATA_DIR / "ipl_2027_squads.json", "r", encoding="utf-8") as f:
        return json.load(f)
