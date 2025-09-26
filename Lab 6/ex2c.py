listOfLists = [[], [1]*3, [1]*5, [1]*8, [1]*12]
print(listOfLists)

if len(listOfLists[0]) < 5:
    print(f"The user entered 0: Short list")
elif 5 <= len(listOfLists[0]) <= 10:
    print(f"The user entered 0: Medium list")
else:
    print(f"The user entered 0: Long list")