# Save the dictionary of quiz questions as a JSON file
import json

QUESTIONS = {
    "What is the airspeed velocity of an unladen swallow in miles/hr": ["12", "13", "8", "11", "15"],
    "What is the capital of Texas": ["Austin", "San Antonio", "Dallas", "Waco"],
    "The Last Supper was painted by which Artist": ["Da Vinci", "Rembrandt", "Picasso", "Michelangelo"],
    "Which classic novel opens with the line 'Call me Ishmael'": ["Moby Dick", "Withering Heights", "The Old Man and the Sea", "The Scarlet Letter"],
}

JSON_file = "quiz.json"

with open(JSON_file, "w") as json_file:
    json.dump(QUESTIONS, json_file, indent=4)

print(f"Quiz questions saved to {JSON_file}")
