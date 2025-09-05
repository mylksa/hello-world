# Ask the user to enter a temperature in degrees Fahrenheit. Convert the temperature
# to degrees Celsius and return the value to the user
# Name: Amanda Nguyen
# Date: 9/5/25

degreeF = input("Enter a temperature in degrees Fahrenheit: ")
degreeF_float = float(degreeF)
degreeC = (degreeF_float - 32) * 5.0/9
degreeC = round(degreeC)

print(f"{degreeF_float} degrees Fahrenheit is {degreeC} degrees Celsius")
