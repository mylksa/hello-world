data = ("hello", 10, "goodbye", 3, "goodnight", 5)

user_input = input("Enter a value to append: ")

temp_list = list(data)
temp_list.append(user_input)
data = tuple(temp_list)

print("Appended tuple:", data)
