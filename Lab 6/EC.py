age = 70
weekday = "Tuesday"
matinee = False

print("Age:", age)
print("Weekday:", weekday)
print("Matinee:", matinee)

normal_price = 14
senior_price = 8 if age >= 65 else normal_price
tuesday_price = 10 if weekday == "Tuesday" else normal_price
matinee_price = 5 if (matinee and age >= 65) else (8 if matinee else normal_price)

price = min(normal_price, senior_price, tuesday_price, matinee_price)

print("Ticket Price: $", price)
