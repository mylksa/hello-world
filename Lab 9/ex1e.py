with open("names.txt", "r") as f:
    lines = f.readlines()
names = [line.strip() for line in lines if line.strip()]
print("\n".join(names))
print(f"Number of names: {len(names)}")
