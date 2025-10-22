# Read a file of questions from a JSON file and save them in a dictionary then print dictionary in console
import json

# Specify file name
JSON_file = "quiz.json"

# Open file in read mode and load data into dictionary
with open(JSON_file, "r") as json_file:
    data = json.load(json_file)

  # Print the dictionary to the console
print(data)