name = "Amanda" 
age = 20
hometown = "Honolulu"
major = "Business MIS"
years_until_graduation = 2027-2025
age_started_college = age - (2025-2023)
student_id = 28525619
graduation_year = 2027
id_times_age = student_id * age
initials = "an"
birth_year = 2005
friend = "Jamie"
hobbies = "watching shows and playing games"
goals = "become successful, rich, and happy"

height = "5'0"
eye_color = "brown"

profile = f"My name is {name} and I'm {age} years old"

complex1 = f"I am {name} and I will be graduating in {years_until_graduation} years."
complex2 = f"I started college at age {age_started_college} and now I am {age}."
complex3 = f"My student ID multiplied by my age is {id_times_age}."

signature = f"{name} | {major} | Class of {graduation_year}"
address = "1742 10th Ave Honolulu, HI 96816"
address_multiline = "1742 10th Ave\nHonolulu, HI 96816"
address_formal = f"{name}\n1742 10th Ave\nHonolulu, HI 96816"

username1 = initials + str(birth_year)
username2 = initials + str(birth_year + 1)

birthday_msg = f"Happy Birthday, {friend}! Have an amazing day!"
about_me = f"My name is {name}. I'm from {hometown}. I enjoy {hobbies}. My goal is to {goals}."

my_height = f"My height is {height} and my eye color is {eye_color}."
eye_color_statement = "My eye color is " + eye_color + " and my height is " + height + " but I wish I was taller."

can_vote = age >= 18
can_drink = age >= 21
can_rent_car = age >= 25

gpa = 3.98
scholarship_eligible = gpa >= 3.5
can_graduate = gpa >= 2.0

completed_math140 = True
gpa = 3.98
can_take_next_course = completed_math140 and gpa > 2.0

class_standing = "junior"
major = "Information Technology"
eligible_for_internship = (class_standing == "junior" or class_standing == "senior") and (major == "Business MIS")

budget = 100
item_price = 75
have_time = True
can_buy_and_do = (budget >= item_price) and have_time

age = 17
eligible_to_vote = age >= 18
not_eligible_to_vote = not eligible_to_vote 

tuition = 5000
fees = 500
credit_hours = 15
housing = 100
meals = 100

total_cost = (tuition + fees) * credit_hours + (housing + meals)

homework_avg = 99
exam_avg = 95

grade = (homework_avg * 0.3) + (exam_avg * 0.7)
wrong_grade = homework_avg * (0.3 + exam_avg * 0.7)

income = 1000
rent = 300
utilities = 200
groceries = 100
entertainment = 50

budget = income - (rent + utilities + groceries + entertainment)

hours_per_week = 20
number_of_courses = 5
recommended_hours = 6

actual_per_course = hours_per_week / number_of_courses
meets_recommendation = actual_per_course >= recommended_hours

#Assessment

pay = 200 + 50 + 233 + 123 + 72 - 10
# total money made in 5 days but I lost 10 dollars
days_in_5_years = 365 * 5
# how much days are in 5 years
gpa = (4.0 + 3.8) / 2
# average gpa
seconds_in_show = (20 * 60) + 35
# how much seconds are in a 20:35 show
money_left = 100 - (23 + 19 + 46 + 7)
# how much money do I have left after spending

college = "UH Manoa"

about = "I'm a student at " + college + " and I graduate in " + str(graduation_year)
# about me
eyes = "My eye color is " + eye_color + " and my height is " + height + "."
# my eye color and height
hobby = f"My hobbies include {hobbies} and I enjoy them in my free time."
# my hobbies

can_go_to_school = age >= 5
# I am old enough to go to school
older_than_25 = age > 25
# I am older than 25
blue_eyes = eye_color == "blue"
# I have blue eyes false
major_is_business = major == "Business MIS"
# My major is Business MIS

mcdonalds = (5 * 5) + (3 * 2)
# how much 5 cheeseburgers and 3 fries cost
total_coins = (110 / 10) + (6 / 1) + (125 / 25)
# how much total coins I have