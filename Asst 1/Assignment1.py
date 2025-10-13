# Assignment 1
# Name: Amanda Nguyen
# Date: 10/14/2025

# ascii_lowercase: to label choices as a, b, c, ...
from string import ascii_lowercase
# random: to shuffle answer choices and question order
import random
# json: to load questions from a JSON file
import json
# os: to check if media files exist (images)
import os
# time: for timing answers and bonus calculation
import time
# csv: to save and load scores (for personal best and champion)
import csv

# Tkinter shows a simple window, and Pillow (PIL) loads images into that window.
# Install Pillow once with:  python3 -m pip install pillow
import tkinter as tk
from PIL import Image, ImageTk


# Load questions from questions2.json
# First item in the list is the correct answer.
# Last item is the image path if it starts with "media/".
question_file = open('questions2.json', 'r', encoding='utf-8')
QUESTIONS = json.load(question_file)
question_file.close()

# A global reference to the currently open image window.
# We store it here so we can close the window later from another function.
media_window = None

# Print quiz instructions and how scoring works
def show_instructions():
    print("\n" + "=" * 80)
    print("QUIZ TIME!".center(80))
    print("=" * 80)
    print(f"- This timed quiz will ask {len(QUESTIONS)} question(s).")
    print("- Some questions will show an image before you answer.")
    print("- You will have 3 seconds to view the image before you can answer.")
    print("- During the 3 seconds, the timer will be paused.")
    print("- Type a letter (a, b, c, d) to choose your answer.")
    print("- Correct answers earn 1 point + up to 3 bonus points for speed (10s window).")
    print("=" * 80)

#   Opens a small window showing the image at 'path'.
#   Keeps the window visible for 'preview_seconds' (e.g., 3 seconds)
#   before the answer choices are shown.
#   The window stays open while you answer, and is closed right after
#   you submit an answer by calling close_media_window().
def show_media_window(path, preview_seconds=3):
    global media_window

    # If the file path is wrong or missing, skip showing media
    if not os.path.exists(path):
        print("Media file not found:", path)
        return

    # Create a hidden Tk root window the first time we need Tkinter
    root = tk._default_root
    if root is None:
        root = tk.Tk()
        root.withdraw()  # hide the root; we'll only show our image window

    # Create a window to display the image
    media_window = tk.Toplevel(root)
    media_window.title("Image")
    media_window.resizable(False, False)

    # Load the image with Pillow and shrink if very large (to fit on screen)
    img = Image.open(path)
    img.thumbnail((900, 700))              # keep aspect ratio; limit max size
    tk_img = ImageTk.PhotoImage(img)       # convert Pillow image for Tkinter

    # Keep references on the window so the image isn't garbage-collected
    media_window._img_ref = img
    media_window._tk_img_ref = tk_img

    # Put the image onto a Label widget (a box that can display text or an image)
    label = tk.Label(media_window, image=tk_img)
    label.pack()

    # Refresh the window so the image shows up right away (without freezing the program)
    media_window.update()

    # Show image for a short time before choices are printed.
    # We keep updating the window so it stays responsive (not frozen).
    if preview_seconds > 0:
        end_time = time.time() + preview_seconds
        while time.time() < end_time:
            media_window.update()
            time.sleep(0.05)  # tiny sleep to avoid using 100% CPU


# If the image window is open, close it safely.
# We call this right after the user submits an answer.
def close_media_window():
    global media_window
    try:
        if media_window is not None and media_window.winfo_exists():
            media_window.destroy()
    except Exception:
        pass
    media_window = None


# Shows the image first if the last item in 'alternatives' looks
# like a media path (starts with "media/").
# Shuffles the choices and labels them a, b, c, d...
# Times how long the user takes to answer and gives a speed bonus:
#    * Bonus up to +3 if very fast, down to 0 after 10 seconds.
# Returns the points earned for this question (1 + bonus if correct, else 0).
def ask_question(question, alternatives):
    # If the LAST item is an image path (e.g., "media/panda.webp"), show it first
    media_path = alternatives[-1]
    if isinstance(media_path, str) and media_path.startswith("media/"):
        # Show image for 3 seconds before printing choices
        show_media_window(media_path, preview_seconds=3)
        # Remove media entry from the list so it doesn't appear as an answer choice
        alternatives = alternatives[:-1]
    else:
        media_path = None

    # By class convention: the first item in the list is the correct answer
    correct_answer = alternatives[0]

    # Shuffle choices so the correct one isn't always first
    shuffled = random.sample(alternatives, len(alternatives))

    # Give each choice a letter: a, b, c, ...
    labeled_alternatives = dict(zip(ascii_lowercase, shuffled))

    # Show the choices to the user
    for label, alternative in labeled_alternatives.items():
        print(f"{label}. {alternative}")

    # Start timing the answer (used for speed bonus)
    start_time = time.time()

    # Keep asking until the user types one of the valid labels (a, b, c, ...)
    while True:
        answer_label = input("\nYour choice: ").strip().lower()
        if answer_label in labeled_alternatives:
            break
        print("Please answer one of:", ", ".join(sorted(labeled_alternatives)))

    # Close the image window immediately after the user answers
    close_media_window()

    # How long the user took to answer
    elapsed = time.time() - start_time
    answer = labeled_alternatives[answer_label]

    # Check correctness and compute the speed bonus
    if answer == correct_answer:
        # Bonus logic:
        # - 0 seconds => +3 bonus
        # - 10 seconds or more => +0 bonus
        # - Linear in-between
        if elapsed >= 10:
            bonus = 0
        else:
            bonus = round((10 - elapsed) * (3 / 10.0))
            # Extra safety to keep bonus in [0, 3]
            if bonus < 0:
                bonus = 0
            if bonus > 3:
                bonus = 3

        print(f"✅ Correct! ({elapsed:.1f}s)  Bonus: +{bonus}")
        return 1 + bonus
    else:
        print(f"❌ Incorrect! The correct answer was '{correct_answer}'.")
        return 0

# Turns the QUESTIONS dict into a list of (question, alternatives) pairs.
# Shuffles the list so the order of questions is random each run.
def prepare_questions(questions):
    items = list(questions.items())
    random.shuffle(items)
    return items

# Saves the result to scores.csv.
# If the file doesn't exist yet, writes a header first.
def save_score(username, score, total_questions, total_time):
    new_file = not os.path.exists("scores.csv")
    f = open("scores.csv", "a", newline="", encoding="utf-8")
    writer = csv.writer(f)
    if new_file:
        writer.writerow(["Username", "Score", "Total Questions", "Time", "Date"])
    writer.writerow([username, score, total_questions, round(total_time, 2), time.strftime("%Y-%m-%d %H:%M:%S")])
    f.close()


# Reads scores.csv (if present) and returns a dict of {username: best_score}.
# We use this for personal best and grand champion display.
def load_scores():
    scores = {}
    if os.path.exists("scores.csv"):
        f = open("scores.csv", "r", encoding="utf-8")
        reader = csv.DictReader(f)
        for row in reader:
            # Skip broken rows (missing columns)
            if "Username" not in row or "Score" not in row:
                continue
            user = row["Username"]
            try:
                score = int(row["Score"])
            except ValueError:
                score = 0
            # Keep only the best score per user
            if user not in scores or score > scores[user]:
                scores[user] = score
        f.close()
    return scores


# Prints instructions
# "Logs in" the user by name
# Randomizes questions and asks each one
# Saves the result and shows personal best / champion
def main():
    show_instructions()
    username = input("[LOGIN] Enter your name to begin: ").strip() or "Player"
    print(f"\nWelcome, {username}! Let's start your quiz!")

    # Load previous scores to show personal best and champion
    previous_scores = load_scores()
    best_score = previous_scores.get(username, 0)
    if best_score > 0:
        print("Your personal best so far:", best_score, "points.")
    else:
        print("No recorded personal best yet. Good luck!")

    # Prepare and shuffle questions
    questions = prepare_questions(QUESTIONS)

    total_score = 0
    quiz_start = time.time()

    # Ask each question
    qnum = 0
    for question, alternatives in questions:
        qnum += 1
        print(f"\nQuestion {qnum}: {question}")
        total_score += ask_question(question, alternatives)

    # End-of-quiz summary and save results
    total_time = time.time() - quiz_start
    save_score(username, total_score, len(questions), total_time)

    # Determine personal best status
    new_personal_best = total_score > best_score
    current_best = total_score if new_personal_best else best_score

    # Grand champion (highest best score over all users)
    all_scores = load_scores()
    if all_scores:
        grand_champion = max(all_scores, key=all_scores.get)
        champion_score = all_scores[grand_champion]
    else:
        grand_champion = username
        champion_score = total_score

    # Nicely formatted results block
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

    # Make sure any open media window is closed when the quiz ends
    close_media_window()



# Run the quiz
main()
