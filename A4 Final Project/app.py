# Final Profject - Spotify Streaming History Analyzer
# Name: Amanda Nguyen
# Date: 12/13/2025

import os
import time
import json
from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd # Dataframe analysis
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Use non-GUI backend for Flask
import matplotlib.pyplot as plt

"""
[REQ 1] Original + Creative
- This project is an original "Spotify Personality + Aura Analyzer" web app.
- It converts a real Spotify Streaming History JSON export into a multi-page
  interactive report (summary -> horoscope -> MBTI-style type -> aura heatmap).
- Custom rule systems (horoscope/MBTI/aura) and multi-page UI are designed by me.
- AI assistance was used to:
  (a) brainstorm additional horoscope/MBTI/aura categories and descriptions
  (b) suggest structure for heatmap + session-based multi-page Flask navigation
- I reviewed, modified, and integrated the final logic, thresholds, and ordering.

[REQ 2] Inputs / Outputs
- Input: user uploads a Spotify JSON file via HTML form (route: /upload).
- Output: computed stats + chart images + multi-page personality results.

[REQ 2] Logic
- Major tasks are broken into functions:
  load_streaming_history(), compute_basic_stats(), make_top_artists_chart(),
  generate_horoscope(), generate_mbti_style(), generate_aura().

[REQ 2] Data Types
- Uses:
  pandas DataFrame for analysis,
  dictionaries for summaries and personality outputs,
  lists of tuples for top artists,
  numpy arrays for plotting positions and heatmap calculations.

[REQ 2] Error Handling
- Handles missing file selection, bad file format, missing columns, missing timestamps.
- Uses safe fallbacks for missing columns and redirects if session is empty.

[REQ 2] Class Topics
- Data analysis: pandas groupby, value_counts, pivot_table, datetime parsing
- Statistical charts: matplotlib bar chart + heatmap
- File I/O: user uploads JSON -> parsed into DataFrame
- Web pages / Web app: Flask routes + Jinja templates + multi-page workflow

[REQ 2] Stretch Goal
- Session-based multi-page state management:
  storing computed results in Flask session to support multiple pages without reprocessing.
- Time-series heatmap visualization (day-of-week x hour) using pivot_table + imshow.
"""

app = Flask(__name__)
# Flask requires a secret key to securely store session data (such as summary stats, horoscope results, etc.) between pages.
# For this class project, a simple hardcoded key is sufficient.
# In a real production app, this would be a secure, hidden value.
app.secret_key = "change-this-for-production"

# Determine the absolute path to the directory containing this file (app.py).
# This ensures file paths work correctly no matter where the program is run from.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Define the path to the "static" folder, which Flask uses to serve images
# such as the top artists bar chart and the aura heatmap.
STATIC_DIR = os.path.join(BASE_DIR, "static")
# Create the static directory if it does not already exist.
# exist_ok=True prevents errors if the folder is already present.
os.makedirs(STATIC_DIR, exist_ok=True)

# Load streaming history into a DataFrame
def load_streaming_history(file_storage):
    """
    Reads an uploaded Spotify Streaming History JSON file into a pandas DataFrame
    and normalizes column names so the rest of the program can work consistently.

    Spotify exports streaming history in multiple formats depending on the year
    and export type. This function detects which version the user uploaded and
    adapts automatically instead of assuming fixed column names.

    NOTE: AI was used to help identify common Spotify JSON schema differences.
    """
    # Read JSON directly into a DataFrame (allows us to analyze, group, and summarize the data)
    df = pd.read_json(file_storage)

    # Normalize ms played duration column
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

    # Normalize timestamp column (time-of-day analysis, date ranges, and aura generation)
    if "ts" in df.columns:
        time_col = "ts"
    elif "endTime" in df.columns:
        time_col = "endTime"
    else:
        time_col = None

    return df, ms_col, track_col, artist_col, time_col


# Basic stats and listening habit summary
def compute_basic_stats(df, ms_col, track_col, artist_col, time_col):
    """
    This function turns the raw Spotify listening data into:
      1) a summary dictionary (easy to display in HTML templates)
      2) a top_artists list for a chart and list display

    Inputs:
      - df: pandas DataFrame built from the uploaded JSON
      - ms_col: name of the play-duration column (milliseconds)
      - track_col: name of the track column (may be None if file doesn't include it)
      - artist_col: name of the artist column (may be None if file doesn't include it)
      - time_col: name of the timestamp column (may be None if file doesn't include it)
    """
    # Total plays is the number of rows (each row represents one playback event)
    total_plays = len(df)
    # Spotify stores duration in milliseconds, so divide by 60000 to convert to minutes.
    # If the file is empty, safely return 0
    total_minutes = df[ms_col].sum() / 60000.0 if total_plays > 0 else 0.0
    total_minutes = round(total_minutes, 1)

    # First track played: Only works if the file includes both track and artist columns.
    # If not, we display a fallback message instead of crashing.
    if total_plays > 0 and track_col and artist_col:
        first_track = f"{df.iloc[0][track_col]} by {df.iloc[0][artist_col]}"
    else:
        first_track = "Unknown (columns not found in file)"

    # Top artists by minutes listened: Group rows by artist -> sum msPlayed -> sort descending
    # Then keep the top 5 for display and for the bar chart.
    top_artists = []
    top_artist_name = "N/A"
    top_artist_minutes = 0.0
    if artist_col:
        artist_time = (
            df.groupby(artist_col)[ms_col] # Group by artist
            .sum() # Total ms listened per artist
            .sort_values(ascending=False) # Highest first
        )
        # Build a list of (artist, minutes) for the top 5 artists
        for name, ms_total in artist_time.head(5).items():
            minutes = round(ms_total / 60000.0, 1)
            top_artists.append((name, minutes))
        # Save the #1 artist separately for a quick "Top artist" line
        if len(artist_time) > 0:
            top_artist_name = artist_time.index[0]
            top_artist_minutes = round(artist_time.iloc[0] / 60000.0, 1)

    # Variety metrics: How many different tracks were played (unique count), compared to total plays (rows)
    if track_col:
        unique_tracks = df[track_col].nunique()
    else:
        unique_tracks = 0
    # Variety score: unique_tracks / total_plays
    # Higher value = more variety (less repeating the same songs)
    variety_score = round(unique_tracks / total_plays, 3) if total_plays > 0 else 0.0


    # Top 10 tracks share: Count how often each track appears -> take top 10 -> sum them
    # Then divide by total plays to see how concentrated listening is.
    if track_col:
        track_counts = (
            df[track_col].value_counts().sort_values(ascending=False)
        )
        top10_total = track_counts.head(10).sum()
        top10_share = round(top10_total / total_plays, 3) if total_plays > 0 else 0.0
    else:
        top10_share = 0.0

    # Time-of-day listening pattern + date range: Only possible if we have timestamp data.
    listening_most = "unknown"
    date_range_title = "Unknown"
    date_detail = "Date information not available in this file."

    if time_col:
        # Convert timestamps into pandas datetime objects
        dt = pd.to_datetime(df[time_col])

        # Extract hour of day (0–23) for each play
        hours = dt.dt.hour
        # Convert ms played into minutes for each row, so we can sum minutes by time-of-day group.
        minutes_played = df[ms_col] / 60000.0
        # Bucket each hour into a simple day-part label
        def bucket(h):
            if 5 <= h < 12:
                return "morning"
            elif 12 <= h < 17:
                return "afternoon"
            elif 17 <= h < 22:
                return "evening"
            else:
                return "late night"
        # Apply bucketing to every row and sum minutes per bucket
        daypart = hours.apply(bucket)
        dp_minutes = minutes_played.groupby(daypart).sum()
        # Pick the bucket with the highest total minutes
        if len(dp_minutes) > 0:
            listening_most = dp_minutes.idxmax()

        # Find the earliest and latest timestamps in the file
        first_dt = dt.min()
        last_dt = dt.max()

        # Build a title label:
        # If data is only from one year -> "2025"
        # If it spans years -> "2024-2025"
        if first_dt.year == last_dt.year:
            # Single year
            date_range_title = str(first_dt.year)
        else:
            # Multiple years, example 2024-2025
            date_range_title = f"{first_dt.year}-{last_dt.year}"
        # Build a readable date detail string for the page
        first_date_str = first_dt.strftime("%Y-%m-%d")
        last_date_str = last_dt.strftime("%Y-%m-%d")
        date_detail = f"From {first_date_str} to {last_date_str}"

    # Simple repeat behavior text:
    # Use top10_share as a quick indicator of repetition vs exploration.
    if top10_share > 0.3:
        repeat_text = "You replay your favorite songs a lot."
    elif top10_share > 0.15:
        repeat_text = "You balance favorites with a decent amount of exploration."
    else:
        repeat_text = "You tend to explore lots of different tracks."
    # Package everything into a dictionary so it can be stored in session
    # and passed easily to HTML templates (Jinja).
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



# Generate a horizontal bar chart showing the user's top artists
def make_top_artists_chart(top_artists):
    """
    Takes a list of (artist, minutes_listened) tuples and creates
    a horizontal bar chart visualizing the top artists.

    The chart is saved as an image file in the static directory
    so it can be displayed on a Flask web page.
    """
    # If no artist data exists, skip chart creation to avoid errors
    if not top_artists:
        return None
    # Separate the artist names and listening minutes into two lists
    # Matplotlib requires values and labels to be provided separately
    artists = [a for a, _ in top_artists]
    minutes = [m for _, m in top_artists]

    # Create a Matplotlib figure and axis object
    # figsize controls how large the chart appears on the webpage
    fig, ax = plt.subplots(figsize=(6, 4))
    # Create evenly spaced positions for each artist on the y-axis
    y_pos = np.arange(len(artists))

    # Draw a horizontal bar chart
    ax.barh(y_pos, minutes, color="#B2B0E8")  # bluish pastel

    # Label the y-axis with artist names
    ax.set_yticks(y_pos)
    ax.set_yticklabels(artists)

    # Add axis label and chart title for clarity
    ax.set_xlabel("Minutes listened")
    ax.set_title("Your Top Artists")

    # Invert the y-axis so the top artist appears at the top
    ax.invert_yaxis()

    # Build the output file path inside the static folder
    out_path = os.path.join(STATIC_DIR, "top_artists.png")

    # Adjust layout so labels are not cut off and save the image to disk
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")

    # Close the figure to free memory
    plt.close(fig)

    return "top_artists.png"


# Generate a rule-based "music horoscope" from listening behavior
def generate_horoscope(summary):
    """
    Assigns a music horoscope based on patterns found in the user's
    Spotify streaming history JSON file.

    This function uses:
      - variety_score: how many unique tracks vs total plays
      - top10_share: how concentrated listening is around favorites
      - listening_most: time of day the user listens most

    This logic-based system was designed with assistance from AI
    to help structure meaningful, non-random rules.
    """
    variety = summary["variety_score"]
    when = summary["listening_most"]
    top10 = summary["top10_share"]

    # Late-night listeners with low variety
    if when == "late night" and variety < 0.20:
        sign = "Midnight Comfort"
        text = (
            "You are in your Midnight Comfort era. You replay emotional or familiar tracks "
            "late at night, using music to process feelings and unwind."
        )

    # Late-night listeners with higher variety
    elif when == "late night" and variety >= 0.20:
        sign = "Moonlight Explorer"
        text = (
            "You are in a Moonlight Explorer era. Most of your listening happens after dark, "
            "and you jump between moods and genres while you stay up."
        )

    # Daytime listeners with high variety
    elif when in ("morning", "afternoon") and variety >= 0.25:
        sign = "Solar Vibes"
        text = (
            "You are in your Solar Vibes era. You listen during the day, mix in different energies, "
            "and use music to keep you focused and upbeat."
        )

    # Morning listeners with strong routines
    elif when == "morning" and variety < 0.15 and top10 >= 0.25:
        sign = "Dawn Drifter"
        text = (
            "You are in your Dawn Drifter era. You start the day with a reliable set of favorites, "
            "like a personal soundtrack that helps you wake up and lock in."
        )

    # Morning listeners who explore
    elif when == "morning" and variety >= 0.15 and top10 < 0.25:
        sign = "Sunrise Sampler"
        text = (
            "You are in your Sunrise Sampler era. Your mornings are for trying different sounds, "
            "setting the tone with fresh picks instead of one fixed routine."
        )

    # Afternoon listeners with strong routines
    elif when == "afternoon" and variety < 0.18 and top10 >= 0.25:
        sign = "Golden Routine"
        text = (
            "You are in your Golden Routine era. Afternoon listening is all about consistency, "
            "a repeatable vibe that keeps you steady through the middle of the day."
        )

    # Afternoon listeners with balanced exploration
    elif when == "afternoon" and 0.18 <= variety < 0.28 and top10 < 0.25:
        sign = "Daylight Blend"
        text = (
            "You are in your Daylight Blend era. You mix some comfort tracks with enough variety "
            "to keep things interesting, especially during the day."
        )

    # Evening listeners who favor comfort
    elif when == "evening" and top10 >= 0.25 and variety < 0.22:
        sign = "Golden Hour Reset"
        text = (
            "You are in your Golden Hour Reset era. Evening listening is your reset button, "
            "returning to favorites that help you decompress and recharge."
        )

    # Evening listeners with high variety
    elif when == "evening" and variety >= 0.22 and top10 < 0.25:
        sign = "Night Drive Mix"
        text = (
            "You are in your Night Drive Mix era. Evenings are for switching moods and styles, "
            "like you're curating a soundtrack for whatever the night turns into."
        )

    # Fallback case
    else:
        sign = "Balanced Orbit"
        text = (
            "You are in a Balanced Orbit era. Your listening is spread across times and moods "
            "without leaning too hard in one direction."
        )

    # Return horoscope as a dictionary for template rendering
    return {"sign": sign, "text": text}

# Generate an MBTI-inspired listener type based on listening behavior
def generate_mbti_style(summary):
    """
    Assigns an MBTI-style listener label using listening patterns
    derived from the uploaded Spotify JSON file.

    The classification is based on:
      - variety_score: how exploratory the listener is
      - top10_share: how much the listener replays favorites
      - listening_most: time of day they listen most

    This MBTI-style system is a metaphorical classification, not a
    psychological assessment. AI was used to help brainstorm category
    structures.
    """
    variety = summary["variety_score"]
    top10_share = summary["top10_share"]
    when = summary["listening_most"]

    # Categorize exploration level based on variety score
    explorer = variety >= 0.25 # Frequent exploring
    moderate = 0.15 <= variety < 0.25 # Balanced listening
    comfort = variety < 0.15 # Strong preference for familiar tracks

    # Categorize replay behavior based on top-10 concentration
    revisits_heavy = top10_share >= 0.25
    revisits_medium = 0.15 <= top10_share < 0.25
    revisits_low = top10_share < 0.15

    # High exploration with very low replay
    if explorer and revisits_low:
        mbti = "ENFP-like listener"
        desc = (
            "Curious and mood-driven. You explore a lot and avoid getting stuck on the same few tracks."
        )

    # High exploration with strong favorites
    elif explorer and revisits_heavy:
        mbti = "ESFP-like listener"
        desc = (
            "High-energy and social. You try new music but still keep a strong rotation of favorites."
        )

    # High exploration with moderate replay
    elif explorer and revisits_medium:
        mbti = "ENTP-like listener"
        desc = (
            "Experimental and fast-moving. You jump between sounds, but you also keep a few staples in the mix."
        )

    # Balanced variety with late-night listening
    elif moderate and when == "late night":
        mbti = "ISFP-like listener"
        desc = (
            "Reflective and vibe-focused. Your late-night listening follows mood, and you balance comfort with discovery."
        )

    # Balanced variety with evening listening
    elif moderate and when == "evening":
        mbti = "INFJ-like listener"
        desc = (
            "Intentional and atmosphere-driven. You pick music to match the moment, especially as the day winds down."
        )

    # Balanced variety during daytime with low replay
    elif moderate and when in ("morning", "afternoon") and revisits_low:
        mbti = "ENFJ-like listener"
        desc = (
            "Uplifting and organized. You keep your daytime soundtrack fresh and use music to shape your energy."
        )

    # Comfort listener with heavy replay late at night
    elif comfort and revisits_heavy and when == "late night":
        mbti = "INFP-like listener"
        desc = (
            "Emotionally attached and reflective. You replay meaningful tracks late at night and stick with what resonates."
        )

    # Comfort listener with heavy replay during the day
    elif comfort and revisits_heavy and when in ("morning", "afternoon"):
        mbti = "ISTJ-like listener"
        desc = (
            "Reliable and routine-based. You know what you like and return to it consistently, especially during the day."
        )

    # Comfort listener with moderate replay in the evening
    elif comfort and revisits_medium and when == "evening":
        mbti = "ISFJ-like listener"
        desc = (
            "Comfort-first and steady. You lean familiar, but you still rotate enough to keep the vibe warm and fresh."
        )

    # Fallback case to ensure every user gets a result
    else:
        mbti = "INTJ-like listener"
        desc = (
            "Deliberate and pattern-focused. Your listening has structure, and you return to favorites with intention."
        )

    return {"type": mbti, "description": desc}


# Aura heatmap from day-of-week vs hour
def generate_aura(df, ms_col, time_col, listening_most):
    """
    Creates the "Mood Aura Map" in two parts:

    1) Visualization output (matplotlib heatmap)
       - Builds a 7x24 grid: day-of-week (rows) x hour-of-day (columns)
       - Each cell stores total minutes listened during that day/hour
       - Saves the heatmap image as static/aura.png

    2) Text output (aura name + description)
       - Uses rule-based metrics (night_share, weekend_share, concentration, spread)
       - Assigns a themed aura label and a short explanation

    I used AI-assisted brainstorming to help design and refine the set of aura categories and thresholds.
    """
    # If the JSON file doesn’t include a timestamp column, we can’t build a time-based heatmap.
    if not time_col:
        return None, None
    # Work on a copy so we don’t mutate the original DataFrame outside this function.
    df = df.copy()
    # Convert the timestamp column into actual datetime objects.
    # This lets us extract hour/day-of-week for analysis.
    df["dt"] = pd.to_datetime(df[time_col])
    # Day of week extracted from datetime:
    # 0 = Monday, 1 = Tuesday, ..., 6 = Sunday
    df["dow"] = df["dt"].dt.dayofweek
    # Hour of day extracted from datetime:
    # 0–23, which is 24-hour (military) time
    df["hour"] = df["dt"].dt.hour
    df["minutes"] = df[ms_col] / 60000.0

    # Build a pivot table to create a 7x24 grid:
    # rows: day of week (0–6)
    # cols: hour of day (0–23)
    # values: total minutes listened in each time cell
    pivot = (
        df.pivot_table(
            values="minutes", index="dow", columns="hour", aggfunc="sum", fill_value=0.0
        )
        # Ensure all 7 days exist even if user didn’t listen on some days
        .reindex(index=range(7), fill_value=0.0)
        # Ensure all 24 hours exist even if user didn’t listen during some hours
        .reindex(columns=range(24), fill_value=0.0)
    )

    # Convert pivot table into a NumPy array for plotting
    data = pivot.values

    # Create the heatmap using Matplotlib
    plt.figure(figsize=(10, 4))
    plt.imshow(data, aspect="auto", cmap="magma", origin="upper")

    plt.colorbar(label="Minutes listened")
    plt.xticks(range(0, 24, 3), [str(h) for h in range(0, 24, 3)])
    day_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    plt.yticks(range(7), day_labels)

    plt.xlabel("Hour of day")
    plt.ylabel("Day of week")
    plt.title("Your Listening Aura Map")

    # Save the heatmap image into Flask's /static folder
    aura_path = os.path.join(STATIC_DIR, "aura.png")
    plt.tight_layout()
    plt.savefig(aura_path, dpi=150)
    plt.close()

    # Total minutes listened in the dataset
    total_minutes = float(df["minutes"].sum())
    # If the file has almost no listening time, return a default “quiet” aura
    if total_minutes <= 0:
        return "Silent Mist Aura", "Your file shows almost no listening time, so your aura stays quiet and soft."

    # This identifies whether the user is heavily a late-night listener.
    night_mask = (df["hour"] >= 22) | (df["hour"] <= 4)
    night_share = float(df.loc[night_mask, "minutes"].sum()) / total_minutes

    # Weekend = Sat (5) + Sun (6)
    weekend_mask = df["dow"].isin([5, 6])
    weekend_share = float(df.loc[weekend_mask, "minutes"].sum()) / total_minutes

    # Concentration: strongest single cell / total
    max_cell = float(np.max(data)) if data.size else 0.0
    concentration = (max_cell / total_minutes) if total_minutes > 0 else 0.0

    # Spread: how many (day,hour) cells have listening
    active_cells = int(np.sum(data > 0))

    if weekend_share >= 0.60 and night_share >= 0.40:
        aura_name = "Afterhours Weekend Aura"
        aura_desc = (
            "Your listening peaks on weekends and leans late-night, like you save your biggest moods "
            "for when the week finally lets go."
        )

    elif night_share >= 0.55 and concentration >= 0.08:
        aura_name = "Midnight Wave Aura"
        aura_desc = (
            "You’re strongly night-coded and fairly routine about it. Your aura builds a consistent "
            "late-night glow, like a personal soundtrack you return to."
        )

    elif night_share >= 0.55:
        aura_name = "Moonlit Drift Aura"
        aura_desc = (
            "Most of your listening lives after dark. Your aura feels reflective and shifting, like you "
            "use music to process the day and reset."
        )

    elif weekend_share >= 0.60:
        aura_name = "Weekend Radiance Aura"
        aura_desc = (
            "Your aura brightens most on weekends. You listen more when you have freedom, time, and space "
            "to pick what matches your mood."
        )

    elif listening_most == "morning":
        aura_name = "Sunrise Spark Aura"
        aura_desc = (
            "Your aura is strongest in the morning. You use music to jump-start your day and set your pace "
            "before everything gets busy."
        )

    elif listening_most == "afternoon":
        aura_name = "Daylight Pulse Aura"
        aura_desc = (
            "Your aura runs best mid-day. You lean on music as steady background energy, like fuel for focus "
            "and momentum."
        )

    elif listening_most == "evening":
        aura_name = "Golden Hour Glow Aura"
        aura_desc = (
            "Your aura peaks in the evening. You use music to transition out of the day and into your own space, "
            "like a soft reset."
        )

    elif concentration >= 0.10:
        aura_name = "Routine Rune Aura"
        aura_desc = (
            "Your aura is highly concentrated in a specific time window. That usually means you have a strong "
            "listening routine, almost like a ritual."
        )

    elif active_cells >= 120:
        aura_name = "Prismatic Scatter Aura"
        aura_desc = (
            "Your listening is spread across many days and hours. Your aura is colorful and unpredictable, like you "
            "pick music based on the moment instead of a schedule."
        )

    else:
        aura_name = "Floating Spectrum Aura"
        aura_desc = (
            "Your listening is balanced across the week without one extreme pattern. Your aura shifts naturally, "
            "mixing routine and spontaneity."
        )

    return aura_name, aura_desc


# ROUTES:
# These routes control the "multi-page flow" of the web app:
# Home (upload) -> Summary -> Horoscope -> MBTI -> Aura
@app.route("/", methods=["GET"])
def home():
    """
    Simple landing page where the user uploads their Spotify JSON file.
    """
    return render_template("home.html")


@app.route("/upload", methods=["POST"])
def upload():
    """
    - Receives the uploaded JSON file from the HTML form on home.html
    - Reads the JSON into pandas, computes all stats, generates charts,
      and stores results into Flask's session so other pages can display them.
    """
    file = request.files.get("history_file")
    # Error handling: user clicked submit without selecting a file
    if not file or file.filename == "":
        # Re-render home with a simple error message
        return render_template("home.html", error_msg="Please choose a JSON file first.")
    # Try to load the JSON safely and detect the correct column names
    try:
        df, ms_col, track_col, artist_col, time_col = load_streaming_history(file)
    except Exception as e:
        # If parsing fails or required columns are missing, show an error on the home page
        return render_template(
            "home.html",
            error_msg=f"Could not read this file as Spotify Streaming History: {e}",
        )

    # Compute summary statistics 
    summary, top_artists = compute_basic_stats(
        df, ms_col, track_col, artist_col, time_col
    )

    # Build the top artists chart and save it into /static so HTML can display it
    top_artists_image = make_top_artists_chart(top_artists)

    # Generate the "personality-style" outputs from the computed summary metrics
    horoscope = generate_horoscope(summary)
    mbti = generate_mbti_style(summary)

    # Generate aura heatmap image + assign aura name/description based on listening patterns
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

    # Redirect to the first results page (summary)
    return redirect(url_for("summary_page"))


@app.route("/summary", methods=["GET"])
def summary_page():
    """
    - Displays the basic listening stats + top artists list/chart.
    - Pulls data from the session (generated during /upload).
    """
    summary = session.get("summary")
    top_artists = session.get("top_artists", [])
    top_artists_image = session.get("top_artists_image")
    # If user tries to open /summary directly without uploading, send them home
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
    - Displays the assigned music horoscope (rule-based).
    - Uses session data created during upload.
    """
    horoscope = session.get("horoscope")
    summary = session.get("summary")
    # If missing session data, user probably didn't upload yet
    if not horoscope or not summary:
        return redirect(url_for("home"))

    return render_template("horoscope.html", horoscope=horoscope, summary=summary)


@app.route("/mbti", methods=["GET"])
def mbti_page():
    """
    - Displays the MBTI-style listener type (rule-based).
    - Uses session data created during upload.
    """
    mbti = session.get("mbti")
    summary = session.get("summary")

    if not mbti or not summary:
        return redirect(url_for("home"))

    return render_template("mbti.html", mbti=mbti, summary=summary)


@app.route("/aura", methods=["GET"])
def aura_page():
    """
    - Displays the aura heatmap image + the assigned aura name/description.
    - Uses session values created during upload.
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

# Run the Flask app
if __name__ == "__main__":
    # Run the app in debug mode for easier development and error tracing
    app.run(debug=True)
