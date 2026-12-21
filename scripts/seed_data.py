"""
Deterministic offline dataset generator for the IPL & T20 Match-Intelligence Engine.
Zero randomness: all values are fixed, realistic T20 cricket metrics.
Outputs to backend/data/:
  - matches.csv
  - phase_rates.json
  - player_profiles.csv
  - bowling_splits.json
  - transition_states.json
  - tier_anchors.csv
  - venue_splits.csv
"""

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "backend" / "data"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def seed_matches() -> None:
    rows = [
        ["match_id", "team_a", "team_b", "venue", "innings_1_score", "innings_2_score", "winner"],
        [101, "CSK", "MI", "MA Chidambaram Stadium, Chennai", 178, 172, "CSK"],
        [102, "MI", "RCB", "Wankhede Stadium, Mumbai", 196, 199, "RCB"],
        [103, "RCB", "KKR", "M. Chinnaswamy Stadium, Bengaluru", 204, 208, "KKR"],
        [104, "KKR", "SRH", "Eden Gardens, Kolkata", 188, 181, "KKR"],
        [105, "SRH", "RR", "Rajiv Gandhi Intl. Stadium, Hyderabad", 201, 194, "SRH"],
        [106, "RR", "GT", "Sawai Mansingh Stadium, Jaipur", 176, 179, "GT"],
        [107, "GT", "DC", "Narendra Modi Stadium, Ahmedabad", 185, 171, "GT"],
        [108, "DC", "PBKS", "Arun Jaitley Stadium, Delhi", 192, 187, "DC"],
        [109, "PBKS", "LSG", "PCA New Stadium, Mullanpur", 181, 184, "LSG"],
        [110, "LSG", "CSK", "BRSABV Ekana Stadium, Lucknow", 168, 162, "LSG"],
    ]
    with open(DATA_DIR / "matches.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def seed_phase_rates() -> None:
    """
    Phase run-rates and wicket-pressure coefficients for Powerplay (1-6),
    Middle (7-15), and Death (16-20) overs, used to build Ax = b in Feature 1.
    """
    data = {
        "teams": {
            "CSK": {"pp_rr": 8.4, "mid_rr": 8.1, "death_rr": 10.8, "bowl_pp": 7.6, "bowl_mid": 7.4, "bowl_death": 9.8},
            "MI":  {"pp_rr": 8.8, "mid_rr": 8.5, "death_rr": 11.2, "bowl_pp": 8.1, "bowl_mid": 7.9, "bowl_death": 9.5},
            "RCB": {"pp_rr": 9.1, "mid_rr": 8.6, "death_rr": 11.0, "bowl_pp": 8.7, "bowl_mid": 8.4, "bowl_death": 10.9},
            "KKR": {"pp_rr": 9.3, "mid_rr": 8.4, "death_rr": 11.4, "bowl_pp": 7.9, "bowl_mid": 7.5, "bowl_death": 9.9},
            "SRH": {"pp_rr": 9.6, "mid_rr": 8.7, "death_rr": 11.1, "bowl_pp": 8.3, "bowl_mid": 8.1, "bowl_death": 10.4},
            "RR":  {"pp_rr": 8.6, "mid_rr": 8.3, "death_rr": 10.6, "bowl_pp": 7.8, "bowl_mid": 7.6, "bowl_death": 10.1},
            "GT":  {"pp_rr": 8.2, "mid_rr": 8.4, "death_rr": 10.9, "bowl_pp": 7.7, "bowl_mid": 7.5, "bowl_death": 9.6},
            "DC":  {"pp_rr": 8.9, "mid_rr": 8.2, "death_rr": 10.5, "bowl_pp": 8.2, "bowl_mid": 8.0, "bowl_death": 10.3},
            "PBKS":{"pp_rr": 8.7, "mid_rr": 8.0, "death_rr": 10.7, "bowl_pp": 8.5, "bowl_mid": 8.2, "bowl_death": 10.6},
            "LSG": {"pp_rr": 8.1, "mid_rr": 7.9, "death_rr": 10.4, "bowl_pp": 7.8, "bowl_mid": 7.7, "bowl_death": 10.0},
        },
        "venues": {
            "MA Chidambaram Stadium, Chennai":      {"par_pp": 46.0, "par_mid": 68.0, "par_death": 52.0, "chase_factor": 0.96},
            "Wankhede Stadium, Mumbai":             {"par_pp": 54.0, "par_mid": 76.0, "par_death": 62.0, "chase_factor": 1.05},
            "M. Chinnaswamy Stadium, Bengaluru":    {"par_pp": 56.0, "par_mid": 80.0, "par_death": 66.0, "chase_factor": 1.06},
            "Eden Gardens, Kolkata":                {"par_pp": 52.0, "par_mid": 74.0, "par_death": 58.0, "chase_factor": 1.02},
            "Rajiv Gandhi Intl. Stadium, Hyderabad":{"par_pp": 53.0, "par_mid": 75.0, "par_death": 59.0, "chase_factor": 1.01},
            "Sawai Mansingh Stadium, Jaipur":       {"par_pp": 48.0, "par_mid": 70.0, "par_death": 54.0, "chase_factor": 0.99},
            "Narendra Modi Stadium, Ahmedabad":     {"par_pp": 50.0, "par_mid": 73.0, "par_death": 57.0, "chase_factor": 1.01},
            "Arun Jaitley Stadium, Delhi":          {"par_pp": 51.0, "par_mid": 74.0, "par_death": 58.0, "chase_factor": 1.03},
            "PCA New Stadium, Mullanpur":           {"par_pp": 49.0, "par_mid": 71.0, "par_death": 55.0, "chase_factor": 1.00},
            "BRSABV Ekana Stadium, Lucknow":        {"par_pp": 44.0, "par_mid": 65.0, "par_death": 49.0, "chase_factor": 0.95},
        },
    }
    with open(DATA_DIR / "phase_rates.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def seed_player_profiles() -> None:
    """
    IPL 2027 active squad role-feature vectors (6 features) after 17 Nov 2026 retentions,
    pre-auction trades, and 16 Dec 2026 Goa auction:
      powerplay_bat, middle_anchor, death_finisher, pace_bowl, spin_bowl, wicket_keeper
    """
    rows = [
        ["player_name", "team", "primary_role", "powerplay_bat", "middle_anchor", "death_finisher", "pace_bowl", "spin_bowl", "wicket_keeper"],
        # CSK
        ["Ruturaj Gaikwad", "CSK", "Captain/Opener", 1.0, 0.5, 0.0, 0.0, 0.0, 0.0],
        ["Sanju Samson", "CSK", "Top-Order/WK", 1.0, 0.5, 0.0, 0.0, 0.0, 1.0],
        ["Shivam Dube", "CSK", "Middle Hitter", 0.0, 1.0, 0.5, 0.0, 0.0, 0.0],
        ["Nitish Rana", "CSK", "Middle Batter", 0.0, 1.0, 0.0, 0.0, 0.5, 0.0],
        ["Kartik Sharma", "CSK", "Finisher/WK", 0.0, 0.0, 1.0, 0.0, 0.0, 1.0],
        ["Samant Jakhar", "CSK", "All-Rounder", 0.0, 0.5, 0.5, 0.5, 0.0, 0.0],
        ["Noor Ahmad", "CSK", "Spin Bowler", 0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
        ["Avesh Khan", "CSK", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Tushar Deshpande", "CSK", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # MI
        ["Rohit Sharma", "MI", "Captain/Opener", 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        ["Suryakumar Yadav", "MI", "Middle Batter", 0.0, 1.0, 0.5, 0.0, 0.0, 0.0],
        ["Tilak Varma", "MI", "Middle Batter", 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
        ["Mitchell Santner", "MI", "Spin All-Rounder", 0.0, 0.5, 0.5, 0.0, 1.0, 0.0],
        ["Jasprit Bumrah", "MI", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Arshdeep Singh", "MI", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Matheesha Pathirana", "MI", "Death Pacer", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # DC
        ["KL Rahul", "DC", "Captain/Opener", 1.0, 0.5, 0.0, 0.0, 0.0, 1.0],
        ["Rishabh Pant", "DC", "Middle/WK", 0.0, 1.0, 0.5, 0.0, 0.0, 1.0],
        ["Tristan Stubbs", "DC", "Finisher", 0.0, 0.5, 1.0, 0.0, 0.0, 0.0],
        ["David Miller", "DC", "Finisher", 0.0, 0.0, 1.0, 0.0, 0.0, 0.0],
        ["Axar Patel", "DC", "Spin All-Rounder", 0.0, 0.5, 0.5, 0.0, 1.0, 0.0],
        ["Mukesh Kumar", "DC", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Sonny Baker", "DC", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # GT
        ["Shubman Gill", "GT", "Captain/Opener", 1.0, 0.5, 0.0, 0.0, 0.0, 0.0],
        ["Jos Buttler", "GT", "Opener/WK", 1.0, 0.0, 0.5, 0.0, 0.0, 1.0],
        ["Sai Sudharsan", "GT", "Top-Order Anchor", 0.5, 1.0, 0.0, 0.0, 0.0, 0.0],
        ["Rashid Khan", "GT", "Spin All-Rounder", 0.0, 0.0, 0.5, 0.0, 1.0, 0.0],
        ["Mohammed Siraj", "GT", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Kagiso Rabada", "GT", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Harshal Patel", "GT", "Death Pacer", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # KKR
        ["Finn Allen", "KKR", "Opener/WK", 1.0, 0.0, 0.0, 0.0, 0.0, 1.0],
        ["Sunil Narine", "KKR", "Spin All-Rounder", 1.0, 0.0, 0.0, 0.0, 1.0, 0.0],
        ["Angkrish Raghuvanshi", "KKR", "Top-Order", 0.5, 1.0, 0.0, 0.0, 0.0, 0.0],
        ["Cameron Green", "KKR", "Pace All-Rounder", 0.0, 1.0, 0.5, 1.0, 0.0, 0.0],
        ["Ben Stokes", "KKR", "Pace All-Rounder", 0.0, 0.5, 0.5, 1.0, 0.0, 0.0],
        ["Dan Lawrence", "KKR", "Middle Batter", 0.0, 1.0, 0.0, 0.0, 0.5, 0.0],
        ["Nehal Wadhera", "KKR", "Middle/Finisher", 0.0, 0.5, 1.0, 0.0, 0.0, 0.0],
        ["Rinku Singh", "KKR", "Finisher", 0.0, 0.5, 1.0, 0.0, 0.0, 0.0],
        ["Varun Chakaravarthy", "KKR", "Spin Bowler", 0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
        # LSG
        ["Aiden Markram", "LSG", "Top-Order", 1.0, 0.5, 0.0, 0.0, 0.5, 0.0],
        ["Nicholas Pooran", "LSG", "Middle/WK", 0.0, 1.0, 1.0, 0.0, 0.0, 1.0],
        ["Sam Curran", "LSG", "Pace All-Rounder", 0.0, 0.5, 0.5, 1.0, 0.0, 0.0],
        ["Kuldeep Yadav", "LSG", "Spin Bowler", 0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
        ["Mayank Yadav", "LSG", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Siddharth Joon", "LSG", "Finisher/All-Rounder", 0.0, 0.5, 1.0, 0.5, 0.0, 0.0],
        # PBKS
        ["Priyansh Arya", "PBKS", "Opener", 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        ["Prabhsimran Singh", "PBKS", "Opener/WK", 1.0, 0.0, 0.0, 0.0, 0.0, 1.0],
        ["Shreyas Iyer", "PBKS", "Captain/Middle", 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
        ["Hardik Pandya", "PBKS", "Pace All-Rounder", 0.0, 0.5, 1.0, 1.0, 0.0, 0.0],
        ["Marcus Stoinis", "PBKS", "Pace All-Rounder", 0.0, 0.5, 1.0, 1.0, 0.0, 0.0],
        ["Yuzvendra Chahal", "PBKS", "Spin Bowler", 0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
        ["Trent Boult", "PBKS", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # RR
        ["Yashasvi Jaiswal", "RR", "Opener", 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        ["Vaibhav Sooryavanshi", "RR", "Opener", 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        ["Riyan Parag", "RR", "Captain/Middle", 0.0, 1.0, 0.5, 0.0, 0.5, 0.0],
        ["Ravindra Jadeja", "RR", "Spin All-Rounder", 0.0, 0.5, 0.5, 0.0, 1.0, 0.0],
        ["Jofra Archer", "RR", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Mohammed Shami", "RR", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Nahid Rana", "RR", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # RCB
        ["Virat Kohli", "RCB", "Opener", 1.0, 0.5, 0.0, 0.0, 0.0, 0.0],
        ["Phil Salt", "RCB", "Opener/WK", 1.0, 0.0, 0.0, 0.0, 0.0, 1.0],
        ["Rajat Patidar", "RCB", "Captain/Middle", 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
        ["Jitesh Sharma", "RCB", "Finisher/WK", 0.0, 0.0, 1.0, 0.0, 0.0, 1.0],
        ["Krunal Pandya", "RCB", "Spin All-Rounder", 0.0, 0.5, 0.5, 0.0, 1.0, 0.0],
        ["Josh Hazlewood", "RCB", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Bhuvneshwar Kumar", "RCB", "Pace Bowler", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        # SRH
        ["Abhishek Sharma", "SRH", "Opener", 1.0, 0.0, 0.0, 0.0, 0.5, 0.0],
        ["Ishan Kishan", "SRH", "Opener/WK", 1.0, 0.0, 0.0, 0.0, 0.0, 1.0],
        ["Heinrich Klaasen", "SRH", "Middle/WK", 0.0, 1.0, 1.0, 0.0, 0.0, 1.0],
        ["Nitish Kumar Reddy", "SRH", "Pace All-Rounder", 0.0, 0.5, 0.5, 1.0, 0.0, 0.0],
        ["Pat Cummins", "SRH", "Captain/Pacer", 0.0, 0.0, 0.5, 1.0, 0.0, 0.0],
        ["T. Natarajan", "SRH", "Death Pacer", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        ["Bailapudi Yeswanth", "SRH", "Spin/All-Rounder", 0.0, 0.0, 0.5, 0.0, 1.0, 0.0],
    ]
    with open(DATA_DIR / "player_profiles.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def seed_bowling_splits() -> None:
    """
    3x3 phase-interaction matrices (Powerplay, Middle, Death) per team.
    Used in Feature 3 for determinant, inverse, and condition number fragility testing.
    """
    data = {
        "CSK": [[4.2, 0.8, 0.4], [0.7, 4.5, 0.9], [0.3, 0.8, 4.1]],
        "MI":  [[4.0, 0.9, 0.5], [0.8, 4.1, 1.0], [0.4, 0.9, 4.4]],
        "RCB": [[3.2, 1.1, 0.9], [1.0, 3.0, 1.2], [0.9, 1.1, 2.9]],
        "KKR": [[4.1, 0.7, 0.5], [0.6, 4.3, 0.8], [0.4, 0.7, 4.0]],
        "SRH": [[3.8, 0.9, 0.6], [0.8, 3.7, 1.0], [0.6, 0.9, 3.6]],
        "RR":  [[4.0, 0.8, 0.5], [0.7, 4.2, 0.8], [0.5, 0.8, 3.9]],
        "GT":  [[4.1, 0.8, 0.4], [0.7, 4.3, 0.7], [0.4, 0.7, 4.2]],
        "DC":  [[3.7, 0.9, 0.7], [0.8, 3.6, 0.9], [0.6, 0.9, 3.5]],
        "PBKS":[[3.5, 1.0, 0.8], [0.9, 3.4, 1.0], [0.7, 1.0, 3.3]],
        "LSG": [[3.9, 0.8, 0.5], [0.8, 4.0, 0.8], [0.5, 0.8, 3.8]],
    }
    with open(DATA_DIR / "bowling_splits.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def seed_transition_states() -> None:
    """
    3-state Markov/linear momentum transition matrix:
      [0] Attacking / High-Tempo
      [1] Balanced / Consolidating
      [2] Defensive / Collapse-Risk
    Column-stochastic-like base matrix, diagonalizable with distinct real eigenvalues.
    """
    data = {
        "states": ["Attacking", "Balanced", "Defensive"],
        "base_matrix": [
            [0.62, 0.28, 0.12],
            [0.26, 0.52, 0.30],
            [0.12, 0.20, 0.58],
        ],
        "state_run_rates": [11.2, 8.1, 5.4],
    }
    with open(DATA_DIR / "transition_states.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def seed_tier_anchors() -> None:
    """
    Default anchor values for Feature 5 (Theory of Equations: A.P., G.P., H.P., Vieta).
    """
    rows = [
        ["group_id", "label", "metric", "anchor_1", "anchor_2", "anchor_3"],
        ["death_bowlers_econ", "Death Bowlers Economy", "Economy (RPO)", 7.5, 9.0, 10.5],
        ["powerplay_sr", "Powerplay Openers Strike Rate", "Strike Rate", 125.0, 150.0, 180.0],
        ["auction_tiers", "Auction Price Tiers (Cr)", "Price (INR Cr)", 2.0, 6.0, 18.0],
        ["spin_econ_hp", "Middle-Overs Spin Economy", "Economy (RPO)", 6.0, 7.5, 10.0],
    ]
    with open(DATA_DIR / "tier_anchors.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def seed_venue_splits() -> None:
    """
    Home/Away Chase & Defend counts and win rates for Feature 6.
    """
    rows = [
        [
            "team", "home_chase_wins", "home_chase_total", "away_chase_wins", "away_chase_total",
            "home_defend_wins", "home_defend_total", "away_defend_wins", "away_defend_total",
            "home_chase_win_rate", "away_defend_win_rate", "par_target",
        ],
        ["CSK", 15, 22, 11, 20, 14, 21, 11, 20, 0.6818, 0.5500, 174],
        ["MI",  14, 22, 12, 21, 13, 22, 12, 21, 0.6364, 0.5714, 188],
        ["RCB", 13, 21, 10, 21, 11, 22,  9, 21, 0.6190, 0.4286, 196],
        ["KKR", 14, 21, 12, 20, 13, 21, 12, 20, 0.6667, 0.6000, 182],
        ["SRH", 13, 21, 10, 20, 11, 21, 10, 20, 0.6190, 0.5000, 186],
        ["RR",  12, 20, 11, 20, 12, 20, 11, 20, 0.6000, 0.5500, 178],
        ["GT",  13, 20, 12, 20, 13, 20, 12, 19, 0.6500, 0.6316, 180],
        ["DC",  11, 20,  9, 20, 10, 20, 10, 21, 0.5500, 0.4762, 184],
        ["PBKS",11, 20,  9, 20,  9, 20,  9, 20, 0.5500, 0.4500, 182],
        ["LSG", 12, 19, 10, 19, 12, 20, 11, 19, 0.6316, 0.5789, 170],
    ]
    with open(DATA_DIR / "venue_splits.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def seed_bowler_death_stats() -> None:
    """
    Deterministic baseline death-over (16-20) economy rates and pitch condition factors
    for Feature 5 (Bowler Death Economy Predictor).
    """
    data = {
        "bowlers": {
            "Jasprit Bumrah": {"team": "MI", "type": "Pace", "base_death_econ": 6.9},
            "Matheesha Pathirana": {"team": "MI", "type": "Pace", "base_death_econ": 7.6},
            "Arshdeep Singh": {"team": "MI", "type": "Pace", "base_death_econ": 8.3},
            "Avesh Khan": {"team": "CSK", "type": "Pace", "base_death_econ": 8.9},
            "Tushar Deshpande": {"team": "CSK", "type": "Pace", "base_death_econ": 9.1},
            "Noor Ahmad": {"team": "CSK", "type": "Spin", "base_death_econ": 7.8},
            "Mukesh Kumar": {"team": "DC", "type": "Pace", "base_death_econ": 8.8},
            "Sonny Baker": {"team": "DC", "type": "Pace", "base_death_econ": 8.6},
            "Rashid Khan": {"team": "GT", "type": "Spin", "base_death_econ": 7.3},
            "Kagiso Rabada": {"team": "GT", "type": "Pace", "base_death_econ": 8.4},
            "Harshal Patel": {"team": "GT", "type": "Pace", "base_death_econ": 8.7},
            "Mohammed Siraj": {"team": "GT", "type": "Pace", "base_death_econ": 9.0},
            "Sunil Narine": {"team": "KKR", "type": "Spin", "base_death_econ": 7.2},
            "Varun Chakaravarthy": {"team": "KKR", "type": "Spin", "base_death_econ": 7.9},
            "Mayank Yadav": {"team": "LSG", "type": "Pace", "base_death_econ": 8.1},
            "Kuldeep Yadav": {"team": "LSG", "type": "Spin", "base_death_econ": 7.7},
            "Trent Boult": {"team": "PBKS", "type": "Pace", "base_death_econ": 8.5},
            "Hardik Pandya": {"team": "PBKS", "type": "Pace", "base_death_econ": 9.2},
            "Jofra Archer": {"team": "RR", "type": "Pace", "base_death_econ": 8.2},
            "Mohammed Shami": {"team": "RR", "type": "Pace", "base_death_econ": 8.4},
            "Nahid Rana": {"team": "RR", "type": "Pace", "base_death_econ": 8.8},
            "Josh Hazlewood": {"team": "RCB", "type": "Pace", "base_death_econ": 7.8},
            "Bhuvneshwar Kumar": {"team": "RCB", "type": "Pace", "base_death_econ": 8.5},
            "Pat Cummins": {"team": "SRH", "type": "Pace", "base_death_econ": 8.6},
            "T. Natarajan": {"team": "SRH", "type": "Pace", "base_death_econ": 8.3},
        },
        "pitch_conditions": {
            "Dew": {"econ_delta": 0.95, "label": "Wet outfield / skiddy ball"},
            "Dry": {"econ_delta": -0.55, "label": "Grip & slower-ball assistance"},
            "Green": {"econ_delta": -0.35, "label": "Seam movement off the deck"},
            "Neutral": {"econ_delta": 0.00, "label": "Balanced true bounce"},
        },
    }
    with open(DATA_DIR / "bowler_death_stats.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def seed_era_meta() -> None:
    """
    IPL 2020-2027 cycle metadata: 17 Nov 2026 retentions, pre-auction trades,
    16 Dec 2026 Goa auction, and mentor/fringe notes.
    """
    data = {
        "era_cycle": "IPL 2020-2027",
        "active_season": "IPL 2027",
        "milestones": [
            "17 Nov 2026: Retentions & pre-auction trades",
            "16 Dec 2026: Goa Mega/Mini Auction",
        ],
        "mentor_notes": {
            "CSK": "MS Dhoni transitioned to mentor role (not in active XI).",
        },
        "fringe_status": "unverified_fringe",
    }
    with open(DATA_DIR / "ipl_2020_2027_era_meta.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def seed_ipl_2027_squads() -> None:
    """
    Generates backend/data/ipl_2027_squads.json with all 10 IPL 2027 franchises,
    player name, role (Bowler | Batter | All-Rounder | Wicket-Keeper),
    phase_tag (powerplay | middle | death | top_order | finisher), and impact_weight.
    """
    squads = {
        "CSK": [
            {"name": "Ruturaj Gaikwad", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.42},
            {"name": "Sanju Samson", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.38},
            {"name": "Shivam Dube", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.36},
            {"name": "Nitish Rana", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.30},
            {"name": "Kartik Sharma", "role": "Wicket-Keeper", "phase_tag": "finisher", "impact_weight": 0.28},
            {"name": "Samant Jakhar", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.26},
            {"name": "Noor Ahmad", "role": "Bowler", "phase_tag": "middle", "impact_weight": 0.39},
            {"name": "Avesh Khan", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.35},
            {"name": "Tushar Deshpande", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.32},
        ],
        "MI": [
            {"name": "Rohit Sharma", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.40},
            {"name": "Suryakumar Yadav", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.44},
            {"name": "Tilak Varma", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.35},
            {"name": "Mitchell Santner", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.34},
            {"name": "Jasprit Bumrah", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.48},
            {"name": "Arshdeep Singh", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.38},
            {"name": "Matheesha Pathirana", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.42},
        ],
        "DC": [
            {"name": "KL Rahul", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.40},
            {"name": "Rishabh Pant", "role": "Wicket-Keeper", "phase_tag": "middle", "impact_weight": 0.42},
            {"name": "Tristan Stubbs", "role": "Batter", "phase_tag": "finisher", "impact_weight": 0.36},
            {"name": "David Miller", "role": "Batter", "phase_tag": "finisher", "impact_weight": 0.35},
            {"name": "Axar Patel", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.39},
            {"name": "Mukesh Kumar", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.34},
            {"name": "Sonny Baker", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.33},
        ],
        "GT": [
            {"name": "Shubman Gill", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.42},
            {"name": "Jos Buttler", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.41},
            {"name": "Sai Sudharsan", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.36},
            {"name": "Rashid Khan", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.46},
            {"name": "Mohammed Siraj", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.35},
            {"name": "Kagiso Rabada", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.39},
            {"name": "Harshal Patel", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.34},
        ],
        "KKR": [
            {"name": "Finn Allen", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.36},
            {"name": "Sunil Narine", "role": "All-Rounder", "phase_tag": "powerplay", "impact_weight": 0.45},
            {"name": "Angkrish Raghuvanshi", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.32},
            {"name": "Cameron Green", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.38},
            {"name": "Ben Stokes", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.36},
            {"name": "Dan Lawrence", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.28},
            {"name": "Nehal Wadhera", "role": "Batter", "phase_tag": "finisher", "impact_weight": 0.31},
            {"name": "Rinku Singh", "role": "Batter", "phase_tag": "finisher", "impact_weight": 0.40},
            {"name": "Varun Chakaravarthy", "role": "Bowler", "phase_tag": "middle", "impact_weight": 0.41},
        ],
        "LSG": [
            {"name": "Aiden Markram", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.36},
            {"name": "Nicholas Pooran", "role": "Wicket-Keeper", "phase_tag": "finisher", "impact_weight": 0.44},
            {"name": "Sam Curran", "role": "All-Rounder", "phase_tag": "death", "impact_weight": 0.37},
            {"name": "Kuldeep Yadav", "role": "Bowler", "phase_tag": "middle", "impact_weight": 0.42},
            {"name": "Mayank Yadav", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.38},
            {"name": "Siddharth Joon", "role": "All-Rounder", "phase_tag": "finisher", "impact_weight": 0.31},
        ],
        "PBKS": [
            {"name": "Priyansh Arya", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.34},
            {"name": "Prabhsimran Singh", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.35},
            {"name": "Shreyas Iyer", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.41},
            {"name": "Hardik Pandya", "role": "All-Rounder", "phase_tag": "finisher", "impact_weight": 0.42},
            {"name": "Marcus Stoinis", "role": "All-Rounder", "phase_tag": "finisher", "impact_weight": 0.36},
            {"name": "Yuzvendra Chahal", "role": "Bowler", "phase_tag": "middle", "impact_weight": 0.40},
            {"name": "Trent Boult", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.39},
        ],
        "RR": [
            {"name": "Yashasvi Jaiswal", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.43},
            {"name": "Vaibhav Sooryavanshi", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.32},
            {"name": "Riyan Parag", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.38},
            {"name": "Ravindra Jadeja", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.39},
            {"name": "Jofra Archer", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.41},
            {"name": "Mohammed Shami", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.40},
            {"name": "Nahid Rana", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.34},
        ],
        "RCB": [
            {"name": "Virat Kohli", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.44},
            {"name": "Phil Salt", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.39},
            {"name": "Rajat Patidar", "role": "Batter", "phase_tag": "middle", "impact_weight": 0.38},
            {"name": "Jitesh Sharma", "role": "Wicket-Keeper", "phase_tag": "finisher", "impact_weight": 0.33},
            {"name": "Krunal Pandya", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.35},
            {"name": "Josh Hazlewood", "role": "Bowler", "phase_tag": "powerplay", "impact_weight": 0.42},
            {"name": "Bhuvneshwar Kumar", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.36},
        ],
        "SRH": [
            {"name": "Abhishek Sharma", "role": "Batter", "phase_tag": "top_order", "impact_weight": 0.42},
            {"name": "Ishan Kishan", "role": "Wicket-Keeper", "phase_tag": "top_order", "impact_weight": 0.38},
            {"name": "Heinrich Klaasen", "role": "Wicket-Keeper", "phase_tag": "middle", "impact_weight": 0.45},
            {"name": "Nitish Kumar Reddy", "role": "All-Rounder", "phase_tag": "middle", "impact_weight": 0.35},
            {"name": "Pat Cummins", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.41},
            {"name": "T. Natarajan", "role": "Bowler", "phase_tag": "death", "impact_weight": 0.38},
            {"name": "Bailapudi Yeswanth", "role": "All-Rounder", "phase_tag": "finisher", "impact_weight": 0.29},
        ],
    }
    with open(DATA_DIR / "ipl_2027_squads.json", "w", encoding="utf-8") as f:
        json.dump(squads, f, indent=2)


def main() -> None:
    ensure_data_dir()
    seed_matches()
    seed_phase_rates()
    seed_player_profiles()
    seed_bowling_splits()
    seed_transition_states()
    seed_tier_anchors()
    seed_venue_splits()
    seed_bowler_death_stats()
    seed_era_meta()
    seed_ipl_2027_squads()
    print(f"Seeded offline dataset files in {DATA_DIR}")


if __name__ == "__main__":
    main()
