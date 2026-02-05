import pandas as pd
import json

# Define the path to the CSV file
csv_file_path = "C:\\Users\\Stoner2\\Desktop\\All CS DATA\\upcoming games\\Book1.csv"

# Read the CSV file
df = pd.read_csv(csv_file_path, header=None)

# Step 1: Get rid of the first 3 rows
df = df.drop(index=[0, 1, 2]).reset_index(drop=True)

# Step 2: Get rid of any row that says bo3, bo1, bo2, or bo5
df = df[~df[0].str.contains(r'\bbo[1235]\b', na=False, case=False)]

# Step 3: Get rid of any row that says Odds
df = df[~df[0].isin(['Odd', 'Odds'])]
df = df[~df[0].str.contains(r'\bSeason\b', na=False, case=False)]

# Step 4: Get rid of any row that is in a time format (e.g., '4:00')
df = df[~df[0].str.match(r'^\d{1,2}:\d{2}$', na=False)]

# Step 5: Get rid of any row that is a duplicate of the next row
df = df[df[0].shift() != df[0]]

# Step 6: Get rid of any row that has more than 3 spaces
df = df[~df[0].str.contains(r'(\S+\s){3,}\S+', na=False)]

# Extract remaining team names
team_names = df[0].dropna().unique().tolist()

# Define the output file path
output_path = "C:/Users/Stoner2/Desktop/All CS DATA/upcoming games/team_names.json"

# Write the team names to the JSON file with ensure_ascii=False
with open(output_path, "w", encoding="utf-8") as json_file:
    json.dump(team_names, json_file, indent=2, ensure_ascii=False)
