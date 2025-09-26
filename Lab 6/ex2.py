# Write Python code that creates a list with a variety of different values. Include control logic (if, elif, else) that will print different messages whether the list contains fewer than 5 elements, between 5 and 10 (inclusive), and more than 10 elements. Test your code on lists with several different lengths.
# Name: Amanda Nguyen
# Date: 9/26/2025

my_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

list_length = len(my_list)
if list_length < 5:
    print("The list contains fewer than 5 elements.")
elif 5 <= list_length <= 10:
    print("The list contains between 5 and 10 elements.")
else:
    print("The list contains more than 10 elements.")

