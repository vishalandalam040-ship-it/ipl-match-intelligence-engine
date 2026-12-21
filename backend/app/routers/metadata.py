"""
Metadata router: serves teams, venues, players, and tier anchor groups from local data.
"""

from fastapi import APIRouter
from ..data_loader import (
    load_bowler_death_stats,
    load_ipl_2027_squads,
    load_phase_rates,
    load_player_profiles,
    load_tier_anchors,
    load_venue_splits,
)

router = APIRouter(prefix="/api/v1/metadata", tags=["Metadata"])


@router.get("")
def get_metadata():
    phase = load_phase_rates()
    players = load_player_profiles()
    tiers = load_tier_anchors()
    venue_splits = load_venue_splits()
    death_stats = load_bowler_death_stats()
    squads_2027 = load_ipl_2027_squads()

    return {
        "teams": sorted(list(phase["teams"].keys())),
        "venues": list(phase["venues"].keys()),
        "players": players,
        "ipl_2027_squads": squads_2027,
        "bowlers": sorted(list(death_stats["bowlers"].keys())),
        "pitch_conditions": list(death_stats["pitch_conditions"].keys()),
        "tier_groups": tiers,
        "venue_splits": venue_splits,
    }
