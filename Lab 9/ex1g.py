my_name = "Amanda Nguyen"

with open("names.txt", "a") as file_object:
    file_object.write("\n" + my_name)

with open("names.txt", "r") as file_object:
    print(file_object.read())
