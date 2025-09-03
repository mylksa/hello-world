# Ask the user for their birth year and calculate age by subtracting from current year.
# Name: Amanda Nguyen
# Date: 9/10/25

birth_year = input("Please enter your birth year as a four digit number: ")
# need to check if they really entered an integer
birth_year_int = int(birth_year)

# this should be changed to extract the year automatically from the current date
current_year = 2025

# this doesnt take into account the day and month. need to fix
age = current_year - birth_year_int
print("You entered", birth_year)
print("Your age is", age)