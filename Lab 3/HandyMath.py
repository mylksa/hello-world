# Create a module with handy math functions
# Name: Amanda Nguyen
# Date: Sept. 10, 2025

# function to return a midpoint between two numbers
def midpoint(num1, num2):
    mid = (num1 + num2) / 2
    return mid

# function to return the square root of a number
def square_root(x):
    if x < 0:
        raise ValueError("Cannot compute square root of a negative number.")
    return x ** 0.5

# function to return the result of raising a base to a power
def exponential(base, power):
    return base ** power

# function to return the maximum of two numbers
def max(a, b):
    return a if a > b else b

# function to return the minimum of two numbers
def min(a, b):
    return a if a < b else b