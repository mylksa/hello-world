# Read in a CSV file of employee data and calculate Average Salary
# Max Salary, and Min Salary
import csv
import os

csv_filename = "my_custom_spreadsheet.csv"

def analyze_salaries(filename):
    if not os.path.isfile(filename):
        print(f"Error: The file '{filename}' does not exist.")
        return

    salaries = []
    with open(filename, newline='') as csv_file:
        reader = csv.reader(csv_file)
        headers = next(reader)  # Skip the header row
        print(f"Headers: {headers}")

        salary_index = headers.index("Annual_Salary")  # Find the index of the Salary column
        for row_data in reader:
            salaries.append(float(row_data[salary_index]))  # Use the dynamic index


        average_salary = sum(salaries) / len(salaries)
        max_salary = max(salaries)
        min_salary = min(salaries)

        print(f"Average Salary: ${average_salary:,.2f}")
        print(f"Max Salary: ${max_salary:,.2f}")
        print(f"Min Salary: ${min_salary:,.2f}")

if os.path.exists(csv_filename) and os.access(csv_filename, os.R_OK):
    analyze_salaries(csv_filename)
else:
    print(f"Error: The file '{csv_filename}' does not exist or is not readable.")
