# define a list of taxi trip durations in miles (with values 1.1, 0.8, 2.5, 2.6)
# define a tuple of fares for the same trips (with values “$6.25,” “$5.25,” “$10.50,” “$8.05")
# store the tuple and list as values in a dictionary with keys
# "miles" and "fares"
# Name: Amanda Nguyen
# Date: 9/19/2025

tripDurations = [1.1, 0.8, 2.5, 2.6]
tripFares = (6.25, 5.25, 10.50, 8.05)

trips = {
    "miles": tripDurations,
    "fares": tripFares
}

print(trips)
print(f"The duration of the third trip is {trips['miles'][2]} miles and the fare is ${trips['fares'][2]:.2f}.")

trips["miles"].append(2.2)
trips["fares"] += (4.0,)
print(trips)

tripNum = int(input("What trip do you want?: "))
print(f"Duration: {trips['miles'][tripNum - 1]} miles, Fare: ${trips['fares'][tripNum - 1]:.2f}")

