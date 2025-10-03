# Quiz 5. Put answers into a dictionary, to
# include answer options.
# Improve look and usability. Keep track of correct answers. 
# Loop until a user  provides a correct alternative.
# Name: Amanda Nguyen
# Date: 10/3/2025

from string import ascii_lowercase

# Quiz questions. For each question list the possible answers with the first answer being the correct one
QUESTIONS = {
    "What is the airspeed velocity of an unladen swallow in miles/hr": ["12", "8", "11", "15"],
    "What is the capital of Texas": ["Austin", "San Antonio", "Dallas", "Waco"],
    "The Last Supper was painted by which Artist": ["Da Vinci", "Rembrandt", "Picasso", "Michelangelo"]
}

num_correct = 0

for num, (question, alternatives) in enumerate(QUESTIONS.items(), 1):
    print(f"\nQuestion {num}:")
    print(f"{question}? ")
    
    correct_answer = alternatives[0]
    labeled_alternatives = dict(zip(ascii_lowercase, sorted(alternatives)))
    for label, alternative in labeled_alternatives.items():
        print(f"{label}. {alternative}")

    answer_label = input("\nChoice? ")
    answer = labeled_alternatives.get(answer_label)


    if answer == correct_answer:
        print("Correct!")
        num_correct += 1
    else:
        print(f"Incorrect, the answer is {correct_answer!r}, not {answer!r}.")

print(f"\nYou got {num_correct} out of {len(QUESTIONS)} questions correct.")