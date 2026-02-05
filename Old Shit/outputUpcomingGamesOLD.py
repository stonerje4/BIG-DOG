import os
import json

# Define the input and output directories
match_data_dir = r'C:\Users\Stoner2\Desktop\All CS DATA\Match Data'
output_dir = r'C:\Users\Stoner2\Desktop\All CS DATA\upcoming games'
filtered_match_file = os.path.join(match_data_dir, 'filtered_match_data.json')

# Ensure the output directory exists
os.makedirs(output_dir, exist_ok=True)

# Load filtered match data
with open(filtered_match_file, 'r') as f:
    filtered_matches = json.load(f)

# Helper function to load team stats
def load_team_stats(team_id):
    team_stats_file = os.path.join(match_data_dir, f'team-{team_id}-stats.json')
    if os.path.exists(team_stats_file):
        with open(team_stats_file, 'r') as f:
            return json.load(f)
    return None

# Prepare the upcoming games data
upcoming_games = []

for match in filtered_matches:
    game_data = {
        'gameid': match['gameid'],
        'time': match['time'],
        'team1id': match['team1_id'],
        'team2id': match['team2_id'],
        'team1idplayer1-5name': [],
        'team1idplayer1-5id': [],
        'team2idplayer1-5name': [],
        'team2idplayer1-5id': []
    }

    # Load team1 stats and extract player info
    team1_stats = load_team_stats(match['team1_id'])
    if team1_stats and 'currentLineup' in team1_stats:
        for player in team1_stats['currentLineup']:
            game_data['team1idplayer1-5name'].append(player['name'])
            game_data['team1idplayer1-5id'].append(player['id'])

    # Load team2 stats and extract player info
    team2_stats = load_team_stats(match['team2_id'])
    if team2_stats and 'currentLineup' in team2_stats:
        for player in team2_stats['currentLineup']:
            game_data['team2idplayer1-5name'].append(player['name'])
            game_data['team2idplayer1-5id'].append(player['id'])

    upcoming_games.append(game_data)

# Save the upcoming games data to a JSON file
upcoming_games_file = os.path.join(output_dir, 'upcoming_games.json')
with open(upcoming_games_file, 'w') as f:
    json.dump(upcoming_games, f, indent=2)

print(f'Upcoming games data saved to {upcoming_games_file}')
