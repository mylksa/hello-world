# Ask the user to enter floating point (decimal) number between 1-100. Square the number
# and print result
# Name: Amanda Nguyen
# Date: 9/3/25

# Ask the user to enter a floating point number between 1 and 100 and store it in a variable
value_entered = input("Please enter a floating point number between 1 and 100: ")
print("The user entered", value_entered)

# Convert the value to a floating point number so we can do math with it
value_as_float = float(value_entered)

# Square the value and print the result
value_squared = value_as_float ** 2

# Print the result using an f-string
# or print("The value squared is", str(value_squared))
print(f"The value squared is {value_squared}")