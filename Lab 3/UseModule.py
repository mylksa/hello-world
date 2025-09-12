# Test to see how the functions defined in HandyMath.py work
# Name: Amanda Nguyen
# Date: Sept. 12, 2025

# import HandyMath
from HandyMath import max, min, midpoint, exponential, square_root

number1 = float(input("Enter the first number: "))
number2 = float(input("Enter the second number: "))

mid = midpoint(number1, number2)
print(f"The midpoint between {number1} and {number2} is", mid)

exp = exponential(number1, number2)
print(f"{number1} raised to the power of {number2} is {exp}")

max_number = max(number1, number2)
print(f"The maximum between {number1} and {number2} is {max_number}")

min_number = min(number1, number2)
print(f"The minimum between {number1} and {number2} is {min_number}")

sq_root = square_root(number1)
print(f"The square root of {number1} is approximately {sq_root}")

