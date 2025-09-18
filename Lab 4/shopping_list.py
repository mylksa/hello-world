# start with an empty shopping list
shopping_list = []
shopping_list.append("apples")
shopping_list.append("milk")
shopping_list.append("bread")
shopping_list.insert(1, "eggs") # insert eggs at index 1
print("Current shopping list:", shopping_list)

shopping_list.pop() # remove last item
print("After removing the last item:", shopping_list)