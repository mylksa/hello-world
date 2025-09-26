listOfLists = [[], [1]*3, [1]*5, [1]*8, [1]*12]
print(listOfLists)

listNumber = int(input("Enter a number between 0 and 3: "))
listLength = len(listOfLists[listNumber])

if listLength < 5:
    print(f"The user entered {listNumber}: Short list")
elif 5 <= listLength <= 10:
    print(f"The user entered {listNumber}: Medium list")
else:
    print(f"The user entered {listNumber}: Long list")
