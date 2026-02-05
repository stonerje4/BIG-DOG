############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################


filter_date = "2024-06-30"  # CHOOSE TOMMORROW DATE HERE

############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################
############################################################











import json
from datetime import datetime
import pytz
import os

def convert_timestamp_to_est(timestamp):
    """Converts Unix timestamp (milliseconds) to EST date."""
    if timestamp is None:
        return "Date Undefined"
    timestamp = int(timestamp) / 1000
    date_utc = datetime.utcfromtimestamp(timestamp).replace(tzinfo=pytz.utc)
    date_est = date_utc.astimezone(pytz.timezone('US/Eastern'))
    return date_est.strftime('%Y-%m-%d %H:%M:%S')

def filter_matches_by_date(matches, date_str):
    """Filters matches by a specific date."""
    filtered_matches = []
    for match in matches:
        match_date = convert_timestamp_to_est(match.get("date"))
        if match_date.startswith(date_str):
            filtered_matches.append(match)
    return filtered_matches

def load_matches_from_file(filepath):
    """Loads match data from a JSON file."""
    with open(filepath, 'r', encoding='utf-8') as file:
        return json.load(file)

# Load the data
file_path = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\Match Data\\matches-data.json'
data = load_matches_from_file(file_path)

# Get filtered matches
filtered_matches = filter_matches_by_date(data, filter_date)

# Extract required fields
extracted_data = []
for match in filtered_matches:
    match_data = {
        "team1_id": match.get('team1', {}).get('id', 'Undefined'),
        "team2_id": match.get('team2', {}).get('id', 'Undefined'),
        "time": convert_timestamp_to_est(match.get("date")),
        "gameid": match.get('id', 'Undefined')
    }
    extracted_data.append(match_data)

# Save the extracted data to a file
output_file = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\Match Data\\filtered_match_data.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(extracted_data, f, indent=4)
