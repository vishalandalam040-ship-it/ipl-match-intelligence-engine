"""
Pydantic request & response schemas with strict input validation.
"""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


class Feature1Request(BaseModel):
    team_a: str = Field(..., min_length=2, max_length=10)
    team_b: str = Field(..., min_length=2, max_length=10)
    venue: str = Field(..., min_length=3)
    innings_mode: Literal["bat_first", "chase"] = "bat_first"

    @field_validator("team_b")
    @classmethod
    def teams_must_differ(cls, v: str, info) -> str:
        if "team_a" in info.data and v.strip().upper() == info.data["team_a"].strip().upper():
            raise ValueError("team_a and team_b must be different teams.")
        return v


class Feature2Request(BaseModel):
    preset_team: Optional[str] = None
    players: List[str] = Field(default_factory=list, max_length=11)


class Feature3Request(BaseModel):
    team_name: str = Field(..., min_length=2, max_length=10)
    scenario: Literal["bowler_out", "batter_out", "pitch_shift", "all_rounder_out"] = "bowler_out"
    role_filter: Optional[Literal["All", "Bowler", "Batter", "All-Rounder", "Wicket-Keeper"]] = "All"
    player_out: str = Field(..., min_length=2)


class Feature4Request(BaseModel):
    team_name: str = Field(..., min_length=2, max_length=10)
    stadium_name: str = Field(..., min_length=3)
    over: int = Field(..., ge=1, le=20)
    runs_needed: int = Field(..., ge=0, le=350)
    wickets_left: int = Field(..., ge=1, le=10)


class Feature5Request(BaseModel):
    bowler_name: str = Field(..., min_length=2)
    stadium_name: str = Field(..., min_length=3)
    pitch_condition: Literal["Dew", "Dry", "Green", "Neutral"] = "Neutral"


class Feature6Request(BaseModel):
    team: Optional[str] = None
    home_chase: Optional[float] = Field(default=None, gt=0.0, lt=1.0)
    away_defend: Optional[float] = Field(default=None, gt=0.0, lt=1.0)


class MathProofResponse(BaseModel):
    summary: Dict[str, Any]
    proof: Dict[str, Any]
