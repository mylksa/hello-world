# Assignment 1
# Name: Amanda Nguyen
# Date: 10/14/2025

# Import ascii_lowercase to label multiple-choice options as a, b, c, etc.
from string import ascii_lowercase

# Import random so we can shuffle the order of questions and choices
import random

# Import json to read the quiz questions from an external JSON file
import json

# Import os to check for image files in the 'media' folder
import os

# Import time to measure how quickly users answer (for bonus points)
import time

# Import csv to read and write user scores to 'scores.csv'
import csv

# Import Tkinter and Pillow to display images in a small popup window
# (Install Pillow if not already installed: python3 -m pip install pillow)
import tkinter as tk
from PIL import Image, ImageTk


# This loads all quiz questions from the JSON file into memory.
# Each question has multiple choices and may include an image path.
question_file = open('questions2.json', 'r', encoding='utf-8')
QUESTIONS = json.load(question_file)
question_file.close()

# This keeps track of the currently open image window (so we can close it later).
media_window = None


# This function calculates how many bonus points a user earns based on answer time.
def compute_bonus(elapsed_seconds):
    # If answered within 5 seconds, award 3 bonus points
    if elapsed_seconds <= 5:
        return 3
    # If answered within 10 seconds, award 2 bonus points
    elif elapsed_seconds <= 10:
        return 2
    # If answered within 15 seconds, award 1 bonus point
    elif elapsed_seconds <= 15:
        return 1
    # Otherwise, no bonus points
    else:
        return 0


# This function runs automated tests to make sure compute_bonus() works correctly.
def test_compute_bonus():
    # These assertions verify that each time range gives the correct number of bonus points.
    assert compute_bonus(2) == 3, "Test 1 failed: 2s did not give +3 bonus"
    assert compute_bonus(5) == 3, "Test 2 failed: 5s did not give +3 bonus"
    assert compute_bonus(7) == 2, "Test 3 failed: 7s did not give +2 bonus"
    assert compute_bonus(10) == 2, "Test 4 failed: 10s did not give +2 bonus"
    assert compute_bonus(12) == 1, "Test 5 failed: 12s did not give +1 bonus"
    assert compute_bonus(15) == 1, "Test 6 failed: 15s did not give +1 bonus"
    assert compute_bonus(18) == 0, "Test 7 failed: 18s did not give +0 bonus"


# This function prints out the quiz rules and scoring system to the user.
def show_instructions():
    print("\n" + "=" * 80)
    print("QUIZ TIME!".center(80))
    print("=" * 80)
    print(f"- This timed quiz will ask {len(QUESTIONS)} question(s).")
    print("- Some questions will show an image before you answer.")
    print("- You will have 3 seconds to view the image before you can answer.")
    print("- Type a letter (a, b, c, d) to choose your answer.")
    print("- Correct answers earn 1 point + bonus points for speed.")
    print("=" * 80)


# This function opens and displays an image from the given path using Tkinter.
# The image stays visible for 'preview_seconds' before the user can answer.
def show_media_window(path, preview_seconds=3):
    global media_window

    # This checks if the file actually exists; if not, it skips displaying it.
    if not os.path.exists(path):
        print("Media file not found:", path)
        return

    # This creates a hidden root window (required for Tkinter to work properly).
    root = tk._default_root
    if root is None:
        root = tk.Tk()
        root.withdraw()  # Hide the main Tkinter window

    # This creates a new popup window to show the image.
    media_window = tk.Toplevel(root)
    media_window.title("Image")
    media_window.resizable(False, False)

    # This opens the image, resizes it to fit on screen, and prepares it for Tkinter display.
    img = Image.open(path)
    img.thumbnail((900, 700))
    tk_img = ImageTk.PhotoImage(img)

    # These lines keep references so Python doesn't accidentally delete the image from memory.
    media_window._img_ref = img
    media_window._tk_img_ref = tk_img

    # This puts the image inside a label (a simple widget for displaying graphics).
    label = tk.Label(media_window, image=tk_img)
    label.pack()

    # This immediately refreshes the window to make the image appear.
    media_window.update()

    # This keeps the image open for a few seconds before showing the answer options.
    if preview_seconds > 0:
        end_time = time.time() + preview_seconds
        while time.time() < end_time:
            media_window.update()
            time.sleep(0.05)  # Keeps UI responsive while waiting


# This function safely closes the image window after the player answers.
def close_media_window():
    global media_window
    try:
        if media_window is not None and media_window.winfo_exists():
            media_window.destroy()
    except Exception:
        pass
    media_window = None


# This function asks one quiz question, displays choices, and checks correctness.
def ask_question(question, alternatives):
    # This checks if the question has an image (the last list item usually holds the media path).
    media_path = alternatives[-1]
    if isinstance(media_path, str) and media_path.startswith("media/"):
        # If yes, display it for 3 seconds before showing choices.
        show_media_window(media_path, preview_seconds=3)
        # This removes the image path from the answer options list.
        alternatives = alternatives[:-1]
    else:
        media_path = None

    # The first option in the list is always the correct answer.
    correct_answer = alternatives[0]

    # This randomizes the order of answer choices.
    shuffled = random.sample(alternatives, len(alternatives))

    # This assigns each choice a letter label (a, b, c, d...).
    labeled_alternatives = dict(zip(ascii_lowercase, shuffled))

    # This displays the answer options to the user.
    for label, alternative in labeled_alternatives.items():
        print(f"{label}. {alternative}")

    # This starts a timer to calculate the response speed later.
    start_time = time.time()

    # This loop makes sure the user can only enter a valid answer (a, b, c, etc.).
    while True:
        answer_label = input("\nYour choice: ").strip().lower()
        if answer_label in labeled_alternatives:
            break
        print("Please answer one of:", ", ".join(sorted(labeled_alternatives)))

    # This closes the image window once the user answers.
    close_media_window()

    # This calculates how long the user took to answer.
    elapsed = time.time() - start_time
    answer = labeled_alternatives[answer_label]

    # This checks if the answer is correct and awards points accordingly.
    if answer == correct_answer:
        # Calls compute_bonus() to calculate bonus points based on speed.
        bonus = compute_bonus(elapsed)
        print(f"✅ Correct! ({elapsed:.1f}s)  Bonus: +{bonus}")
        return 1 + bonus
    else:
        # If wrong, display the correct answer and award 0 points.
        print(f"❌ Incorrect! The correct answer was '{correct_answer}'.")
        return 0


# This function randomizes the order of the quiz questions for each run.
def prepare_questions(questions):
    items = list(questions.items())
    random.shuffle(items)
    return items


# This function saves the player's quiz results into a CSV file.
def save_score(username, score, total_questions, total_time):
    # This checks if 'scores.csv' exists. If not, it creates one with a header row.
    new_file = not os.path.exists("scores.csv")
    f = open("scores.csv", "a", newline="", encoding="utf-8")
    writer = csv.writer(f)
    if new_file:
        writer.writerow(["Username", "Score", "Total Questions", "Time", "Date"])
    # This writes the player's current game stats to the file.
    writer.writerow([username, score, total_questions, round(total_time, 2), time.strftime("%Y-%m-%d %H:%M:%S")])
    f.close()


# This function loads all previous player scores and returns each user's highest score.
def load_scores():
    scores = {}
    if os.path.exists("scores.csv"):
        f = open("scores.csv", "r", encoding="utf-8")
        reader = csv.DictReader(f)
        for row in reader:
            # This skips any broken or incomplete lines.
            if "Username" not in row or "Score" not in row:
                continue
            user = row["Username"]
            try:
                score = int(row["Score"])
            except ValueError:
                score = 0
            # This keeps only each user's best score.
            if user not in scores or score > scores[user]:
                scores[user] = score
        f.close()
    return scores


# This function runs the full quiz from start to finish.
def main():
    # This first runs the automated test to verify bonus calculations work.
    test_compute_bonus()

    # This shows the quiz rules and details.
    show_instructions()

    # This asks the user for their name to record their score.
    username = input("[LOGIN] Enter your name to begin: ").strip() or "Player"
    print(f"\nWelcome, {username}! Let's start your quiz!")

    # This loads old scores to display the user’s personal best (if available).
    previous_scores = load_scores()
    best_score = previous_scores.get(username, 0)
    if best_score > 0:
        print("Your personal best so far:", best_score, "points.")
    else:
        print("No recorded personal best yet. Good luck!")

    # This randomizes and prepares the list of questions.
    questions = prepare_questions(QUESTIONS)

    # This initializes score and time tracking for the current quiz.
    total_score = 0
    quiz_start = time.time()

    # This loop goes through every question and keeps track of score.
    qnum = 0
    for question, alternatives in questions:
        qnum += 1
        print(f"\nQuestion {qnum}: {question}")
        total_score += ask_question(question, alternatives)

    # This calculates total time spent on the quiz.
    total_time = time.time() - quiz_start

    # This saves the user's score and quiz data to the CSV file.
    save_score(username, total_score, len(questions), total_time)

    # This checks if the user beat their personal best.
    new_personal_best = total_score > best_score
    current_best = total_score if new_personal_best else best_score

    # This finds the all-time champion from everyone’s saved scores.
    all_scores = load_scores()
    if all_scores:
        grand_champion = max(all_scores, key=all_scores.get)
        champion_score = all_scores[grand_champion]
    else:
        grand_champion = username
        champion_score = total_score

    # This prints a formatted summary of the quiz results.
    print("\n" + "=" * 80)
    print("RESULTS".center(80))
    print("=" * 80)
    print(f"Player:         {username}")
    print(f"Score:          {total_score} point(s)")
    print(f"Time Taken:     {round(total_time, 2)} seconds")
    if new_personal_best:
        print(f"Personal Best:  {current_best}  (NEW! previous was {best_score})")
    else:
        print(f"Personal Best:  {current_best}")
    print(f"Grand Champion: {grand_champion}  ({champion_score} point(s))")
    print("=" * 80)

    # This closes any open media windows before exiting.
    close_media_window()


# This runs the main() function to start the quiz.
main()
