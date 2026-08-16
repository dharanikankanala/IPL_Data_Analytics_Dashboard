import streamlit as st
import pandas as pd
import plotly.express as px

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="IPL Data Analytics Dashboard",
    page_icon="🏏",
    layout="wide"
)
st.markdown(
    """
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1 {
        font-weight: 700;
    }

    h2, h3 {
        font-weight: 600;
    }

    [data-testid="stMetric"] {
        border: 1px solid rgba(128, 128, 128, 0.25);
        padding: 15px;
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    matches = pd.read_csv(
        "data/matches_cleaned.csv"
    )

    ball_by_ball = pd.read_csv(
        "data/ball_by_ball_cleaned.csv"
    )

    # ==========================================
    # STANDARDIZE VENUE NAMES
    # ==========================================

    matches["venue_clean"] = (
        matches["venue"]
        .astype(str)
        .str.strip()
    )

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

        # Delhi
        "Feroz Shah Kotla":
            "Arun Jaitley Stadium",

        "Arun Jaitley Stadium":
            "Arun Jaitley Stadium",

        # Rajiv Gandhi
        "Rajiv Gandhi International Stadium":
            "Rajiv Gandhi International Stadium, Uppal",

        "Rajiv Gandhi International Stadium, Uppal":
            "Rajiv Gandhi International Stadium, Uppal"
          
    }

    matches["venue_clean"] = (
        matches["venue_clean"]
        .replace(venue_mapping)
    )

    return matches, ball_by_ball


matches, ball_by_ball = load_data()

# ==================================================
# DASHBOARD NAVIGATION
# ==================================================

st.sidebar.markdown("---")

st.sidebar.header("📌 Dashboard Pages")

page = st.sidebar.radio(
    "Go to",
    [
        "🏠 Overview",
        "🏆 Teams",
        "🏏 Batting",
        "🎯 Bowling",
        "🪙 Toss",
        "🏟️ Venues"
    ]
)


# ==================================================
# TITLE
# ==================================================

# ==================================================
# DASHBOARD HEADER
# ==================================================

st.title("🏏 IPL Data Analytics Dashboard")

st.markdown(
    """
    **Interactive IPL performance analytics**

    Explore teams, players, batting, bowling, toss and venue statistics.
    """
)

st.markdown("---")


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.header("🔎 Dashboard Filters")


# ------------------------------------------
# Season filter
# ------------------------------------------

seasons = sorted(
    matches["season_year"].dropna().unique()
)

selected_season = st.sidebar.selectbox(
    "Select Season",
    ["All"] + list(seasons)
)


# ------------------------------------------
# Team filter
# ------------------------------------------

teams = sorted(
    set(matches["team1_clean"].dropna())
    .union(
        set(matches["team2_clean"].dropna())
    )
)

selected_team = st.sidebar.selectbox(
    "Select Team",
    ["All"] + teams
)


# ------------------------------------------
# Venue filter
# ------------------------------------------

venues = sorted(
    matches["venue_clean"].dropna().unique()
)

selected_venue = st.sidebar.selectbox(
    "Select Venue",
    ["All"] + venues
)


# ==================================================
# APPLY FILTERS
# ==================================================

filtered_matches = matches.copy()


# ------------------------------------------
# Season
# ------------------------------------------

if selected_season != "All":

    filtered_matches = filtered_matches[
        filtered_matches["season_year"]
        == selected_season
    ]


# ------------------------------------------
# Team
# ------------------------------------------

if selected_team != "All":

    filtered_matches = filtered_matches[
        (
            filtered_matches["team1_clean"]
            == selected_team
        )
        |
        (
            filtered_matches["team2_clean"]
            == selected_team
        )
    ]


# ------------------------------------------
# Venue
# ------------------------------------------

if selected_venue != "All":

    filtered_matches = filtered_matches[
        filtered_matches["venue_clean"]
        == selected_venue
    ]
# ==================================================
# FILTERED BALL-BY-BALL DATA
# Available to all dashboard pages
# ==================================================

overview_balls = ball_by_ball[
    ball_by_ball["Match_id"].isin(
        filtered_matches["Match_id"]
    )
].copy()


# ==================================================
# KPI CALCULATIONS
# ==================================================

total_matches = (
    filtered_matches["Match_id"]
    .nunique()
)


# Get Match IDs after filtering

filtered_match_ids = (
    filtered_matches["Match_id"]
    .unique()
)


filtered_balls = ball_by_ball[
    ball_by_ball["Match_id"]
    .isin(filtered_match_ids)
]


total_runs = (
    filtered_balls["total_runs"]
    .sum()
)


# ------------------------------------------
# Wickets
# ------------------------------------------

dismissals = filtered_balls[
    filtered_balls["player_dismissed"]
    .astype(str)
    .str.strip()
    != ""
]

total_wickets = len(dismissals)


# ------------------------------------------
# Average runs
# ------------------------------------------

if total_matches > 0:

    average_runs = (
        total_runs / total_matches
    )

else:

    average_runs = 0


# ==================================================
# OVERVIEW KPI CALCULATIONS
# ==================================================

total_matches = filtered_matches["Match_id"].nunique()

total_seasons = filtered_matches["season_year"].nunique()

total_teams = pd.unique(
    pd.concat([
        filtered_matches["team1_clean"],
        filtered_matches["team2_clean"]
    ])
).size

total_runs = overview_balls["total_runs"].sum()

total_wickets = overview_balls["player_dismissed"].notna().sum()

total_venues = filtered_matches["venue_clean"].nunique()

avg_runs = (
    total_runs / total_matches
    if total_matches > 0
    else 0
)

toss_data = filtered_matches[
    filtered_matches["toss_win_clean"].notna() &
    filtered_matches["winner_clean"].notna()
].copy()

toss_win_percentage = (
    (
        toss_data["toss_win_clean"]
        == toss_data["winner_clean"]
    ).mean() * 100
    if len(toss_data) > 0
    else 0
)


# ==================================================
# KPI CARDS
# ==================================================


# ==================================================
# FILTER STATUS
# ==================================================

st.markdown("---")


# ==================================================
# STAGE 4.6 - IPL OVERVIEW
# ==================================================
if page == "🏠 Overview":
    st.markdown("---")
    st.header("📊 IPL Overview")
    st.caption(
        "Explore overall IPL performance across seasons, teams and matches."
    )
    # ==================================================
    # OVERVIEW KPI CARDS
    # ==================================================

    st.markdown("### 📊 Key Performance Indicators")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "🏏 Total Matches",
            f"{total_matches:,}"
        )

    with col2:
        st.metric(
            "📅 Total Seasons",
            total_seasons
        )

    with col3:
        st.metric(
            "🏃 Total Runs",
            f"{total_runs:,}"
        )

    with col4:
        st.metric(
            "🎯 Total Wickets",
            f"{total_wickets:,}"
        )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "🏆 Total Teams",
            total_teams
        )

    with col2:
        st.metric(
            "🏟️ Total Venues",
            total_venues
        )

    with col3:
        st.metric(
            "📊 Avg Runs / Match",
            f"{avg_runs:.2f}"
        )

    with col4:
        st.metric(
            "🪙 Toss Win %",
            f"{toss_win_percentage:.2f}%"
        )

    st.markdown("---")

    st.info(
        f"""
        **Current Filters**

        Season: **{selected_season}**  
        Team: **{selected_team}**  
        Venue: **{selected_venue}**
        """
    )


# ==================================================
# GET FILTERED BALL-BY-BALL DATA
# ==================================================

    overview_match_ids = (
        filtered_matches["Match_id"]
        .unique()
    )
    


# ==================================================
# ADD SEASON TO BALL-BY-BALL DATA
# ==================================================

    overview_balls = overview_balls.merge(
        filtered_matches[
            ["Match_id", "season_year"]
        ],
        on="Match_id",
        how="left"
    )


# ==================================================
# CREATE TWO COLUMNS
# ==================================================

    col1, col2 = st.columns(2)
    

    

# ==================================================
# CHART 1 - MATCHES BY SEASON
# ==================================================

    with col1:
        st.subheader("🏏 Matches by Season")
        season_matches = (
            filtered_matches
            .groupby("season_year")["Match_id"]
            .nunique()
            .reset_index()
        )
        season_matches.columns = [
            "Season",
            "Matches"
        ]
        season_matches = (
            season_matches
            .sort_values("Season")
        )
        fig = px.line(
            season_matches,
            x="Season",
            y="Matches",
            markers=True,
            title="IPL Matches by Season"
        )
        fig.update_layout(
            xaxis_title="Season",
            yaxis_title="Matches",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==================================================
# CHART 2 - RUNS BY SEASON
# ==================================================

    with col2:
        st.subheader("🏃 Runs by Season")
        season_runs = (
            overview_balls
            .groupby("season_year")["total_runs"]
            .sum()
            .reset_index()
        )
        season_runs.columns = [
            "Season",
            "Runs"
        ]
        season_runs = (
            season_runs
            .sort_values("Season")
        )
        fig = px.bar(
            season_runs,
            x="Season",
            y="Runs",
            title="IPL Runs by Season",
            text="Runs"
        )

        fig.update_traces(
            textposition="outside"
        )

        fig.update_layout(
            xaxis_title="Season",
            yaxis_title="Total Runs",
            hovermode="x unified"
        )
        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==================================================
# CHART 3 - TOP TEAMS BY MATCH WINS
# ==================================================

    st.subheader("🏆 Top Teams by Match Wins")
    team_wins = (
        filtered_matches["winner_clean"]
        .value_counts()
        .reset_index()
    )
    team_wins.columns = [
        "Team",
        "Wins"
    ]
    team_wins = team_wins.head(10)
    fig = px.bar(
        team_wins.sort_values("Wins"),
        x="Wins",
        y="Team",
        orientation="h",
        title="Top 10 Teams by Match Wins",
        text="Wins"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Wins",
        yaxis_title="Team"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# STAGE 4.7 - BATTING ANALYSIS
# ==================================================

if page == "🏏 Batting":

    st.markdown("---")

    st.header("🏏 Batting Analysis")
    st.caption(
        "Analyze run scoring, boundaries and batting strike rates."
    )


# ==================================================
# PREPARE BATTING DATA
# ==================================================

    batting_data = overview_balls.copy()


# ==================================================
# TOP 10 RUN SCORERS
# ==================================================

    st.subheader("🥇 Top 10 Run Scorers")


    run_scorers = (
        batting_data
        .groupby("Batsman")["batsman_runs"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


    run_scorers.columns = [
        "Player",
        "Runs"
    ]


    fig = px.bar(
        run_scorers.sort_values("Runs"),
        x="Runs",
        y="Player",
        orientation="h",
        title="Top 10 Run Scorers",
        text="Runs"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Runs",
        yaxis_title="Player"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# TOP 10 SIX HITTERS
# ==================================================

    st.subheader("6️⃣ Top 10 Six Hitters")


    six_hitters = (
        batting_data[
            batting_data["batsman_runs"] == 6
        ]
        .groupby("Batsman")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="Sixes")
    )


    fig = px.bar(
        six_hitters.sort_values("Sixes"),
        x="Sixes",
        y="Batsman",
        orientation="h",
        title="Top 10 Six Hitters",
        text="Sixes"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Sixes",
        yaxis_title="Player"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# TOP 10 FOUR HITTERS
# ==================================================

    st.subheader("4️⃣ Top 10 Four Hitters")


    four_hitters = (
        batting_data[
            batting_data["batsman_runs"] == 4
        ]
        .groupby("Batsman")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="Fours")
    )
    fig = px.bar(
        four_hitters.sort_values("Fours"),
        x="Fours",
        y="Batsman",
        orientation="h",
        title="Top 10 Four Hitters",
        text="Fours"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Fours",
        yaxis_title="Player"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
  

    


    # ==========================================
    # BATTING KPIs
    # ==========================================
    
    total_batsmen = (
        overview_balls["Batsman"]
        .nunique()
    )
    
    total_batting_runs = (
        overview_balls["batsman_runs"]
        .sum()
    )
    
    total_fours = (
        overview_balls["batsman_runs"]
        .eq(4)
        .sum()
    )
    
    total_sixes = (
        overview_balls["batsman_runs"]
        .eq(6)
        .sum()
    )
    
    
    col1, col2, col3, col4 = st.columns(4)
    
    
    with col1:
    
        st.metric(
            "👤 Batsmen",
            total_batsmen
        )
    
    
    with col2:
    
        st.metric(
            "🏏 Total Runs",
            f"{int(total_batting_runs):,}"
        )
    
    
    with col3:
    
        st.metric(
            "4️⃣ Fours",
            f"{int(total_fours):,}"
        )
    
    
    with col4:
    
        st.metric(
            "6️⃣ Sixes",
            f"{int(total_sixes):,}"
        )
    


# ==================================================
# STRIKE RATE
# ==================================================

    st.subheader("⚡ Top 10 Batsmen by Strike Rate")

    


    

# ------------------------------------------
# Runs scored
# ------------------------------------------

    runs_scored = (
        batting_data
        .groupby("Batsman")["batsman_runs"]
        .sum()
        .reset_index()
    )


    runs_scored.columns = [
        "Player",
        "Runs"
    ]


# ------------------------------------------
# Balls faced
# ------------------------------------------
# Wide deliveries do NOT count as balls faced

    balls_faced = (
        batting_data[
            batting_data["wide_runs"] == 0
        ]
        .groupby("Batsman")
        .size()
        .reset_index(name="Balls Faced")
    )


    balls_faced.columns = [
        "Player",
        "Balls Faced"
    ]


# ------------------------------------------
# Combine runs + balls
# ------------------------------------------

    strike_rate = runs_scored.merge(
        balls_faced,
        on="Player",
        how="inner"
    )


# ------------------------------------------
# Minimum 100 balls faced
# ------------------------------------------

    strike_rate = strike_rate[
        strike_rate["Balls Faced"] >= 100
    ].copy()


# ------------------------------------------
# Calculate strike rate
# ------------------------------------------

    strike_rate["Strike Rate"] = (
        strike_rate["Runs"]
        / strike_rate["Balls Faced"]
        * 100
    )


# ------------------------------------------
# Top 10
# ------------------------------------------

    strike_rate = (
        strike_rate
        .sort_values(
            "Strike Rate",
            ascending=False
        )
    .head(10)
    )


# ------------------------------------------
# Display
# ------------------------------------------

    st.dataframe(
        strike_rate,
        use_container_width=True
    )
    batting_csv = strike_rate.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Batting Statistics",
        data=batting_csv,
        file_name="ipl_batting_statistics.csv",
        mime="text/csv"
    )


# ==================================================
# STAGE 4.8 - BOWLING ANALYSIS
# ==================================================

if page == "🎯 Bowling":

    st.markdown("---")

    st.header("🎯 Bowling Analysis")
    st.caption(
        "Analyze wickets, runs conceded, legal deliveries and bowling efficiency."
    )


# ==================================================
# PREPARE BOWLING DATA
# ==================================================

    bowling_data = overview_balls.copy()


# ==================================================
# TOP 10 WICKET TAKERS
# ==================================================

    st.subheader("🎯 Top 10 Wicket Takers")


# Exclude run outs and other non-bowler dismissals
    bowler_dismissals = bowling_data[
        bowling_data["player_dismissed"].notna()
        & (
            bowling_data["player_dismissed"]
            .astype(str)
            .str.strip()
            != ""
        )
        & ~bowling_data["dismissal_kind"].isin([
            "run out",
            "retired hurt",
            "obstructing the field"
        ])
    ]


    wicket_takers = (
        bowler_dismissals
        .groupby("Bowler")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="Wickets")
    )


    fig = px.bar(
        wicket_takers.sort_values("Wickets"),
        x="Wickets",
        y="Bowler",
        orientation="h",
        title="Top 10 Wicket Takers",
        text="Wickets"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Wickets",
        yaxis_title="Bowler"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# RUNS CONCEDED
# ==================================================

    st.subheader("💰 Top 10 Bowlers by Runs Conceded")
    runs_conceded = (
        bowling_data
        .groupby("Bowler")["total_runs"]
        .sum()
        .reset_index(name="Runs Conceded")
    )


    runs_conceded = (
        runs_conceded
        .sort_values(
            "Runs Conceded",
            ascending=False
        )
        .head(10)
    )
    fig = px.bar(
        runs_conceded.sort_values("Runs Conceded"),
        x="Runs Conceded",
        y="Bowler",
        orientation="h",
        title="Top 10 Bowlers by Runs Conceded",
        text="Runs Conceded"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Runs Conceded",
        yaxis_title="Bowler"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    


# ==================================================
# LEGAL BALLS BOWLED
# ==================================================

    st.subheader("⚾ Top 10 Bowlers by Legal Balls")


    legal_balls = (
        bowling_data[
            bowling_data["wide_runs"] == 0
        ]  
        .groupby("Bowler")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .reset_index(name="Legal Balls")
    )
    fig = px.bar(
        legal_balls.sort_values("Legal Balls"),
        x="Legal Balls",
        y="Bowler",
        orientation="h",
        title="Top 10 Bowlers by Legal Balls",
        text="Legal Balls"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Legal Balls",
        yaxis_title="Bowler"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    
# ==================================================
# COMPLETE BOWLING STATISTICS
# ==================================================

    st.subheader("📊 Complete Bowling Statistics")


# --------------------------------------------------
# Wickets
# --------------------------------------------------

    wickets = (
        bowler_dismissals
        .groupby("Bowler")
        .size()
        .reset_index(name="Wickets")
    )


# --------------------------------------------------
# Runs conceded
# --------------------------------------------------


    runs_conceded_all = (
        bowling_data[
            bowling_data["bye_runs"] == 0
        ]
        .groupby("Bowler")["total_runs"]
        .sum()
        .reset_index(name="Runs Conceded")
    )


# --------------------------------------------------
# Legal balls
# --------------------------------------------------

    legal_balls_all = (
        bowling_data[
            bowling_data["wide_runs"] == 0
        ]
        .groupby("Bowler")
        .size()
        .reset_index(name="Legal Balls")
    )


# --------------------------------------------------
# Merge statistics
# --------------------------------------------------

    bowling_stats = (
        wickets
        .merge(
            runs_conceded_all,
            on="Bowler",
            how="outer"
        )
        .merge(
            legal_balls_all,
            on="Bowler",
            how="outer"
        )
    )


    bowling_stats = bowling_stats.fillna(0)


# --------------------------------------------------
# Economy
# --------------------------------------------------

    bowling_stats["Economy"] = (
        bowling_stats["Runs Conceded"]
        / bowling_stats["Legal Balls"]
        * 6
    )


# --------------------------------------------------
# Bowling Average
# --------------------------------------------------

    bowling_stats["Bowling Average"] = (
        bowling_stats["Runs Conceded"]
        / bowling_stats["Wickets"]
    )


# --------------------------------------------------
# Bowling Strike Rate
# --------------------------------------------------

    bowling_stats["Bowling Strike Rate"] = (
        bowling_stats["Legal Balls"]
        / bowling_stats["Wickets"]
    )


# --------------------------------------------------
# Remove invalid values
# --------------------------------------------------

    bowling_stats = bowling_stats[
        bowling_stats["Legal Balls"] > 0
    ].copy()


# --------------------------------------------------
# Display
# --------------------------------------------------

    bowling_stats = bowling_stats.sort_values(
        "Wickets",
        ascending=False
    )  


    st.dataframe(
        bowling_stats.head(15),
        use_container_width=True
    )
    bowling_csv = bowling_stats.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Bowling Statistics",
        data=bowling_csv,
        file_name="ipl_bowling_statistics.csv",
        mime="text/csv"
    )


# ==================================================
# STAGE 4.9 - TEAM ANALYSIS
# ==================================================

# ==================================================
# STAGE 4.9 - TEAM ANALYSIS
# ==================================================

if page == "🏆 Teams":

    st.markdown("---")

    st.header("🏆 Team Analysis")
    st.caption(
        "Compare IPL teams based on matches, wins, losses and win percentage."
    )
        
# ==================================================
# TEAM MATCHES PLAYED
# ==================================================

    team1_counts = (
        filtered_matches["team1_clean"]
        .value_counts()
    )

    team2_counts = (
        filtered_matches["team2_clean"]
        .value_counts()
    )


    team_matches = (
        team1_counts
        .add(team2_counts, fill_value=0)
        .sort_values(ascending=False)
    )


    team_matches = (
        team_matches
        .reset_index()
    )

    team_matches.columns = [
        "Team",
        "Matches"
    ]


# ==================================================
# TEAM WINS
# ==================================================

    team_wins = (
        filtered_matches["winner_clean"]
        .value_counts()
        .reset_index()
    )

    team_wins.columns = [
        "Team",
        "Wins"
    ]


# ==================================================
# MERGE MATCHES + WINS
# ==================================================

    team_stats = team_matches.merge(
        team_wins,
        on="Team",
        how="left"
    )


    team_stats["Wins"] = (
        team_stats["Wins"]
        .fillna(0)
    )


# ==================================================
# LOSSES
# ==================================================

    team_stats["Losses"] = (
        team_stats["Matches"]
        - team_stats["Wins"]
    )


# ==================================================
# WIN PERCENTAGE
# ==================================================

    team_stats["Win Percentage"] = (
        team_stats["Wins"]
        / team_stats["Matches"]
        * 100
    )


    team_stats = team_stats.sort_values(
        "Wins",
        ascending=False
    )

        # ==========================================
    # TEAM KPIs
    # ==========================================

    total_teams_page = team_stats["Team"].nunique()

    best_team = (
        team_stats
        .sort_values(
            "Wins",
            ascending=False
        )
        .iloc[0]
    )

    best_win_team = (
        team_stats
        .sort_values(
            "Win Percentage",
            ascending=False
        )
        .iloc[0]
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "🏆 Teams",
            total_teams_page
        )


    with col2:

        st.metric(
            "🥇 Most Wins",
            best_team["Team"],
            f"{int(best_team['Wins'])} wins"
        )


    with col3:

        st.metric(
            "📈 Best Win %",
            best_win_team["Team"],
            f"{best_win_team['Win Percentage']:.2f}%"
        )

# ==================================================
# TEAM STATISTICS TABLE
# ==================================================

    st.subheader("📋 Team Performance")


    display_team_stats = team_stats.copy()

    display_team_stats["Win Percentage"] = (
        display_team_stats["Win Percentage"]
        .round(2)
    )


    st.dataframe(
        display_team_stats,
        use_container_width=True
    )
    team_csv = team_stats.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Team Statistics",
        data=team_csv,
        file_name="ipl_team_statistics.csv",
        mime="text/csv"
    )

    
# ==================================================
# TOP TEAMS BY WINS
# ==================================================

    st.subheader("🏆 Top 10 Teams by Wins")


    top_team_wins = (
        team_stats
        .sort_values(
            "Wins",
            ascending=False
        )
        .head(10)
    )
    fig = px.bar(
        top_team_wins.sort_values("Wins"),
        x="Wins",
        y="Team",
        orientation="h",
        title="Top 10 Teams by Wins",
        text="Wins"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Wins",
        yaxis_title="Team"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    
# ==================================================
# TEAM WIN PERCENTAGE
# ==================================================

    st.subheader("📈 Team Win Percentage")


    top_win_percentage = (
        team_stats
        .sort_values(
            "Win Percentage",
            ascending=False
        )
        .head(10)
    )
    fig = px.bar(
        top_win_percentage.sort_values("Win Percentage"),
        x="Win Percentage",
        y="Team",
        orientation="h",
        title="Top 10 Teams by Win Percentage",
        text="Win Percentage"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Win Percentage",
        yaxis_title="Team"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    
# ==================================================
# BATTING FIRST VS CHASING
# ==================================================

    st.subheader("🏏 Batting First vs Chasing")


    def get_win_type(row):
        if row["win_by_runs"] > 0:
            return "Batting First"
        elif row["win_by_wickets"] > 0:
            return "Chasing"
        return "Other"


    filtered_matches["win_type"] = (
        filtered_matches.apply(
            get_win_type,
            axis=1
        )
    )


    win_type_counts = (
        filtered_matches["win_type"]
        .value_counts()
    )


    st.bar_chart(
        win_type_counts
    )
# ==================================================
# CHASING WIN PERCENTAGE
# ==================================================

    st.subheader("🎯 Chasing Win Percentage")


    batting_first_wins = (
        filtered_matches[
            filtered_matches["win_by_runs"] > 0
        ]
        .shape[0]
    )


    chasing_wins = (
        filtered_matches[
            filtered_matches["win_by_wickets"] > 0
        ]
        .shape[0]
    )


    completed_matches = (
        batting_first_wins
        + chasing_wins
    )


    if completed_matches > 0:
        chasing_percentage = (
            chasing_wins
            / completed_matches
            * 100
        )

    else:
        chasing_percentage = 0


    st.metric(
        "Chasing Win %",
        f"{chasing_percentage:.2f}%"
    )
# ==================================================
# TEAM COMPARISON
# ==================================================

    st.subheader("⚔️ Team Comparison")
    available_teams = sorted(
        team_stats["Team"].unique()
    )


    if len(available_teams) >= 2:
        comparison_teams = st.multiselect(
            "Select teams to compare",
            available_teams,
            default=available_teams[:2]
        )


        if len(comparison_teams) > 0:
            comparison_data = team_stats[
                team_stats["Team"].isin(
                    comparison_teams
                )
            ].copy()


            comparison_data["Win Percentage"] = (
                comparison_data[
                    "Win Percentage"
                ].round(2)
            )


            st.dataframe(
                comparison_data,
                use_container_width=True
            )
# ==================================================
# STAGE 4.10 - TOSS & VENUE ANALYSIS
# ==================================================




# ==================================================
# TOSS ANALYSIS
# ==================================================

# ==================================================
# STAGE 4.11.5 - TOSS PAGE
# ==================================================

if page == "🪙 Toss":

    st.markdown("---")

    st.header("🪙 Toss Analysis")
    st.caption(
        "Explore toss decisions and their relationship with match outcomes."
    )


# --------------------------------------------------
# Toss Winner vs Match Winner
# --------------------------------------------------

    toss_data = filtered_matches.copy()
    toss_data["toss_match_result"] = (
        toss_data["toss_win_clean"]
        == toss_data["winner_clean"]
    )

    # ==========================================
    # TOSS KPIs
    # ==========================================

    toss_win_percentage = (
        toss_data["toss_match_result"].mean() * 100
    )

    field_decisions = (
        toss_data[
            toss_data["toss_decision"] == "field"
        ].shape[0]
    )

    bat_decisions = (
        toss_data[
            toss_data["toss_decision"] == "bat"
        ].shape[0]
    )


    col1, col2, col3 = st.columns(3)


    with col1:
        st.metric(
            "🪙 Toss Winner → Match Winner",
            f"{toss_win_percentage:.2f}%"
        )


    with col2:
        st.metric(
            "🏏 Field Decisions",
            field_decisions
        )


    with col3:
        st.metric(
            "🏏 Bat Decisions",
            bat_decisions
        )


    toss_success_percentage = (
        toss_data["toss_match_result"].mean()
        * 100
    )


    col1, col2, col3 = st.columns(3)


    with col1:
        st.metric(
            "Toss Winner → Match Winner",
            f"{toss_success_percentage:.2f}%"
        )


    with col2:
        field_matches = (
            toss_data[
                toss_data["toss_decision"]
                == "field"
            ].shape[0]
        )
        st.metric(
            "Field Decisions",
            field_matches
        )


    with col3:
        bat_matches = (
            toss_data[
                toss_data["toss_decision"]
                == "bat"
            ].shape[0]
        )
        st.metric(
            "Bat Decisions",
            bat_matches
        )


# ==================================================
# TOSS DECISION DISTRIBUTION
# ==================================================

    st.subheader("🏏 Toss Decision Distribution")


    toss_decisions = (
        toss_data["toss_decision"]
        .value_counts()
    )
    toss_chart = (
        toss_decisions
        .reset_index()
    )

    toss_chart.columns = [
        "Decision",
        "Matches"
    ]

    fig = px.pie(
        toss_chart,
        names="Decision",
        values="Matches",
        title="Toss Decision Distribution",
        hole=0.4
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# TOSS SUCCESS BY DECISION
# ==================================================

    st.subheader("📊 Toss Decision Success")


    toss_decision_success = (
        toss_data
        .groupby("toss_decision")[
            "toss_match_result"
        ]
        .agg(
            matches="count",
            successful="sum"
        )
        .reset_index()
    )


    toss_decision_success[
        "success_percentage"
    ] = (
        toss_decision_success["successful"]
        / toss_decision_success["matches"]
        * 100
    )


    toss_decision_success[
        "success_percentage"
    ] = (
        toss_decision_success[
            "success_percentage"
        ].round(2)
    )


    st.dataframe(
        toss_decision_success,
        use_container_width=True
    )
    toss_csv = toss_decision_success.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Toss Statistics",
        data=toss_csv,
        file_name="ipl_toss_statistics.csv",
        mime="text/csv"
    )




# ==================================================
# TOSS SUCCESS BY SEASON
# ==================================================

    st.subheader("📈 Toss Success by Season")
    toss_season = (
        toss_data
        .groupby("season_year")[
            "toss_match_result"
        ]
        .mean()
        .mul(100)
        .reset_index()
    )


    toss_season.columns = [
        "Season",
        "Toss Win Percentage"
    ]


    toss_season["Toss Win Percentage"] = (
        toss_season["Toss Win Percentage"]
        .round(2)
    )
    fig = px.line(
        toss_season,
        x="Season",
        y="Toss Win Percentage",
        markers=True,
        title="Toss Winner → Match Winner by Season"
    )

    fig.update_layout(
        xaxis_title="Season",
        yaxis_title="Success Percentage (%)",
        yaxis_range=[0, 100]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    
# ==================================================
# VENUE ANALYSIS
# ==================================================

# ==================================================
# STAGE 4.11.6 - VENUE PAGE
# ==================================================

if page == "🏟️ Venues":

    st.markdown("---")

    st.header("🏟️ Venue Analysis")
    st.caption(
        "Explore the most-used venues and scoring patterns across IPL matches."
    )

    # ==========================================
    # VENUE KPIs
    # ==========================================

    total_venues = (
        filtered_matches["venue_clean"]
        .nunique()
    )

    venue_counts = (
        filtered_matches["venue_clean"]
        .value_counts()
    )


    if len(venue_counts) > 0:

        most_used_venue = venue_counts.index[0]
        most_used_count = venue_counts.iloc[0]

    else:

        most_used_venue = "N/A"
        most_used_count = 0


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "🏟️ Total Venues",
            total_venues
        )


    with col2:

        st.metric(
            "🥇 Most Used Venue",
            most_used_venue,
            f"{most_used_count} matches"
        )

# ==================================================
# MOST USED VENUES
# ==================================================
    st.subheader("🏟️ Top 15 Most Used Venues")

    venue_matches = (
        filtered_matches["venue_clean"]
        .value_counts()
        .head(15)
        .reset_index()
    )

    venue_matches.columns = [
        "Venue",
        "Matches"
    ]
    fig = px.bar(
        venue_matches.sort_values("Matches"),
        x="Matches",
        y="Venue",
        orientation="h",
        title="Top 15 Most Used Venues",
        text="Matches"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Matches",
        yaxis_title="Venue"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    


# ==================================================
# HIGHEST SCORING VENUES
# ==================================================
    st.subheader("🔥 Highest Scoring Venues")

    venue_runs = (
        overview_balls
        .groupby("Match_id")["total_runs"]
        .sum()
        .reset_index()
    )

    venue_runs = venue_runs.merge(
        filtered_matches[
            [
                "Match_id",
                "venue_clean"
            ]
        ].drop_duplicates("Match_id"),
        on="Match_id",
        how="left"
    )

    venue_summary = (
        venue_runs
        .groupby("venue_clean")
        .agg(
            matches=("Match_id", "nunique"),
            average_runs=("total_runs", "mean")
        )
        .reset_index()
    )

    venue_summary = venue_summary[
        venue_summary["matches"] >= 5
    ].copy()

    venue_summary = (
        venue_summary
        .sort_values(
            "average_runs",
            ascending=False
        )
        .head(15)
    )

    venue_summary["average_runs"] = (
        venue_summary["average_runs"].round(2)
    )

    venue_summary.columns = [
        "Venue",
        "Matches",
        "Average Runs"
    ]

    st.dataframe(
        venue_summary,
        use_container_width=True
    )
    venue_csv = venue_summary.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Venue Statistics",
        data=venue_csv,
        file_name="ipl_venue_statistics.csv",
        mime="text/csv"
    )






# ==================================================
# VENUE AVERAGE RUNS CHART
# ==================================================
    st.subheader("📊 Average Runs by Venue")

    venue_chart = (
        venue_summary
        .sort_values(
            "Average Runs",
            ascending=True
        )
    )

    fig = px.bar(
        venue_chart,
        x="Average Runs",
        y="Venue",
        orientation="h",
        title="Average Runs by Venue",
        text="Average Runs"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Average Runs",
        yaxis_title="Venue"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    
