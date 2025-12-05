# app.py
# Spotify Music Horoscope & Aura Analyzer
# Full pipeline with:
# - File upload (Streaming_History_Audio_*.json)
# - Basic listening stats (plays, minutes, first track, top artist)
# - Listening habit metrics (variety, top-10 share, time-of-day pattern)
# - Top artists bar chart (static/top_artists.png)
# - Music Horoscope (rule-based)
# - MBTI-style listener type (rule-based)
# - Mood Aura Map heatmap (static/aura_heatmap.png) + description
#
# NOTE: This version is adapted to Spotify's new "Streaming_History_Audio_*.json" format.
# It expects keys like:
#   - ts  (timestamp string)
#   - ms_played
#   - master_metadata_track_name
#   - master_metadata_album_artist_name
#   - spotify_track_uri

from flask import Flask, render_template, request
import os
import json
import pandas as pd

# Use a non-GUI backend for matplotlib (prevents Mac NSWindow crash)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

app = Flask(__name__)

# --------------------------------------------------------------------
# Core data helpers
# --------------------------------------------------------------------

def load_streaming_history(file_storage):
    """
    Load the uploaded Spotify streaming history JSON file into a pandas DataFrame.
    For the new streaming history export, the JSON is a list of objects.
    """
    data = json.load(file_storage)           # Parse JSON list of dicts
    df = pd.DataFrame(data)                  # Convert to DataFrame
    return df


def get_music_df(df):
    """
    Filter the raw DataFrame down to rows that look like real music tracks,
    not podcasts or empty rows.
    """
    # Keep rows with non-null track + artist and ms_played > 0
    df_music = df[
        (df["master_metadata_track_name"].notna())
        & (df["master_metadata_album_artist_name"].notna())
        & (df["ms_played"] > 0)
    ].copy()

    if df_music.empty:
        return df_music

    # Convert timestamp string to datetime for time-of-day analysis
    df_music["ts_dt"] = pd.to_datetime(df_music["ts"], errors="coerce")

    # Convert ms_played to minutes
    df_music["minutes_played"] = df_music["ms_played"] / 60000.0

    return df_music


def compute_basic_stats(df_music):
    """
    Given a filtered DataFrame df_music with at least:
      - ts_dt
      - minutes_played
      - master_metadata_track_name
      - master_metadata_album_artist_name
      - spotify_track_uri (optional)
    compute the basic stats used by the summary page.
    """
    if df_music.empty:
        # If nothing qualifies, return a minimal summary so template still works
        return {
            "total_plays": 0,
            "total_minutes": 0.0,
            "first_track": "No valid music tracks found",
            "top_artist": "N/A",
            "top_artist_minutes": 0.0,
            "unique_tracks": 0,
            "variety_score": 0.0,
            "top10_share": 0.0,
            "time_pattern": "Time-of-day info not available.",
        }

    # Basic counts
    total_plays = len(df_music)
    total_minutes = df_music["minutes_played"].sum()

    # First logged track by timestamp
    df_sorted = df_music.sort_values("ts_dt")
    first_row = df_sorted.iloc[0]
    first_track = first_row["master_metadata_track_name"]

    # Top artist by total minutes
    artist_minutes = (
        df_music.groupby("master_metadata_album_artist_name")["minutes_played"]
        .sum()
        .sort_values(ascending=False)
    )

    top_artist = artist_minutes.index[0]
    top_artist_minutes = artist_minutes.iloc[0]

    # Variety: unique tracks vs total plays
    if "spotify_track_uri" in df_music.columns and df_music["spotify_track_uri"].notna().any():
        # Prefer URI if present; fall back to track name if missing
        track_ids = df_music["spotify_track_uri"].fillna(df_music["master_metadata_track_name"])
    else:
        track_ids = df_music["master_metadata_track_name"]

    unique_tracks = track_ids.nunique()
    variety_score = unique_tracks / total_plays if total_plays > 0 else 0.0

    # Top 10 track share
    top_counts = track_ids.value_counts().head(10)
    top10_plays = top_counts.sum()
    top10_share = top10_plays / total_plays if total_plays > 0 else 0.0

    # Time-of-day pattern: which block user listens most
    df_music["hour"] = df_music["ts_dt"].dt.hour

    def bucket_hour(h):
        if 0 <= h < 6:
            return "Late night (12am–6am)"
        elif 6 <= h < 12:
            return "Morning (6am–12pm)"
        elif 12 <= h < 18:
            return "Afternoon (12pm–6pm)"
        else:
            return "Evening (6pm–12am)"

    df_music["time_block"] = df_music["hour"].apply(bucket_hour)

    if df_music["time_block"].notna().any():
        top_block = df_music["time_block"].value_counts().idxmax()
        time_pattern = f"You listen most during: {top_block}"
    else:
        time_pattern = "Time-of-day info not available."

    summary = {
        "total_plays": int(total_plays),
        "total_minutes": round(float(total_minutes), 1),
        "first_track": first_track,
        "top_artist": top_artist,
        "top_artist_minutes": round(float(top_artist_minutes), 1),
        "unique_tracks": int(unique_tracks),
        "variety_score": round(float(variety_score), 3),
        "top10_share": round(float(top10_share), 3),
        "time_pattern": time_pattern,
    }

    return summary


def create_top_artists_chart(df_music):
    """
    Create a bar chart of the top 5 artists by minutes played
    and save it to static/top_artists.png.
    """
    if df_music.empty:
        return  # Nothing to plot

    artist_minutes = (
        df_music.groupby("master_metadata_album_artist_name")["minutes_played"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(artist_minutes.index, artist_minutes.values)
    ax.set_title("Your Top Artists (by minutes played)")
    ax.set_ylabel("Minutes")
    ax.set_xlabel("Artist")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    static_dir = os.path.join(app.root_path, "static")
    os.makedirs(static_dir, exist_ok=True)
    chart_path = os.path.join(static_dir, "top_artists.png")
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

# --------------------------------------------------------------------
# Horoscope / MBTI / Aura helpers
# --------------------------------------------------------------------

def compute_listening_traits(df_music, summary):
    """
    Derive higher-level listening traits from df_music + basic summary.
    These traits are used to generate the horoscope, MBTI type, and aura.
    """
    traits = {}

    total_plays = max(summary["total_plays"], 1)  # Avoid divide-by-zero

    # Time-of-day ratios
    if "time_block" in df_music.columns:
        counts = df_music["time_block"].value_counts()
        late_night = counts.get("Late night (12am–6am)", 0)
        morning = counts.get("Morning (6am–12pm)", 0)
        afternoon = counts.get("Afternoon (12pm–6pm)", 0)
        evening = counts.get("Evening (6pm–12am)", 0)
    else:
        late_night = morning = afternoon = evening = 0

    traits["late_night_ratio"] = late_night / total_plays
    traits["daytime_ratio"] = (morning + afternoon) / total_plays
    traits["evening_ratio"] = evening / total_plays

    # Variety vs replay
    traits["variety_score"] = summary["variety_score"]
    traits["top10_share"] = summary["top10_share"]

    # Very rough "energy" proxy: more daytime and evening vs late-night
    traits["energy_score"] = traits["daytime_ratio"] + traits["evening_ratio"]

    # Rough "replay" tendency: how much your top 10 dominates
    traits["replay_heavy"] = traits["top10_share"] > 0.6

    # Rough "explorer" tendency: higher variety = more exploration
    traits["explorer_score"] = traits["variety_score"]

    return traits


def generate_horoscope(traits):
    """
    Generate a simple music horoscope sign + text from listening traits.
    """
    late = traits["late_night_ratio"]
    day = traits["daytime_ratio"]
    var_ = traits["variety_score"]
    top10 = traits["top10_share"]

    # Simple rule-based logic
    if late > 0.4 and top10 > 0.5:
        sign = "Midnight Nostalgic"
        text = (
            "You are in your 'Midnight Nostalgic' era: you replay familiar tracks late at night "
            "and use music to sit with your feelings and memories."
        )
    elif day > 0.5 and var_ > 0.4:
        sign = "Solar Explorer"
        text = (
            "You are in your 'Solar Explorer' era: you like upbeat daytime listening and are always "
            "rotating through new artists and sounds."
        )
    elif var_ < 0.25 and top10 > 0.7:
        sign = "Comfort Loop"
        text = (
            "You are in your 'Comfort Loop' era: you know what you like and happily stay in a tight "
            "circle of favorite songs."
        )
    else:
        sign = "Balanced Vibes"
        text = (
            "You are in your 'Balanced Vibes' era: you mix familiar favorites with new discoveries "
            "and your listening shifts with your day."
        )

    return sign, text


def generate_mbti_listener_type(traits):
    """
    Generate a pseudo MBTI-style 4-letter listener code + description.
    This is just for fun and based on rule-of-thumb mappings from traits.
    """
    late = traits["late_night_ratio"]
    day = traits["daytime_ratio"]
    var_ = traits["variety_score"]
    top10 = traits["top10_share"]

    # E vs I: more daytime -> E, more late-night -> I
    if day >= late:
        ei = "E"
    else:
        ei = "I"

    # N vs S: higher variety -> N (intuitive / explorer), lower -> S (steady / sensing)
    ns = "N" if var_ >= 0.4 else "S"

    # F vs T: more late-night -> F (feeling), otherwise T
    ft = "F" if late >= 0.3 else "T"

    # P vs J: lower top-10 share -> P (perceiving / flexible), higher -> J (structured / planner)
    pj = "P" if top10 < 0.4 else "J"

    code = ei + ns + ft + pj

    # Simple descriptions based on a few patterns
    if code.startswith("EN"):
        desc = (
            "You listen like an EN-type: outgoing, curious, and often using music to match your social "
            "energy and explore new sounds."
        )
    elif code.startswith("IN"):
        desc = (
            "You listen like an IN-type: reflective, introspective, and drawn to music that fits your inner world."
        )
    else:
        desc = (
            "You listen like a balanced type: you use music both to ground yourself and to explore new moods."
        )

    # Tailor a bit using P/J
    if pj == "P":
        desc += " You lean toward flexible, exploratory listening rather than strict playlists."
    else:
        desc += " You lean toward structured playlists and regularly revisiting your favorites."

    return code, desc


def create_aura_heatmap(df_music):
    """
    Build a more detailed 2D heatmap for the "aura" using:
      - x-axis: hour of day (0–23)
      - y-axis: session depth bucket based on minutes_played.
        0: very short (< 1 min)
        1: short (1–3 min)
        2: medium (3–10 min)
        3: long / deep dives (> 10 min)
    Save to static/aura_heatmap.png.
    """
    if df_music.empty:
        return

    # Ensure we have hour and minutes_played columns
    if "ts_dt" not in df_music.columns:
        df_music["ts_dt"] = pd.to_datetime(df_music["ts"], errors="coerce")
    df_music["hour"] = df_music["ts_dt"].dt.hour.fillna(0).astype(int)

    if "minutes_played" not in df_music.columns:
        df_music["minutes_played"] = df_music["ms_played"] / 60000.0

    # Define 4 buckets of session depth
    def depth_bucket(minutes):
        if minutes < 1:
            return 0  # very short / skips
        elif minutes < 3:
            return 1  # short
        elif minutes < 10:
            return 2  # medium
        else:
            return 3  # long / deep dives

    df_music["depth_bucket"] = df_music["minutes_played"].apply(depth_bucket)

    # Initialize a 4 x 24 grid
    grid = np.zeros((4, 24), dtype=int)

    for _, row in df_music.iterrows():
        h = int(row["hour"])
        d = int(row["depth_bucket"])
        if 0 <= h <= 23 and 0 <= d <= 3:
            grid[d, h] += 1

    # Plot heatmap (bigger, more detailed)
    fig, ax = plt.subplots(figsize=(12, 4))
    im = ax.imshow(grid, aspect="auto", cmap="viridis")

    ax.set_yticks([0, 1, 2, 3])
    ax.set_yticklabels([
        "Very short (<1 min)",
        "Short (1-3 min)",
        "Medium (3-10 min)",
        "Long / deep dives (>10 min)"
    ])

    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels([str(h) for h in range(0, 24, 2)])

    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Listening Depth")
    ax.set_title("Your Mood Aura Map (Hour vs Session Depth)")

    fig.colorbar(im, ax=ax, label="Number of Plays")
    plt.tight_layout()

    static_dir = os.path.join(app.root_path, "static")
    os.makedirs(static_dir, exist_ok=True)
    chart_path = os.path.join(static_dir, "aura_heatmap.png")
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)


def describe_aura(traits):
    """
    Create a short text description that matches the aura heatmap:
    talks about time-of-day focus and depth style (skips vs deep dives).
    """
    late = traits["late_night_ratio"]
    day = traits["daytime_ratio"]
    var_ = traits["variety_score"]

    if late > 0.4:
        base = "Your aura leans toward calm, introspective night energy, with lots of late-night listening."
    elif day > 0.5:
        base = "Your aura is bright and active, with most of your listening happening during the day."
    else:
        base = "Your aura is balanced between day and night, reflecting flexible listening habits."

    if var_ > 0.45:
        extra = " You explore many different tracks, which adds colorful variety to your aura."
    elif var_ < 0.25:
        extra = " You return to a smaller set of songs, giving your aura a focused, familiar feel."
    else:
        extra = " You mix familiar songs with new ones, giving your aura a steady but slightly shifting tone."

    return base + extra

# --------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    """
    Initial page: show upload form. No summary yet.
    """
    return render_template(
        "summary.html",
        summary=None,
        horoscope=None,
        mbti=None,
        aura_description=None,
        error=None
    )


@app.route("/upload", methods=["POST"])
def upload():
    """
    Handle file upload, compute stats, create charts, and generate
    horoscope, MBTI listener type, and aura description.
    """
    file = request.files.get("history_file")

    if not file or file.filename == "":
        return render_template(
            "summary.html",
            summary=None,
            horoscope=None,
            mbti=None,
            aura_description=None,
            error="Please choose a Spotify streaming history JSON file before uploading.",
        )

    try:
        df_raw = load_streaming_history(file)
    except Exception as e:
        return render_template(
            "summary.html",
            summary=None,
            horoscope=None,
            mbti=None,
            aura_description=None,
            error=f"Could not read JSON file: {e}",
        )

    # Filter to music rows and pre-compute columns we need
    df_music = get_music_df(df_raw)

    # Basic summary metrics
    summary = compute_basic_stats(df_music)

    # If we truly have nothing usable, still render page with gentle message
    if df_music.empty:
        return render_template(
            "summary.html",
            summary=summary,
            horoscope=None,
            mbti=None,
            aura_description=None,
            error="No valid music tracks were found in this file. Please check that this is a Spotify streaming history export.",
        )

    # Create top artists bar chart
    try:
        create_top_artists_chart(df_music)
    except Exception as e:
        print("Error creating top artists chart:", e)

    # Compute higher-level traits
    traits = compute_listening_traits(df_music, summary)

    # Horoscope
    sign, sign_text = generate_horoscope(traits)
    horoscope = {"sign": sign, "text": sign_text}

    # MBTI-like listener type
    mbti_code, mbti_text = generate_mbti_listener_type(traits)
    mbti = {"code": mbti_code, "text": mbti_text}

    # Aura heatmap + description
    try:
        create_aura_heatmap(df_music)
    except Exception as e:
        print("Error creating aura heatmap:", e)

    aura_description = describe_aura(traits)

    return render_template(
        "summary.html",
        summary=summary,
        horoscope=horoscope,
        mbti=mbti,
        aura_description=aura_description,
        error=None,
    )


if __name__ == "__main__":
    static_dir = os.path.join(app.root_path, "static")
    os.makedirs(static_dir, exist_ok=True)
    app.run(debug=True)
