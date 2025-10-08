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

# Quiz questions. For each question list the possible answers with the first answer being the correct one
QUESTIONS = {
    "What is the airspeed velocity of an unladen swallow in miles/hr": ["12", "13", "8", "11", "15"],
    "What is the capital of Texas": ["Austin", "San Antonio", "Dallas", "Waco"],
    "The Last Supper was painted by which Artist": ["Da Vinci", "Rembrandt", "Picasso", "Michelangelo"],
    "Which classic novel opens with the line 'Call me Ishmael'": ["Moby Dick", "Withering Heights", "The Old Man and the Sea", "The Scarlet Letter"],
}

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