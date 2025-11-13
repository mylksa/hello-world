# ex4_quiz_skeleton.py
# Skeleton Flask version of my Assignment 1 quiz game

from flask import Flask, render_template, request, redirect, url_for, session
import json
import random

app = Flask(__name__)

# NOTE: For a real app this should be a secret and not hard-coded.
# Here it's just to make Flask sessions work for the skeleton.
app.secret_key = "change-me-in-real-app"

# --- Load questions from the same JSON used in Assignment 1 ---

with open("questions2.json", "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)
    # In Assignment 1, QUESTIONS was a dict: { question_text: [answers..., maybe media_path] }


def prepare_questions_for_web():
    """
    Convert QUESTIONS dict into a list of question keys and
    shuffle them (like in the console version).

    For the skeleton, we just store the question text list in the session
    and look up answers from QUESTIONS when needed.
    """
    question_texts = list(QUESTIONS.keys())
    random.shuffle(question_texts)
    return question_texts


@app.route("/")
def home():
    """
    Start page for the web quiz.
    Shows a simple welcome message and a 'Start Quiz' button.
    """
    return render_template("quiz_home.html")


@app.route("/start")
def start_quiz():
    """
    Initialize quiz state in the session and redirect to the first question.
    This is the web equivalent of the setup work in main().
    """
    question_order = prepare_questions_for_web()
    session["question_order"] = question_order
    session["current_index"] = 0
    session["score"] = 0

    return redirect(url_for("question"))


@app.route("/question", methods=["GET", "POST"])
def question():
    """
    Display the current question and handle the submitted answer.

    This is just a skeleton:
    - It assumes the first answer in the list is the correct one (same as Assignment 1).
    - It ignores timing, bonus points, images, and CSV scores for now.
    """
    # Make sure we actually have quiz state
    question_order = session.get("question_order")
    current_index = session.get("current_index", 0)
    score = session.get("score", 0)

    if not question_order or current_index >= len(question_order):
        # No questions or we're done
        return redirect(url_for("results"))

    # Get current question text and answer choices
    question_text = question_order[current_index]
    alternatives = QUESTIONS[question_text][:]  # copy the list

    # In Assignment 1, the last item might be a media path like 'media/...'
    # For the skeleton, we will just ignore media and treat everything as text.
    if isinstance(alternatives[-1], str) and alternatives[-1].startswith("media/"):
        alternatives = alternatives[:-1]

    correct_answer = alternatives[0]

    # Shuffle choices for display
    shuffled_choices = random.sample(alternatives, len(alternatives))

    if request.method == "POST":
        # Get answer from form
        chosen = request.form.get("choice")

        # Very simple scoring: +1 if they chose the correct text
        if chosen == correct_answer:
            score += 1

        # Update session
        session["score"] = score
        session["current_index"] = current_index + 1

        # Move to next question or results
        if session["current_index"] >= len(question_order):
            return redirect(url_for("results"))
        else:
            return redirect(url_for("question"))

    # GET: render the question page
    return render_template(
        "quiz_question.html",
        question_number=current_index + 1,
        total_questions=len(question_order),
        question_text=question_text,
        choices=shuffled_choices,
    )


@app.route("/results")
def results():
    """
    Final results page for the skeleton quiz.
    In the full version, this could also show best scores, times, etc.
    """
    question_order = session.get("question_order", [])
    score = session.get("score", 0)

    total_questions = len(question_order)

    return render_template(
        "quiz_results.html",
        score=score,
        total_questions=total_questions,
    )


if __name__ == "__main__":
    app.run(debug=True)
