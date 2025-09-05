# Ask the user to enter their weight in pounds. Cpnvert the weight to kilograms
# and return the value to the user
# Name: Amanda Nguyen
# Date: 9/5/25

weight_in_pounds = input("Please enter your weight in pounds: ")
weight_in_kg = float(weight_in_pounds) * 0.45359237
# or weight_in_kg = round(float(weight_in_pounds) * 0.453592, 2)
weight_in_kg_rounded = round(weight_in_kg)
print(f"You weigh {weight_in_kg_rounded} kilograms")
