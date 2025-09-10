# Create a function called midpoint that takes 2 numbers as input
# and returns the value halfway between them. 
# Name: Amanda Nguyen
# Date: Sept. 10, 2025

def midpoint(num1, num2):
    mid = (num1 + num2) / 2
    return mid
    # or return (num1 + num2) / 2

number1 = float(input("Enter the first number: "))
number2 = float(input("Enter the second number: "))
result = midpoint(number1, number2)
print(f"The midpoint between {number1} and {number2} is {result}")