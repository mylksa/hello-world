# Read the 1,000 lines of taxi data from the taxi_1000.csv file
# Calculate the total of all fares, average fare, and the maximum
# trip distance for records that have fares greater than 10 dollars
import csv

with open("taxi_1000.csv", "r") as csv_file:
    csv_reader = csv.reader(csv_file, delimiter=",")

    total_fare = 0.0
    max_distance = 0.0
    average_fare = 0.0
    num_rows = 0

    header = next(csv_reader, None) # skip header row

    for line in csv_reader:
        try:
            tripFare = float(line[10])
            distance = float(line[5])

            if (tripFare > 10): 
                total_fare += tripFare
                num_rows += 1
                if (distance > max_distance):
                    max_distance = distance
        except ValueError:
            continue  # Skip rows with invalid data

    average_fare = (total_fare / num_rows) if num_rows else 0

    print(f"Rows with fare > $10: {num_rows}")
    print(f"Total Fare: ${total_fare:,.2f}")
    print(f"Average Fare: ${average_fare:,.2f}")
    print(f"Max Distance: {max_distance:,.2f}")
 