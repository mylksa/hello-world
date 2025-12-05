import os
import time
import json

from flask import Flask, render_template, request, redirect, url_for, session

import pandas as pd
import numpy as np

import matplotlib
matplotlib.use("Agg")  # Use non-GUI backend for Flask
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = "change-this-for-production"

# Make sure these folders exist (for safety)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
os.makedirs(STATIC_DIR, exist_ok=True)


# ------------- Helper: load streaming history into a DataFrame ------------- #
def load_streaming_history(file_storage):
    """
    Reads the uploaded JSON streaming history into a pandas DataFrame and
    normalizes column names so the rest of the code can work consistently.

    Supports the newer 'Streaming_History_Audio_*.json' format and older
    'StreamingHistory*.json' format when possible.
    """
    # Read JSON directly into a DataFrame
    df = pd.read_json(file_storage)

    # Normalize play duration column
    if "ms_played" in df.columns:
        ms_col = "ms_played"
    elif "msPlayed" in df.columns:
        ms_col = "msPlayed"
    else:
        raise ValueError("Could not find 'ms_played' or 'msPlayed' in the JSON file.")

    # Normalize track column
    if "master_metadata_track_name" in df.columns:
        track_col = "master_metadata_track_name"
    elif "trackName" in df.columns:
        track_col = "trackName"
    else:
        track_col = None

    # Normalize artist column
    if "master_metadata_album_artist_name" in df.columns:
        artist_col = "master_metadata_album_artist_name"
    elif "artistName" in df.columns:
        artist_col = "artistName"
    else:
        artist_col = None

    # Normalize timestamp column
    if "ts" in df.columns:
        time_col = "ts"
    elif "endTime" in df.columns:
        time_col = "endTime"
    else:
        time_col = None

    return df, ms_col, track_col, artist_col, time_col


# ------------- Helper: basic stats and listening habit summary ------------- #
def compute_basic_stats(df, ms_col, track_col, artist_col, time_col):
    """
    Computes:
      - total plays
      - total minutes
      - first track
      - top artist by minutes
      - variety metrics
      - when they listen most
      - date range (for title and detail)
    Returns a dict 'summary' and a list of (artist, minutes) for top artists.
    """
    total_plays = len(df)

    total_minutes = df[ms_col].sum() / 60000.0 if total_plays > 0 else 0.0
    total_minutes = round(total_minutes, 1)

    # First track played
    if total_plays > 0 and track_col and artist_col:
        first_track = f"{df.iloc[0][track_col]} by {df.iloc[0][artist_col]}"
    else:
        first_track = "Unknown (columns not found in file)"

    # Top artists by minutes listened
    top_artists = []
    top_artist_name = "N/A"
    top_artist_minutes = 0.0
    if artist_col:
        artist_time = (
            df.groupby(artist_col)[ms_col]
            .sum()
            .sort_values(ascending=False)
        )
        # Top 5 artists for display and chart
        for name, ms_total in artist_time.head(5).items():
            minutes = round(ms_total / 60000.0, 1)
            top_artists.append((name, minutes))

        if len(artist_time) > 0:
            top_artist_name = artist_time.index[0]
            top_artist_minutes = round(artist_time.iloc[0] / 60000.0, 1)

    # Variety metrics (how repetitive vs exploring)
    if track_col:
        unique_tracks = df[track_col].nunique()
    else:
        unique_tracks = 0

    variety_score = round(unique_tracks / total_plays, 3) if total_plays > 0 else 0.0

    # Top 10 tracks share
    if track_col:
        track_counts = (
            df[track_col].value_counts().sort_values(ascending=False)
        )
        top10_total = track_counts.head(10).sum()
        top10_share = round(top10_total / total_plays, 3) if total_plays > 0 else 0.0
    else:
        top10_share = 0.0

    # Time of day listening pattern, plus date range for the title
    listening_most = "unknown"
    date_range_title = "Unknown"
    date_detail = "Date information not available in this file."

    if time_col:
        dt = pd.to_datetime(df[time_col])

        # Time of day buckets
        hours = dt.dt.hour
        minutes_played = df[ms_col] / 60000.0

        def bucket(h):
            if 5 <= h < 12:
                return "morning"
            elif 12 <= h < 17:
                return "afternoon"
            elif 17 <= h < 22:
                return "evening"
            else:
                return "late night"

        daypart = hours.apply(bucket)
        dp_minutes = minutes_played.groupby(daypart).sum()
        if len(dp_minutes) > 0:
            listening_most = dp_minutes.idxmax()

        # Date range for title and detail
        first_dt = dt.min()
        last_dt = dt.max()

        if first_dt.year == last_dt.year:
            # Single year
            date_range_title = str(first_dt.year)
        else:
            # Multiple years, example 2024-2025
            date_range_title = f"{first_dt.year}-{last_dt.year}"

        first_date_str = first_dt.strftime("%Y-%m-%d")
        last_date_str = last_dt.strftime("%Y-%m-%d")
        date_detail = f"From {first_date_str} to {last_date_str}"

    # Simple text about repetition
    if top10_share > 0.3:
        repeat_text = "You replay your favorite songs a lot."
    elif top10_share > 0.15:
        repeat_text = "You balance favorites with a decent amount of exploration."
    else:
        repeat_text = "You tend to explore lots of different tracks."

    summary = {
        "total_plays": total_plays,
        "total_minutes": total_minutes,
        "first_track": first_track,
        "top_artist_name": top_artist_name,
        "top_artist_minutes": top_artist_minutes,
        "unique_tracks": unique_tracks,
        "variety_score": variety_score,
        "top10_share": top10_share,
        "listening_most": listening_most,
        "repeat_text": repeat_text,
        "date_range_title": date_range_title,
        "date_detail": date_detail,
    }

    return summary, top_artists



# ------------- Helper: generate top-artists horizontal bar chart ---------- #
def make_top_artists_chart(top_artists):
    """
    Given a list of (artist, minutes), create a horizontal bar chart saved
    to static/top_artists.png and return the filename.
    """
    if not top_artists:
        return None

    artists = [a for a, _ in top_artists]
    minutes = [m for _, m in top_artists]

    # Horizontal pastel bar chart, matching summary colors
    fig, ax = plt.subplots(figsize=(6, 4))
    y_pos = np.arange(len(artists))

    ax.barh(y_pos, minutes, color="#B2B0E8")  # bluish pastel
    ax.set_yticks(y_pos)
    ax.set_yticklabels(artists)
    ax.set_xlabel("Minutes listened")
    ax.set_title("Your Top Artists")

    ax.invert_yaxis()  # So top artist appears at the top

    out_path = os.path.join(STATIC_DIR, "top_artists.png")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return "top_artists.png"


# ------------- Helper: music horoscope and MBTI-style type ---------------- #
def generate_horoscope(summary):
    """
    Simple rule-based "music horoscope" using variety_score and listening_most.
    """
    variety = summary["variety_score"]
    when = summary["listening_most"]

    if when == "late night" and variety < 0.2:
        sign = "Midnight Comfort"
        text = (
            "You are in your Midnight Comfort era. You replay emotional or familiar tracks "
            "late at night, using music to process feelings and unwind."
        )
    elif when == "late night" and variety >= 0.2:
        sign = "Moonlight Explorer"
        text = (
            "You are in a Moonlight Explorer era. Most of your listening happens after dark, "
            "and you jump between moods and genres while you stay up."
        )
    elif when in ("morning", "afternoon") and variety >= 0.25:
        sign = "Solar Vibes"
        text = (
            "You are in your Solar Vibes era. You listen during the day, mix in different energies, "
            "and use music to keep you focused and upbeat."
        )
    else:
        sign = "Balanced Orbit"
        text = (
            "You are in a Balanced Orbit era. Your listening is spread across times and moods "
            "without leaning too hard in one direction."
        )

    return {"sign": sign, "text": text}


def generate_mbti_style(summary):
    """
    Rough MBTI-style label based on variety and repetition.
    """
    variety = summary["variety_score"]
    top10_share = summary["top10_share"]
    when = summary["listening_most"]

    # Basic axis: explorer vs comfort
    if variety > 0.25:
        explorer = True
    else:
        explorer = False

    if top10_share > 0.25:
        revisits = True
    else:
        revisits = False

    if explorer and not revisits:
        mbti = "ENFP-like listener"
        desc = (
            "You listen like an ENFP-type listener: curious, mood-driven, and always "
            "exploring new tracks instead of replaying the same few."
        )
    elif explorer and revisits:
        mbti = "ESFP-like listener"
        desc = (
            "You listen like an ESFP-type listener: social, energetic, and you keep a rotation "
            "of favorites while still trying new songs."
        )
    elif not explorer and revisits and when == "late night":
        mbti = "INFP-like listener"
        desc = (
            "You listen like an INFP-type listener: reflective, emotionally attached to certain songs, "
            "and often listening late at night."
        )
    else:
        mbti = "ISTJ-like listener"
        desc = (
            "You listen like an ISTJ-type listener: you know what you like, return to it often, "
            "and keep a steady, reliable music routine."
        )

    # NOTE: return key 'type' so mbti.type works in mbti.html
    return {"type": mbti, "description": desc}


# ------------- Helper: aura heatmap from day-of-week vs hour ------------- #
def generate_aura(df, ms_col, time_col, listening_most):
    """
    Build a 7x24 minute heatmap (day-of-week x hour) from the streaming data
    and save it as static/aura.png. Returns aura name and description.
    """
    if not time_col:
        return None, None

    df = df.copy()
    df["dt"] = pd.to_datetime(df[time_col])
    df["dow"] = df["dt"].dt.dayofweek  # 0 = Monday
    df["hour"] = df["dt"].dt.hour
    df["minutes"] = df[ms_col] / 60000.0

    pivot = (
        df.pivot_table(
            values="minutes", index="dow", columns="hour", aggfunc="sum", fill_value=0.0
        )
        .reindex(index=range(7), fill_value=0.0)
        .reindex(columns=range(24), fill_value=0.0)
    )

    data = pivot.values

    plt.figure(figsize=(10, 4))
    plt.imshow(data, aspect="auto", cmap="magma", origin="upper")

    plt.colorbar(label="Minutes listened")
    plt.xticks(range(0, 24, 3), [str(h) for h in range(0, 24, 3)])
    day_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    plt.yticks(range(7), day_labels)

    plt.xlabel("Hour of day")
    plt.ylabel("Day of week")
    plt.title("Your Listening Aura Map")

    aura_path = os.path.join(STATIC_DIR, "aura.png")
    plt.tight_layout()
    plt.savefig(aura_path, dpi=150)
    plt.close()

    # Name and description based on when they listen
    if listening_most == "late night":
        aura_name = "Midnight Wave Aura"
        aura_desc = (
            "Your aura glows strongest at night, showing that your most emotional or "
            "reflective listening happens after dark."
        )
    elif listening_most in ("morning", "afternoon"):
        aura_name = "Daylight Pulse Aura"
        aura_desc = (
            "Your aura is centered around daytime hours, suggesting you use music to "
            "stay productive, focused, and energized."
        )
    elif listening_most == "evening":
        aura_name = "Golden Hour Aura"
        aura_desc = (
            "Your aura brightens most in the evening, when you wind down, reset, and "
            "use music to shift out of the day."
        )
    else:
        aura_name = "Floating Spectrum Aura"
        aura_desc = (
            "Your listening is spread throughout the week and day, creating a balanced, "
            "multi-colored aura with no single dominant time."
        )

    return aura_name, aura_desc


# ========================== ROUTES ========================================= #

@app.route("/", methods=["GET"])
def home():
    """
    Simple landing page with file upload and a button like 'Analyze me'.
    """
    return render_template("home.html")


@app.route("/upload", methods=["POST"])
def upload():
    """
    Handle JSON upload, compute all metrics, create charts, store in session,
    then redirect to the first results page (/summary).
    """
    file = request.files.get("history_file")
    if not file or file.filename == "":
        # Re-render home with a simple error message
        return render_template("home.html", error_msg="Please choose a JSON file first.")

    try:
        df, ms_col, track_col, artist_col, time_col = load_streaming_history(file)
    except Exception as e:
        return render_template(
            "home.html",
            error_msg=f"Could not read this file as Spotify Streaming History: {e}",
        )

    summary, top_artists = compute_basic_stats(
        df, ms_col, track_col, artist_col, time_col
    )

    top_artists_image = make_top_artists_chart(top_artists)

    horoscope = generate_horoscope(summary)
    mbti = generate_mbti_style(summary)
    aura_name, aura_desc = generate_aura(df, ms_col, time_col, summary["listening_most"])

    # Store everything in session so later pages can use it
    session["summary"] = summary
    session["top_artists"] = top_artists
    session["top_artists_image"] = top_artists_image
    session["horoscope"] = horoscope
    session["mbti"] = mbti
    session["aura_name"] = aura_name
    session["aura_desc"] = aura_desc
    session["aura_image"] = "aura.png" if aura_name else None

    return redirect(url_for("summary_page"))


@app.route("/summary", methods=["GET"])
def summary_page():
    """
    First results page: basic stats and top artists, with a button to
    'See my music horoscope'.
    """
    summary = session.get("summary")
    top_artists = session.get("top_artists", [])
    top_artists_image = session.get("top_artists_image")

    if not summary:
        return redirect(url_for("home"))

    return render_template(
        "summary.html",
        summary=summary,
        top_artists=top_artists,
        top_artists_image=top_artists_image,
    )


@app.route("/horoscope", methods=["GET"])
def horoscope_page():
    """
    Second results page: music horoscope.
    """
    horoscope = session.get("horoscope")
    summary = session.get("summary")

    if not horoscope or not summary:
        return redirect(url_for("home"))

    return render_template("horoscope.html", horoscope=horoscope, summary=summary)


@app.route("/mbti", methods=["GET"])
def mbti_page():
    """
    Third results page: MBTI-style listener type.
    """
    mbti = session.get("mbti")
    summary = session.get("summary")

    if not mbti or not summary:
        return redirect(url_for("home"))

    return render_template("mbti.html", mbti=mbti, summary=summary)


@app.route("/aura", methods=["GET"])
def aura_page():
    """
    Final results page: aura heatmap.
    """
    aura_name = session.get("aura_name")
    aura_desc = session.get("aura_desc")
    aura_image = session.get("aura_image")

    if not aura_name or not aura_image:
        return redirect(url_for("summary_page"))

    return render_template(
        "aura.html",
        aura_name=aura_name,
        aura_desc=aura_desc,
        aura_image=aura_image,
    )


if __name__ == "__main__":
    app.run(debug=True)
