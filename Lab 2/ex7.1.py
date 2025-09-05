def FtoC(degreeF, decimal_places=0):
    degreeF_float = float(degreeF)
    degreeC = (degreeF_float - 32) * 5.0/9
    degreeC = round(degreeC, decimal_places)
    return degreeC

degreesF = input("Enter a temperature in degrees Fahrenheit: ")
degreesC = FtoC(degreesF, 1)

print(f"{degreesF} degrees Fahrenheit is {degreesC} degrees Celsius")