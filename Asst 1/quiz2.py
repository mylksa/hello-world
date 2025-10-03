# Quiz 2. Put answers into a list
# Name: Amanda Nguyen
# Date: 10/3/2025

QUESTIONS = [
    ("What is the airspeed velocity of an unladen swallow in miles/hr", "12"),
    ("What is the capital of Texas", "Austin"),
    ("The Last Supper was painted by which Artist", "Da Vinci")
]

for question, correct_answer in QUESTIONS:
    answer = input(f"{question}? ")
    if answer == correct_answer:
        print("Correct!")
    else:
        print(f"Incorrect, the answer is {correct_answer!r}, not {answer!r}.")