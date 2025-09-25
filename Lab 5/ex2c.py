# Zip togehter a list of trip durations and a tuple of trip fares
# From this zip create a dictionary
# Name: Amanda Nguyen
# Date: 9/24/2025

tripDurations = [1.1, 0.8, 2.5, 2.6]
tripFares = (6.25, 5.25, 10.50, 8.05)

trips = dict(zip(tripDurations, tripFares))
print(trips)

tripNum = int(input("What trip do you want?: "))
print(f"Duration: {list(trips.keys())[tripNum - 1]} miles.")
print(f"Fare: ${list(trips.values())[tripNum - 1]:.2f}")

