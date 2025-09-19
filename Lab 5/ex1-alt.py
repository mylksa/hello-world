# create a list of dictionaries here each dictionary represents
# a taxi trip
# Name: Amanda Nguyen
# Date: 9/19/2025

taxiTrips = [
    {"Duration": 1.1, 'Fare': 6.25},
    {"Duration": 2.3, 'Fare': 12.50},
    {"Duration": 0.5, 'Fare': 3.75},
    {"Duration": 4.0, 'Fare': 20.00}
]

print(taxiTrips)
print(f"The third trip was {taxiTrips[2]['Duration']} miles and cost ${taxiTrips[2]['Fare']}.")
driver_share = taxiTrips[2]['Fare'] * 0.8
print(f"The driver made ${driver_share:.2f} on the third trip.")