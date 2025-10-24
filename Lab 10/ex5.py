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