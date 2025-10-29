# read in a CSV file of homes data and create a dataframe
import pandas as pd

df_homes = pd.read_csv("homes_data.csv")

# print out the dimensions of the dataframe and the first 10 rows
shape = df_homes.shape
print(f"The homes data has {shape[0]} rows and {shape[1]} columns")

# select only the homes with 500 or more units
df_big_homes = df_homes[df_homes.units >= 500]

# drop unnecessary columns and print the first 10 rows
df_big_homes = df_big_homes.drop(columns=["id", "easement"])
print(df_big_homes.head(10))

# look at the data types
print(df_big_homes.info())

# convert columns to appropriate data types
df_big_homes["sale_price"] = pd.to_numeric(df_big_homes["sale_price"], errors="coerce")
df_big_homes["land_sqft"] = pd.to_numeric(df_big_homes["land_sqft"], errors="coerce")
df_big_homes["gross_sqft"] = pd.to_numeric(df_big_homes["gross_sqft"], errors="coerce")

# drop rows with missing data
df_big_homes = df_big_homes.dropna()
# drop duplicate rows
df_big_homes = df_big_homes.drop_duplicates ()

# prnt out the first 10 rows of the cleaned dataframe
print("After dropping nulls and duplicates\n", df_big_homes.head(10))

df_big_homes = df_big_homes[df_big_homes["sale_price"] > 0]
print("After dropping 0 sales\n", df_big_homes.head(10))

# calculate the average sales price
average_price = df_big_homes["sale_price"].mean()
print(f"The average sales price of homes with 500 or more units is ${average_price:,.2f}.")