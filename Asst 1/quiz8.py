# Quiz 7. Put answers into a dictionary, to
# include answer options.
# Improve look and usability. Keep track of correct answers. 
# Loop until a user  provides a correct alternative.
# Randomize the order of questions and answers.
# Refactor the code to use functions
# Name: Amanda Nguyen
# Date: 10/8/2025

from string import ascii_lowercase
import random
import json

question_file = open('questions.json')
QUESTIONS = json.load(question_file)
question_file.close()

# prepare a list of questions for the quiz
def prepare_questions(questions, num_questions):
    num_questions = min(num_questions, len(questions))
    # Randomize the order of questions
    return random.sample(list(questions.items()), num_questions)

# get an answer from the user ensuring it is one of the valid choices
def get_answer(question, alternatives):
    print(f"{question}? ")
    labeled_alternatives = dict(zip(ascii_lowercase, random.sample(alternatives, len(alternatives))))
    for label, alternative in labeled_alternatives.items():
        print(f"{label}. {alternative}")

    #l loop until a valid answer is provided
    while (answer_label := input("\nChoice? ")) not in labeled_alternatives:
       print(f"Please answer one of {', '.join(labeled_alternatives)}.")

    return labeled_alternatives.get(answer_label)

def ask_question(question, alternatives):
    correct_answer = alternatives[0]
    ordered_alternatives = random.sample(alternatives, len(alternatives))
    answer = get_answer(question, ordered_alternatives)

    if answer == correct_answer:
        print("Correct!")
        return 1
    else:
        print(f"Incorrect, the answer is {correct_answer!r}, not {answer!r}.")
        return 0

num_correct = 0
NUM_QUESTIONS_PER_QUIZ = 5

# main quiz loop
questions = prepare_questions(QUESTIONS, NUM_QUESTIONS_PER_QUIZ)
for num, (question, alternatives) in enumerate(questions, 1):
    print(f"\nQuestion {num}:")
    num_correct += ask_question(question, alternatives)
    
print(f"\nYou got {num_correct} out of {len(questions)} questions correct.")