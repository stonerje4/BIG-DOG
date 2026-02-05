import os
import json
from datetime import datetime

# Define the path to the directory containing the JSON files
json_dir = "C:\\Users\\Stoner2\\Desktop\\All CS DATA\\upcoming games\\teams"

# List to store game information
games_info = []

# Variable to track game IDs
game_id_counter = 1

# Function to extract player names and IDs for a given team
def extract_players(team_data):
    players = [player['name'] for player in team_data.get('players', []) if player.get('type') == 'Starter']
    player_ids = [player['id'] for player in team_data.get('players', []) if player.get('type') == 'Starter']
    return players, player_ids

# Get a list of JSON files in the directory, sorted by modification date
team_files = sorted(
    [file for file in os.listdir(json_dir) if file.endswith('.json')],
    key=lambda x: os.path.getmtime(os.path.join(json_dir, x))
)

# Process each pair of sorted team files
for i in range(0, len(team_files), 2):
    if i + 1 < len(team_files):
        team1_file = team_files[i]
        team2_file = team_files[i + 1]

        team1_path = os.path.join(json_dir, team1_file)
        team2_path = os.path.join(json_dir, team2_file)

        with open(team1_path, 'r', encoding='utf-8') as file1, open(team2_path, 'r', encoding='utf-8') as file2:
            team1_data = json.load(file1)
            team2_data = json.load(file2)

            team1_id = team1_data['id']
            team2_id = team2_data['id']

            team1_players, team1_player_ids = extract_players(team1_data)
            team2_players, team2_player_ids = extract_players(team2_data)

            game_info = {
                "gameid": game_id_counter,
                "time": "",  # Leave time blank
                "team1id": team1_id,
                "team2id": team2_id,
                "team1idplayer1-5name": team1_players,
                "team1idplayer1-5id": team1_player_ids,
                "team2idplayer1-5name": team2_players,
                "team2idplayer1-5id": team2_player_ids
            }

            games_info.append(game_info)
            game_id_counter += 1

# Define the output file path
output_file_path = "C:\\Users\\Stoner2\\Desktop\\All CS DATA\\upcoming games\\starter_players.json"

# Write the game information to a JSON file
with open(output_file_path, 'w', encoding='utf-8') as output_file:
    json.dump(games_info, output_file, indent=2, ensure_ascii=False)

print(f"Game information has been saved to {output_file_path}.")
