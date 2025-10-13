import random

requirements = ["A", "B", "C", "D", "E", "F", "G"]
R1 = random.choice(requirements)
requirements.remove(R1)
R2 = random.choice(requirements)
print("Assigned requirements:", R1, "and", R2)
