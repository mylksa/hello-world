# Assignment 3 - Building a Quiz Game
# Name: Amanda Nguyen
# Date: 11/14/2025
# Required requirements implemented:
# 1. Persistent User Identification and History
# - Uses session cookies to remember username and store prior quiz runs.
# 9. Question Review and Explanation
# - Immediate feedback page shows correct answer and explanation.
# - Final results page includes a full review table with explanations.
# Extra credit implemented:
# 2.  Leaderboard System
# - Stores all quiz attempts in scores.json.
# - Leaderboard displays each user’s single best score (top 10 overall).
# 8. Progress Bar
# - Progress bar fills proportionally as the user advances through the quiz.
# Partially implemented requirements:
# 7. Interactive Visual Feedback
# - Green “Correct” and red “Incorrect” indicators are shown (no animations).

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json
import random
import os
import time

app = Flask(__name__)
app.secret_key = "change-me-in-production"  # Enables secure session cookies (Req 1)

# File paths for data storage (Req 4)
QUESTIONS_FILE = "questions.json"
SCORES_FILE = "scores.json"

# How many questions per quiz run
NUM_QUESTIONS_PER_QUIZ = 5

# Load questions from JSON
def load_questions():
    # Open questions.json and parse its JSON into a dict
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# Load all scores from JSON; return list, falling back to [] if file missing/corrupt
def load_scores():
    if not os.path.exists(SCORES_FILE):
        return []  # No file yet, start with empty scoreboard
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []  # Defensive: bad JSON -> treat as no scores

# Save scores to JSON atomically (write tmp then replace) to avoid partial writes (Req 4/7)
def save_scores(scores_list):
    tmp = SCORES_FILE + ".tmp"  # Write to a temp file first
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(scores_list, f, ensure_ascii=False, indent=2)
    os.replace(tmp, SCORES_FILE)  # Replace real file in one step

# Prepare a randomized quiz block (shuffle questions and options).
def prepare_quiz_block(all_qs, n):
    items = list(all_qs.items())  # Convert dict to list of (question, value)
    random.shuffle(items)  # Shuffle order of questions
    items = items[:min(n, len(items))]  # Trim to n or less if not enough questions

    quiz = []
    for qtext, raw in items:
        # Normalize to {options: [...], explanation: str|None}
        if isinstance(raw, dict):
            options = raw.get("options", [])
            explanation = raw.get("explanation")
        else:
            options = list(raw)  # Legacy: raw is the list of options
            explanation = None  # No explanation provided

        shuffled = random.sample(options, len(options))  # Shuffle options
        quiz.append({
            "question": qtext,
            "options": shuffled,
            "correct": options[0],  # By convention: first option in file is correct
            "explanation": explanation  # May be None for legacy items
        })
    return quiz

# Landing page: ask name (first visit), show welcome back + history (Req 1), show leaderboard
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()  # Get posted name and strip whitespace
        if not name:
            # Re-render with a friendly validation message (Req 7)
            return render_template("index.html", need_name_msg="Please enter your name.")
        session["username"] = name  # Persist user identity in session (Req 1)
        session.setdefault("history", [])  # Ensure we have a history list
        return redirect(url_for("home"))  # Reload home to show welcome and history

    username = session.get("username")  # Read username from session if present
    scores = load_scores()  # Load persisted scores from file

    # User history: all attempts by the logged-in user (for the "welcome back" area)
    user_history = [s for s in scores if s.get("name") == username] if username else []

    # Build a dictionary of best scores per user for the leaderboard.
    # This logic was generated using ChatGPT with the prompt:
    # “Modify the leaderboard so each user appears only once and only their highest score is shown.”
    # Key = user name, value = their best score record.
    best_by_user = {}
    for s in scores:
        name = s.get("name", "Player")  # Default name if missing
        score_val = s.get("score", 0)  # Score value for this record

        # If we have never seen this user, or this score is higher than their stored best,
        # update the best entry for that user.
        if name not in best_by_user or score_val > best_by_user[name].get("score", 0):
            best_by_user[name] = s

    # Convert best_by_user dict values into a list and sort by score descending.
    # This ensures each user appears at most once in the leaderboard.
    leaderboard_entries = list(best_by_user.values())
    top10 = sorted(
        leaderboard_entries,
        key=lambda s: s.get("score", 0),  # Sort primarily by score
        reverse=True
    )[:10]  # Only keep top 10 users

    return render_template(
        "index.html",
        username=username,
        user_history=user_history,
        leaderboard=top10
    )

# Start a new quiz session (randomizes questions; resets run state)
@app.route("/start", methods=["POST"])
def start():
    all_qs = load_questions()  # Load entire bank
    quiz = prepare_quiz_block(all_qs, NUM_QUESTIONS_PER_QUIZ)  # Get randomized subset
    session["quiz"] = quiz  # Store full quiz in session
    session["idx"] = 0  # Current question index (0-based)
    session["score"] = 0  # Running score for this attempt
    session["answers"] = []  # Store per-question answers for review (Req 9)
    session["start_ts"] = time.time()  # Save start time to compute total time
    return redirect(url_for("quiz"))  # Go to the first question page

# Show current question OR process submitted answer; provide immediate feedback.
@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    quiz = session.get("quiz")  # Retrieve quiz from session
    idx = session.get("idx", 0)  # Current index; default 0
    score = session.get("score", 0)  # Current score; default 0

    if not quiz:
        return redirect(url_for("home"))  # Defensive: if no quiz started, go home

    if request.method == "POST":
        selected = request.form.get("answer")  # Read selected radio button value
        if not selected:
            # Re-render the same question with a friendly message (Req 7)
            # Compute progress percent: how many completed before submitting current
            progress = int(((idx) / len(quiz)) * 100) if len(quiz) else 0
            # Return the same template with validation_msg shown
            return render_template("quiz.html",
                                   qnum=idx + 1, # Human-readable question number (1-based)
                                   total=len(quiz),  # Total questions in this run
                                   question=quiz[idx]["question"],  # Question text
                                   options=quiz[idx]["options"],  # Option list in shuffled order
                                   progress=progress,  # Progress bar fill based on idx
                                   validation_msg="Please select an option before submitting.")

        correct = quiz[idx]["correct"]  # The correct answer for this question
        is_correct = (selected == correct)  # True/False comparison against correct
        if is_correct:
            score += 1  # Increment score for correct answer
            session["score"] = score  # Persist updated score in session

        # Look up explanation for this question (may be None if not provided in JSON)
        explanation = quiz[idx].get("explanation")  # Store explanation for both feedback + review

        # Save for review screen (Req 9): question, user choice, correct, explanation
        session["answers"].append({
            "question": quiz[idx]["question"],  # Store question text
            "selected": selected,  # Store what the user chose
            "correct": correct,  # Store the correct option
            "explanation": explanation  # Store explanation
        })

        # If this was the last question, stop the timer now and store final elapsed time.
        # This block was generated using ChatGPT when prompted:
        # “Stop the timer as soon as the user submits the last answer so the time does not continue increasing.”
        # The logic below freezes the elapsed time by calculating it immediately after the final answer is submitted.
        # We compare idx (0-based) with len(quiz) - 1 (index of last question).
        if idx == len(quiz) - 1:
            start_ts = session.get("start_ts")  # Retrieve quiz start timestamp from session
            try:
                elapsed = time.time() - float(start_ts)  # Compute total time up to this answer
            except Exception:
                elapsed = 0.0  # Fallback to 0 if timestamp is missing/bad
            session["elapsed"] = round(elapsed, 2)  # Store final time in session so it no longer grows

        session["idx"] = idx + 1  # Advance to next question index

        # Show immediate feedback page with what they picked and whether it was correct
        return render_template(
            "question_result.html",
            question=quiz[idx]["question"],  # Still refer to current q by idx
            selected=selected,  # Echo user selection
            correct=correct,  # Show correct answer
            is_correct=is_correct,  # Controls green/red message
            explanation=explanation  # Pass explanation to template for real-time feedback
        )

    # GET: if we’ve answered all questions, go to result page
    if idx >= len(quiz):
        return redirect(url_for("result"))

    # Compute progress percent: questions completed so far
    progress = int(((idx) / len(quiz)) * 100) if len(quiz) else 0
    # Render current question page
    return render_template("quiz.html",
                           qnum=idx + 1,  # 1-based question number for UI
                           total=len(quiz),  # Total questions for UI
                           question=quiz[idx]["question"],  # The question text
                           options=quiz[idx]["options"],  # Shuffled options list
                           progress=progress)  # Progress bar fill value (Extra credit 8)

# Final results: persist score, keep session history, and show review with explanations (Req 1, 6, 9)
@app.route("/result")
def result():
    quiz = session.get("quiz")  # If user jumped here without a quiz, guard
    if not quiz:
        return redirect(url_for("home"))

    total = len(quiz)  # Questions count for this run
    score = session.get("score", 0)  # Final score pulled from session
    username = session.get("username") or "Player"  # Default name if none set

    # Compute elapsed time; be defensive about types
    # Compute elapsed time; prefer the stored final elapsed if it exists
    stored_elapsed = session.get("elapsed")  # This is set when the last answer is submitted
    if stored_elapsed is not None:
        elapsed = stored_elapsed  # Use the frozen time so it does not grow
    else:
        # Fallback: compute from start_ts if for some reason elapsed wasn't set
        try:
            elapsed = round(time.time() - float(session.get("start_ts", time.time())), 2)
        except Exception:
            elapsed = 0.0

    # Persist this run’s score into scores.json (Req 4)
    scores = load_scores()
    scores.append({
        "name": username,  # Player identity (Req 1 persistence)
        "score": int(score),  # Final score as int
        "total": int(total),  # Total questions as int
        "time": elapsed,  # Elapsed seconds for performance feedback
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")  # When this run completed
    })
    save_scores(scores)  # Write out to JSON (atomic save)

    # Keep a lightweight in-session history (shown on home page; Req 1)
    session.setdefault("history", [])
    session["history"].append({"score": score, "total": total, "time": elapsed})

    answers = session.get("answers", [])  # For Req 9: review with explanations

    # Clear per-run state so "Back to Home" is clean; keep username/history
    for k in ("quiz", "idx", "score", "answers", "start_ts", "elapsed"):
        session.pop(k, None)

    # Render results with review table including explanations (Req 9)
    return render_template("result.html",
                           username=username,
                           score=score,
                           total=total,
                           time_taken=elapsed,
                           answers=answers)

# Minimal API endpoint to fetch the current question JSON (helps testing; Req 5)
@app.route("/api/question", methods=["GET"])
def api_question():
    quiz = session.get("quiz")
    idx = session.get("idx", 0)
    if not quiz:
        return jsonify({"error": "no_active_quiz"}), 400
    if idx >= len(quiz):
        return jsonify({"done": True}), 200
    q = quiz[idx]
    # Return question/options but no answer to avoid cheating
    return jsonify({
        "index": idx,
        "total": len(quiz),
        "question": q["question"],
        "options": q["options"]
    })

# Utility route: clear stored username/history (useful for demo/testing Req 1)
@app.route("/reset_user")
def reset_user():
    for k in ("username", "history"):
        session.pop(k, None)
    return redirect(url_for("home"))

# Boot the app; ensure scores file exists to avoid first-write issues
if __name__ == "__main__":
    if not os.path.exists(SCORES_FILE):
        save_scores([])  # Create an empty scores.json file
    app.run(debug=True)