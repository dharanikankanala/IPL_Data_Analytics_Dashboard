import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load datasets
matches = pd.read_csv("data/matches_cleaned.csv")
print("\nMATCHES DATASET COLUMNS:")
print(matches.columns.tolist())
# ==========================================
# VENUE NAME STANDARDIZATION
# ==========================================

matches["venue_clean"] = matches["venue"].astype(str).str.strip()


venue_mapping = {

    # Wankhede
    "Wankhede Stadium, Mumbai":
        "Wankhede Stadium",

    "Wankhede Stadium":
        "Wankhede Stadium",


    # Chinnaswamy
    "M.Chinnaswamy Stadium":
        "M Chinnaswamy Stadium",

    "M Chinnaswamy Stadium":
        "M Chinnaswamy Stadium",
    # Uppal
    "Rajiv Gandhi International Stadium":
        "Rajiv Gandhi International Stadium, Uppal",

    # Delhi
    "Feroz Shah Kotla":
        "Arun Jaitley Stadium",

    "Arun Jaitley Stadium":
        "Arun Jaitley Stadium",


    # Punjab
    "Punjab Cricket Association Stadium, Mohali":
        "Punjab Cricket Association Stadium, Mohali",

    "Punjab Cricket Association IS Bindra Stadium":
        "Punjab Cricket Association IS Bindra Stadium"
}


matches["venue_clean"] = (
    matches["venue_clean"]
    .replace(venue_mapping)
)


print("\nSTANDARDIZED VENUES:")

print(
    matches["venue_clean"]
    .value_counts()
    .head(15)
)
ball_by_ball = pd.read_csv("data/ball_by_ball_cleaned.csv")


# -----------------------------
# 1. Matches per season
# -----------------------------

matches_per_season = (
    matches.groupby("season_year")["Match_id"]
    .nunique()
    .reset_index(name="matches")
)

print("Matches per Season:")
print(matches_per_season)


# -----------------------------
# 2. Total runs per season
# -----------------------------

runs_per_season = (
    ball_by_ball.groupby("season")["total_runs"]
    .sum()
    .reset_index(name="total_runs")
)

print("\nTotal Runs per Season:")
print(runs_per_season)


# -----------------------------
# 3. Total wickets per season
# -----------------------------

wickets_per_season = (
    ball_by_ball[
        ball_by_ball["player_dismissed"].notna()
    ]
    .groupby("season")["player_dismissed"]
    .count()
    .reset_index(name="total_wickets")
)

print("\nTotal Wickets per Season:")
print(wickets_per_season)


# -----------------------------
# 4. Average runs per match
# -----------------------------

avg_runs = (
    runs_per_season
    .merge(matches_per_season,
           left_on="season",
           right_on="season_year")
)

avg_runs["average_runs_per_match"] = (
    avg_runs["total_runs"] / avg_runs["matches"]
)

print("\nAverage Runs per Match:")
print(
    avg_runs[
        ["season", "total_runs", "matches",
         "average_runs_per_match"]
    ]
)


# -----------------------------
# 5. Number of teams per season
# -----------------------------

teams_per_season = []

for season, group in matches.groupby("season_year"):

    teams = set(group["team1_clean"].dropna()) | \
            set(group["team2_clean"].dropna())

    teams_per_season.append({
        "season": season,
        "number_of_teams": len(teams)
    })

teams_per_season = pd.DataFrame(teams_per_season)

print("\nTeams per Season:")
print(teams_per_season)


# -----------------------------
# 6. Visualization
# -----------------------------

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=matches_per_season,
    x="season_year",
    y="matches",
    marker="o"
)

plt.title("IPL Matches Played per Season")
plt.xlabel("Season")
plt.ylabel("Number of Matches")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# -----------------------------
# 7. Total runs visualization
# -----------------------------

plt.figure(figsize=(12, 6))

sns.barplot(
    data=runs_per_season,
    x="season",
    y="total_runs"
)

plt.title("Total Runs Scored per IPL Season")
plt.xlabel("Season")
plt.ylabel("Total Runs")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()



# ==========================================
# STAGE 3.2 - TEAM PERFORMANCE ANALYSIS
# ==========================================

# Team 1 and Team 2 are the teams that played
# winner is the team that won the match

# -----------------------------
# 1. Matches played by each team
# -----------------------------

team1 = matches[["team1_clean"]].rename(
    columns={"team1_clean": "team"}
)

team2 = matches[["team2_clean"]].rename(
    columns={"team2_clean": "team"}
)

all_teams = pd.concat([team1, team2])

matches_played = (
    all_teams["team"]
    .value_counts()
    .reset_index()
)

matches_played.columns = ["team", "matches_played"]

print("\nMatches Played:")
print(matches_played)


# -----------------------------
# 2. Matches won by each team
# -----------------------------

wins = (
    matches["winner"]
    .value_counts()
    .reset_index()
)

wins.columns = ["team", "wins"]

print("\nWins:")
print(wins)


# -----------------------------
# 3. Combine matches and wins
# -----------------------------

team_stats = matches_played.merge(
    wins,
    on="team",
    how="left"
)

# Teams with no wins
team_stats["wins"] = team_stats["wins"].fillna(0)

# -----------------------------
# 4. Calculate losses
# -----------------------------

team_stats["losses"] = (
    team_stats["matches_played"]
    - team_stats["wins"]
)

# -----------------------------
# 5. Calculate win percentage
# -----------------------------

team_stats["win_percentage"] = (
    team_stats["wins"]
    / team_stats["matches_played"]
    * 100
)

# -----------------------------
# 6. Sort by wins
# -----------------------------

team_stats = team_stats.sort_values(
    by="wins",
    ascending=False
)

print("\nTEAM PERFORMANCE:")
print(team_stats)


# -----------------------------
# 7. Top teams by wins
# -----------------------------

plt.figure(figsize=(12, 6))

sns.barplot(
    data=team_stats,
    x="wins",
    y="team"
)

plt.title("IPL Teams - Total Wins")
plt.xlabel("Number of Wins")
plt.ylabel("Team")

plt.tight_layout()
plt.show()


# -----------------------------
# 8. Win percentage
# -----------------------------

win_percentage = team_stats.sort_values(
    "win_percentage",
    ascending=False
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=win_percentage,
    x="win_percentage",
    y="team"
)

plt.title("IPL Teams - Win Percentage")
plt.xlabel("Win Percentage")
plt.ylabel("Team")

plt.tight_layout()
plt.show()

# ==========================================
# STAGE 3.3 - PLAYER BATTING ANALYSIS
# ==========================================

# -----------------------------
# 1. Total runs by each player
# -----------------------------

player_runs = (
    ball_by_ball
    .groupby("Batsman")["batsman_runs"]
    .sum()
    .reset_index()
)

player_runs.columns = ["player", "runs"]

player_runs = player_runs.sort_values(
    by="runs",
    ascending=False
)

print("\nTOP 10 RUN SCORERS:")
print(player_runs.head(10))


# -----------------------------
# 2. Top 10 run scorers graph
# -----------------------------

top_10_runs = player_runs.head(10)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=top_10_runs,
    x="runs",
    y="player"
)

# ==========================================
# BALLS FACED - CORRECT CALCULATION
# ==========================================

# A wide delivery is NOT counted as a legal ball faced.
# Therefore, only deliveries with wide_runs = 0
# are counted.

legal_deliveries = ball_by_ball[
    ball_by_ball["wide_runs"] == 0
]

balls_faced = (
    legal_deliveries
    .groupby("Batsman")
    .size()
    .reset_index(name="balls_faced")
)

balls_faced.columns = ["player", "balls_faced"]


# ------------------------------------------
# Combine runs + balls faced
# ------------------------------------------

batting_stats = player_runs.merge(
    balls_faced,
    on="player",
    how="left"
)


# ------------------------------------------
# Calculate strike rate
# ------------------------------------------

batting_stats["strike_rate"] = (
    batting_stats["runs"]
    / batting_stats["balls_faced"]
    * 100
)


# ------------------------------------------
# Minimum 100 balls faced
# ------------------------------------------

qualified_batsmen = batting_stats[
    batting_stats["balls_faced"] >= 100
].copy()


qualified_batsmen = qualified_batsmen.sort_values(
    by="strike_rate",
    ascending=False
)


print("\nTOP 10 BATSMEN BY STRIKE RATE:")

print(
    qualified_batsmen[
        [
            "player",
            "runs",
            "balls_faced",
            "strike_rate"
        ]
    ].head(10)
)


# ==========================================
# BOUNDARY ANALYSIS
# ==========================================

# -----------------------------
# 7. Count fours
# -----------------------------

fours = (
    ball_by_ball[
        ball_by_ball["batsman_runs"] == 4
    ]
    .groupby("Batsman")
    .size()
    .reset_index(name="fours")
)

fours.columns = ["player", "fours"]


# -----------------------------
# 8. Count sixes
# -----------------------------

sixes = (
    ball_by_ball[
        ball_by_ball["batsman_runs"] == 6
    ]
    .groupby("Batsman")
    .size()
    .reset_index(name="sixes")
)

sixes.columns = ["player", "sixes"]


# -----------------------------
# 9. Combine statistics
# -----------------------------

batting_stats = (
    batting_stats
    .merge(fours, on="player", how="left")
    .merge(sixes, on="player", how="left")
)

batting_stats["fours"] = batting_stats["fours"].fillna(0)
batting_stats["sixes"] = batting_stats["sixes"].fillna(0)


# -----------------------------
# 10. Total boundaries
# -----------------------------

batting_stats["total_boundaries"] = (
    batting_stats["fours"]
    + batting_stats["sixes"]
)


# -----------------------------
# 11. Top boundary hitters
# -----------------------------

boundary_stats = batting_stats.sort_values(
    by="total_boundaries",
    ascending=False
)

print("\nTOP 10 BOUNDARY HITTERS:")

print(
    boundary_stats[
        [
            "player",
            "fours",
            "sixes",
            "total_boundaries"
        ]
    ].head(10)
)

plt.title("Top 10 IPL Run Scorers")
plt.xlabel("Total Runs")
plt.ylabel("Player")

plt.tight_layout()
plt.show()


# ==========================================
# STAGE 3.4 - BOWLING ANALYSIS
# ==========================================

# ------------------------------------------
# 1. Count wickets taken by each bowler
# ------------------------------------------

# ==========================================
# CORRECT WICKET CALCULATION
# ==========================================

#Remove leading/trailing spaces from dismissal columns
ball_by_ball["dismissal_kind_clean"] = (
    ball_by_ball["dismissal_kind"]
    .astype(str)
    .str.strip()
)

ball_by_ball["player_dismissed_clean"] = (
    ball_by_ball["player_dismissed"]
    .astype(str)
    .str.strip()
)


# ------------------------------------------
# Only actual dismissals
# ------------------------------------------

dismissals = ball_by_ball[
    (ball_by_ball["player_dismissed_clean"] != "") &
    (ball_by_ball["dismissal_kind_clean"] != "")
].copy()


# ------------------------------------------
# Dismissals NOT credited to bowler
# ------------------------------------------

non_bowler_dismissals = [
    "run out",
    "retired hurt",
    "retired out",
    "obstructing the field"
]


# ------------------------------------------
# Wickets credited to bowler
# ------------------------------------------

bowler_wickets = dismissals[
    ~dismissals["dismissal_kind_clean"].isin(
        non_bowler_dismissals
    )
]


# ------------------------------------------
# Count wickets by bowler
# ------------------------------------------

wicket_stats = (
    bowler_wickets
    .groupby("Bowler")
    .size()
    .reset_index(name="wickets")
)


wicket_stats.columns = [
    "player",
    "wickets"
]


wicket_stats = wicket_stats.sort_values(
    by="wickets",
    ascending=False
)


print("\nTOP 10 WICKET TAKERS:")

print(
    wicket_stats.head(10)
)
# ==========================================
# COMPLETE BOWLING STATISTICS
# ==========================================

# ------------------------------------------
# Runs conceded
# ------------------------------------------

ball_by_ball["bowler_runs"] = (
    ball_by_ball["total_runs"]
    - ball_by_ball["bye_runs"]
    - ball_by_ball["legbye_runs"]
    - ball_by_ball["penalty_runs"]
)


runs_conceded = (
    ball_by_ball
    .groupby("Bowler")["bowler_runs"]
    .sum()
    .reset_index()
)

runs_conceded.columns = [
    "player",
    "runs_conceded"
]


# ------------------------------------------
# Legal balls
# ------------------------------------------

legal_balls = ball_by_ball[
    (ball_by_ball["wide_runs"] == 0) &
    (ball_by_ball["no_ball_runs"] == 0)
]


balls_bowled = (
    legal_balls
    .groupby("Bowler")
    .size()
    .reset_index(name="balls_bowled")
)

balls_bowled.columns = [
    "player",
    "balls_bowled"
]


# ------------------------------------------
# Combine everything
# ------------------------------------------

bowling_stats = (
    wicket_stats
    .merge(
        runs_conceded,
        on="player",
        how="left"
    )
    .merge(
        balls_bowled,
        on="player",
        how="left"
    )
)


# Fill missing values
bowling_stats["runs_conceded"] = (
    bowling_stats["runs_conceded"]
    .fillna(0)
)

bowling_stats["balls_bowled"] = (
    bowling_stats["balls_bowled"]
    .fillna(0)
)


# ------------------------------------------
# Economy Rate
# ------------------------------------------

bowling_stats["economy"] = (
    bowling_stats["runs_conceded"]
    / bowling_stats["balls_bowled"]
    * 6
)


# ------------------------------------------
# Bowling Average
# ------------------------------------------

bowling_stats["bowling_average"] = (
    bowling_stats["runs_conceded"]
    / bowling_stats["wickets"]
)


 # ------------------------------------------
   # Bowling avarage
#-----------------------------------------
bowling_stats["bowling_average"] = (
    bowling_stats["runs_conceded"]
    / bowling_stats["wickets"]
)


# ------------------------------------------
# Bowling Strike Rate
# ------------------------------------------

bowling_stats["bowling_strike_rate"] = (
    bowling_stats["balls_bowled"]
    / bowling_stats["wickets"]
)    
 


#remove infinity

bowling_stats = bowling_stats.replace(
    [float("inf"), -float("inf")],
    0
)


# ------------------------------------------
# Display
# ------------------------------------------

print("\nCOMPLETE BOWLING STATISTICS:")

print(
    bowling_stats
    .sort_values(
        by="wickets",
        ascending=False
    )
    .head(15)
)
qualified_bowlers = bowling_stats[
    bowling_stats["balls_bowled"] >= 300
].copy()


best_economy = qualified_bowlers.sort_values(
    by="economy",
    ascending=True
)

print("\nTOP 10 BOWLERS BY ECONOMY:")

print(
    best_economy[
        [
            "player",
            "balls_bowled",
            "runs_conceded",
            "wickets",
            "economy"
        ]
    ].head(10)
)
best_bowling_sr = (
    qualified_bowlers[
        qualified_bowlers["wickets"] > 0
    ]
    .sort_values(
        by="bowling_strike_rate",
        ascending=True
    )
)

print("\nTOP 10 BOWLERS BY BOWLING STRIKE RATE:")

print(
    best_bowling_sr[
        [
            "player",
            "wickets",
            "balls_bowled",
            "bowling_strike_rate",
            "economy"
        ]
    ].head(10)
)
# # ==========================================
# # STAGE 3.5 - TOSS ANALYSIS
# # ==========================================

# # ------------------------------------------
# # 1. Check toss information
# # ------------------------------------------

print("\nTOSS INFORMATION:")

print(
    matches[
        [
            "toss_win_clean",
            "toss_decision",
            "winner_clean"
        ]
    ].head()
)


# ------------------------------------------
# 2. Did toss winner also win the match?
# ------------------------------------------

matches["toss_match_result"] = (
    matches["toss_win_clean"]
    == matches["winner_clean"]
)


print("\nTOSS WINNER vs MATCH WINNER:")

print(
    matches[
        [
            "toss_win_clean",
            "winner_clean",
            "toss_match_result"
        ]
    ].head(10)
)

# ------------------------------------------
# 3. Toss winner success percentage
# ------------------------------------------

toss_winner_success = (
    matches["toss_match_result"].mean()
    * 100
)

print(
    f"\nToss Winner Match Win Percentage: "
    f"{toss_winner_success:.2f}%"
)

# ------------------------------------------
# 4. Toss result count
# ------------------------------------------

toss_result = (
    matches["toss_match_result"]
    .value_counts()
    .reset_index()
)

toss_result.columns = [
    "toss_winner_won_match",
    "matches"
]

print("\nTOSS RESULT:")
print(toss_result)

# ------------------------------------------
# 5. Toss decisions
# ------------------------------------------

toss_decisions = (
    matches["toss_decision"]
    .value_counts()
    .reset_index()
)

toss_decisions.columns = [
    "decision",
    "matches"
]

print("\nTOSS DECISIONS:")
print(toss_decisions)
#visualization
plt.figure(figsize=(8, 5))

sns.barplot(
    data=toss_decisions,
    x="decision",
    y="matches"
)

plt.title("IPL Toss Decisions")
plt.xlabel("Toss Decision")
plt.ylabel("Number of Matches")

plt.tight_layout()
plt.show()
# ------------------------------------------
# 6. Toss decision success
# ------------------------------------------

toss_decision_success = (
    matches
    .groupby("toss_decision")["toss_match_result"]
    .agg(
        matches="count",
        toss_wins="sum"
    )
    .reset_index()
)


toss_decision_success["success_percentage"] = (
     toss_decision_success["toss_wins"]
    / toss_decision_success["matches"]
    * 100
)


print("\nTOSS DECISION SUCCESS:")

print(toss_decision_success)
#visualization
plt.figure(figsize=(8, 5))

sns.barplot(
    data=toss_decision_success,
    x="toss_decision",
    y="success_percentage"
)

plt.title("Match Win Percentage by Toss Decision")
plt.xlabel("Toss Decision")
plt.ylabel("Match Win Percentage (%)")

plt.tight_layout()
plt.show()
# ------------------------------------------
# 7. Toss success by season
# ------------------------------------------

season_toss = (
    matches
    .groupby("season_year")["toss_match_result"]
    .mean()
    .reset_index()
)


season_toss["toss_win_percentage"] = (
    season_toss["toss_match_result"]
    * 100
)


print("\nTOSS SUCCESS BY SEASON:")

print(
    season_toss[
        [
            "season_year",
            "toss_win_percentage"
        ]
    ]
)
#visualization
plt.figure(figsize=(12, 6))

sns.lineplot(
    data=season_toss,
    x="season_year",
    y="toss_win_percentage",
    marker="o"
)

plt.axhline(
    50,
    linestyle="--"
)

plt.title(
    "Toss Winner Match-Win Percentage by Season"
)

plt.xlabel("Season")
plt.ylabel("Win Percentage (%)")

plt.tight_layout()
plt.show()
# ==========================================
# STAGE 3.6 - VENUE ANALYSIS
# ==========================================

# ------------------------------------------
# 1. Matches played at each venue
# ------------------------------------------

venue_matches = (
    matches["venue"]
    .value_counts()
    .reset_index()
)

venue_matches.columns = [
    "venue",
    "matches"
]

print("\nTOP 15 MOST USED VENUES:")

print(
    venue_matches.head(15)
)
#visualization
plt.figure(figsize=(12, 7))

top_venues = venue_matches.head(15)

sns.barplot(
    data=top_venues,
    x="matches",
    y="venue"
)

plt.title("Top 15 IPL Venues by Number of Matches")
plt.xlabel("Number of Matches")
plt.ylabel("Venue")

plt.tight_layout()
plt.show()
# ------------------------------------------
# 2. Total runs in each match
# ------------------------------------------

match_runs = (
    ball_by_ball
    .groupby("Match_id")["total_runs"]
    .sum()
    .reset_index()
)

match_runs.columns = [
    "Match_id",
    "match_runs"
]


# ------------------------------------------
# 3. Add venue information
# ------------------------------------------

venue_runs = matches[
    ["Match_id", "venue"]
].merge(
    match_runs,
    on="Match_id",
    how="left"
)


# ------------------------------------------
# 4. Average runs by venue
# ------------------------------------------

average_venue_runs = (
    venue_runs
    .groupby("venue")
    .agg(
        matches=("Match_id", "count"),
        average_runs=("match_runs", "mean")
    )
    .reset_index()
)


# Require at least 10 matches
qualified_venues = average_venue_runs[
    average_venue_runs["matches"] >= 10
].copy()


qualified_venues = qualified_venues.sort_values(
    by="average_runs",
    ascending=False
)


print("\nHIGHEST SCORING VENUES:")

print(
    qualified_venues.head(15)
)
#highest scoring venues
plt.figure(figsize=(12, 7))

top_scoring_venues = qualified_venues.head(10)

sns.barplot(
    data=top_scoring_venues,
    x="average_runs",
    y="venue"
)

plt.title("Highest Scoring IPL Venues")
plt.xlabel("Average Total Runs per Match")
plt.ylabel("Venue")

plt.tight_layout()
plt.show()
# ------------------------------------------
# 5. Matches won at each venue
# ------------------------------------------

venue_wins = (
    matches
    .groupby("venue")["winner_clean"]
    .count()
    .reset_index()
)

venue_wins.columns = [
    "venue",
    "matches_with_winner"
]

venue_wins = venue_wins.sort_values(
    by="matches_with_winner",
    ascending=False
)

print("\nVENUES WITH MOST COMPLETED MATCHES:")

print(
    venue_wins.head(15)
)

# ------------------------------------------
# 6. Complete venue statistics
# ------------------------------------------

venue_stats = (
    average_venue_runs
    .merge(
        venue_matches,
        on="venue",
        how="left"
    )
)


venue_stats = venue_stats[
    venue_stats["matches_x"] >= 10
].copy()


venue_stats = venue_stats[
    [
        "venue",
        "matches_x",
        "average_runs"
    ]
]


venue_stats.columns = [
    "venue",
    "matches",
    "average_runs"
]


venue_stats = venue_stats.sort_values(
    by="average_runs",
    ascending=False
)


print("\nVENUE SUMMARY:")

print(
    venue_stats.head(15)
)
# ==========================================
# STAGE 3.7 - BATTING FIRST VS CHASING
# ==========================================

# ------------------------------------------
# 1. Get teams batting in each innings
# ------------------------------------------

innings_teams = (
    ball_by_ball
    .groupby(["Match_id", "Inning"])["Batting_team_clean"]
    .first()
    .reset_index()
)

print("\nINNINGS TEAMS:")
print(innings_teams.head(10))
# ------------------------------------------
# 2. First innings team
# ------------------------------------------

first_innings = innings_teams[
    innings_teams["Inning"] == 1
][
    ["Match_id", "Batting_team_clean"]
].copy()

first_innings.columns = [
    "Match_id",
    "batting_first_team"
]


# ------------------------------------------
# 3. Second innings team
# ------------------------------------------

second_innings = innings_teams[
    innings_teams["Inning"] == 2
][
    ["Match_id", "Batting_team_clean"]
].copy()

second_innings.columns = [
    "Match_id",
    "chasing_team"
]


# ------------------------------------------
# 4. Combine
# ------------------------------------------

batting_order = first_innings.merge(
    second_innings,
    on="Match_id",
    how="left"
)


print("\nBATTING ORDER:")
print(batting_order.head(10))
# ------------------------------------------
# 5. Add match winner
# ------------------------------------------

match_results = matches[
    [
        "Match_id",
        "season_year",
        "winner_clean"
    ]
].copy()


batting_analysis = batting_order.merge(
    match_results,
    on="Match_id",
    how="left"
)


print("\nBATTING ORDER + RESULT:")
print(batting_analysis.head(10))
# ------------------------------------------
# 6. Determine win type
# ------------------------------------------

batting_analysis["win_type"] = (
    batting_analysis["winner_clean"]
    == batting_analysis["batting_first_team"]
).map({
    True: "Batting First",
    False: "Chasing"
})


print("\nBATTING FIRST vs CHASING:")

print(
    batting_analysis["win_type"]
    .value_counts()
)
# ------------------------------------------
# 7. Win percentage
# ------------------------------------------

batting_result = (
    batting_analysis["win_type"]
    .value_counts()
    .reset_index()
)

batting_result.columns = [
    "result",
    "matches_won"
]


total_matches = batting_result["matches_won"].sum()

batting_result["win_percentage"] = (
    batting_result["matches_won"]
    / total_matches
    * 100
)


print("\nBATTING FIRST vs CHASING RESULTS:")

print(batting_result)
# ------------------------------------------
# 8. Visualization
# ------------------------------------------

plt.figure(figsize=(8, 5))

sns.barplot(
    data=batting_result,
    x="result",
    y="win_percentage"
)

plt.title("Batting First vs Chasing - Match Win Percentage")
plt.xlabel("Winning Method")
plt.ylabel("Win Percentage (%)")

plt.tight_layout()
plt.show()
# ------------------------------------------
# 9. Season-wise analysis
# ------------------------------------------

season_batting = (
    batting_analysis
    .groupby(
        ["season_year", "win_type"]
    )
    .size()
    .reset_index(name="wins")
)


season_totals = (
    batting_analysis
    .groupby("season_year")
    .size()
    .reset_index(name="total_matches")
)


season_batting = season_batting.merge(
    season_totals,
    on="season_year"
)


season_batting["win_percentage"] = (
    season_batting["wins"]
    / season_batting["total_matches"]
    * 100
)


print("\nSEASON-WISE BATTING VS CHASING:")

print(season_batting)
#visualization
plt.figure(figsize=(13, 6))

sns.lineplot(
    data=season_batting,
    x="season_year",
    y="win_percentage",
    hue="win_type",
    marker="o"
)

plt.title(
    "Batting First vs Chasing - Season-wise Win Percentage"
)

plt.xlabel("Season")
plt.ylabel("Win Percentage (%)")

plt.tight_layout()
plt.show()
# ==========================================
# STAGE 3.8 - FINAL EDA & DASHBOARD KPIs
# ==========================================

print("\n" + "=" * 60)
print("              IPL FINAL EDA SUMMARY")
print("=" * 60)


# ------------------------------------------
# 1. Total matches
# ------------------------------------------

total_matches = matches["Match_id"].nunique()


# ------------------------------------------
# 2. Total seasons
# ------------------------------------------

total_seasons = matches["season_year"].nunique()


# ------------------------------------------
# 3. Total teams
# ------------------------------------------

teams = set(
    matches["team1_clean"].dropna()
).union(
    set(matches["team2_clean"].dropna())
)

total_teams = len(teams)


# ------------------------------------------
# 4. Total runs
# ------------------------------------------

total_runs = ball_by_ball["total_runs"].sum()


# ------------------------------------------
# 5. Total wickets
# ------------------------------------------

total_wickets = wicket_stats["wickets"].sum()


# ------------------------------------------
# 6. Total venues
# ------------------------------------------

total_venues = matches["venue_clean"].nunique()


# ------------------------------------------
# 7. Average runs per match
# ------------------------------------------

average_runs_per_match = (
    total_runs / total_matches
)


# ------------------------------------------
# Display KPIs
# ------------------------------------------

print(f"\nTotal Matches        : {total_matches}")
print(f"Total Seasons        : {total_seasons}")
print(f"Total Teams          : {total_teams}")
print(f"Total Runs           : {total_runs:,}")
print(f"Total Wickets        : {total_wickets:,}")
print(f"Total Venues         : {total_venues}")
print(
    f"Average Runs/Match   : "
    f"{average_runs_per_match:.2f}"
)
# ==========================================
# PLAYER KPIs
# ==========================================

# ------------------------------------------
# Highest run scorer
# ------------------------------------------

top_run_scorer = (
    player_runs
    .sort_values("runs", ascending=False)
    .iloc[0]
)


# ------------------------------------------
# Most sixes
# ------------------------------------------

top_sixes = (
    batting_stats
    .sort_values("sixes", ascending=False)
    .iloc[0]
)


# ------------------------------------------
# Most fours
# ------------------------------------------

top_fours = (
    batting_stats
    .sort_values("fours", ascending=False)
    .iloc[0]
)


# ------------------------------------------
# Top wicket taker
# ------------------------------------------

top_wicket_taker = (
    wicket_stats
    .sort_values("wickets", ascending=False)
    .iloc[0]
)


print("\n" + "=" * 60)
print("                 PLAYER RECORDS")
print("=" * 60)

print(
    f"\nTop Run Scorer : "
    f"{top_run_scorer['player']} "
    f"({top_run_scorer['runs']:,} runs)"
)

print(
    f"Most Sixes     : "
    f"{top_sixes['player']} "
    f"({int(top_sixes['sixes'])} sixes)"
)

print(
    f"Most Fours     : "
    f"{top_fours['player']} "
    f"({int(top_fours['fours'])} fours)"
)

print(
    f"Top Wicket Taker : "
    f"{top_wicket_taker['player']} "
    f"({int(top_wicket_taker['wickets'])} wickets)"
)
# ==========================================
# MATCH INSIGHTS
# ==========================================

# ------------------------------------------
# Toss advantage
# ------------------------------------------

toss_advantage = (
    matches["toss_match_result"].mean() * 100
)


# ------------------------------------------
# Chasing advantage
# ------------------------------------------

chasing_wins = (
    (batting_analysis["win_type"] == "Chasing")
    .sum()
)

batting_first_wins = (
    (batting_analysis["win_type"] == "Batting First")
    .sum()
)

chasing_percentage = (
    chasing_wins
    / (
        chasing_wins
        + batting_first_wins
    )
    * 100
)


# ------------------------------------------
# Most common toss decision
# ------------------------------------------

most_common_decision = (
    matches["toss_decision"]
    .value_counts()
    .idxmax()
)


print("\n" + "=" * 60)
print("                 MATCH INSIGHTS")
print("=" * 60)

print(
    f"\nToss Winner → Match Winner : "
    f"{toss_advantage:.2f}%"
)

print(
    f"Chasing Win Percentage     : "
    f"{chasing_percentage:.2f}%"
)

print(
    f"Most Common Toss Decision  : "
    f"{most_common_decision}"
)
# ==========================================
# FINAL KPI DATAFRAME
# ==========================================

dashboard_kpis = pd.DataFrame({
    "KPI": [
        "Total Matches",
        "Total Seasons",
        "Total Teams",
        "Total Runs",
        "Total Wickets",
        "Total Venues",
        "Average Runs per Match",
        "Toss Winner Match Win %",
        "Chasing Win %"
    ],

    "Value": [
        total_matches,
        total_seasons,
        total_teams,
        total_runs,
        total_wickets,
        total_venues,
        round(average_runs_per_match, 2),
        round(toss_advantage, 2),
        round(chasing_percentage, 2)
    ]
})


print("\n" + "=" * 60)
print("             DASHBOARD KPI TABLE")
print("=" * 60)

print(dashboard_kpis)