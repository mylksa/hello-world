# Quiz 6. Put answers into a dictionary, to
# include answer options.
# Improve look and usability. Keep track of correct answers. 
# Loop until a user  provides a correct alternative.
# Randomize the order of questions and answers.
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

num_correct = 0
NUM_QUESTIONS_PER_QUIZ = 5
num_questions = min(NUM_QUESTIONS_PER_QUIZ, len(QUESTIONS))
# Randomize the order of questions
questions = random.sample(list(QUESTIONS.items()), num_questions)

for num, (question, alternatives) in enumerate(QUESTIONS.items(), 1):
    print(f"\nQuestion {num}:")
    print(f"{question}? ")
    
    correct_answer = alternatives[0]
    labeled_alternatives = dict(zip(ascii_lowercase, random.sample(alternatives, len(alternatives))))
    for label, alternative in labeled_alternatives.items():
        print(f"{label}. {alternative}")

    while (answer_label := input("\nChoice? ")) not in labeled_alternatives:
       print(f"Please answer one of {', '.join(labeled_alternatives)}.")

    answer = labeled_alternatives.get(answer_label)


    if answer == correct_answer:
        print("Correct!")
        num_correct += 1
    else:
        print(f"Incorrect, the answer is {correct_answer!r}, not {answer!r}.")

print(f"\nYou got {num_correct} out of {len(questions)} questions correct.")