data = ("hello", 10, "goodbye", 3, "goodnight", 5)

user_input = input("Enter a value to append: ")

try:
    data.append(user_input)
    print(data)
except AttributeError as e:
    print(f"Error: Attempted to append to a tuple. {e}")