# Quiz 3. Put answers into a dictionary, to
# include answer options.
# Name: Amanda Nguyen
# Date: 10/3/2025

# Quiz questions. For each question list the possible answers with the first answer being the correct one
QUESTIONS = {
    "What is the airspeed velocity of an unladen swallow in miles/hr": ["12", "8", "11", "15"],
    "What is the capital of Texas": ["Austin", "San Antonio", "Dallas", "Waco"],
    "The Last Supper was painted by which Artist": ["Da Vinci", "Rembrandt", "Picasso", "Michelangelo"]
}

for question, alternatives in QUESTIONS.items():
    correct_answer = alternatives[0]
    for alternative in sorted(alternatives):
        print(f"- {alternative}")
        
    answer = input(f"{question}? ")
    if answer == correct_answer:
        print("Correct!")
    else:
        print(f"Incorrect, the answer is {correct_answer!r}, not {answer!r}.")
