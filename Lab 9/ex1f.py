try:
    with open("names.txt", "r") as file_object:
        print(file_object.read())
except FileNotFoundError:
    print("Error: File not found.")
except PermissionError:
    print("Error: File is not readable.")
