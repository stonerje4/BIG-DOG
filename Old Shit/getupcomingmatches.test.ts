import HLTV from '../src/';
import { sleep } from '../src/utils';
import fs from 'fs';
import path from 'path';
import { exec } from 'child_process';
import { promisify } from 'util';

// Promisify exec to use async/await
const execAsync = promisify(exec);

// Define the output path for the matches data
const outputPath = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\Match Data';
const outputFilename = 'matches-data.json';

function randomSleep(min: number, max: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, min + Math.random() * (max - min)));
}

beforeAll(async () => {
    // Ensure the directory exists
    if (!fs.existsSync(outputPath)) {
        fs.mkdirSync(outputPath, { recursive: true });
    }
    await randomSleep(89999, 120120); // Random sleep between 1 to 1.33 minutes
}, 3600000); // Extend the timeout to 1 hour if needed

test('getMatches and execute Python scripts', async () => {
    await randomSleep(89999, 120120); // Random sleep between 1 to 1.33 minutes
    const matches = await HLTV.getMatches(); // Get the matches
    expect(matches).not.toHaveLength(0); // Ensure it's not empty

    // Save the matches data to a JSON file (overwrites if file exists)
    const filePath = path.join(outputPath, outputFilename);
    fs.writeFileSync(filePath, JSON.stringify(matches, null, 2), 'utf8');
    console.log(`Matches data saved to ${filePath}`);

    // Define the path to the Python script
    const pythonScriptPath = path.join(__dirname, 'getUpcomingGameLinks.py');

    // Run the Python script
    try {
        const { stdout, stderr } = await execAsync(`python "${pythonScriptPath}"`);
        console.log(`Python script output: ${stdout}`);
        if (stderr) console.error(`Python script stderr: ${stderr}`);
    } catch (error) {
        console.error(`Error executing Python script: ${error}`);
    }

    await randomSleep(89999, 120120); // Random sleep between 1 to 1.33 minutes
}, 3600000); // Extend the timeout to 1 hour if needed

// Function to get team stats and save to JSON file (overwrites if file exists)
async function getTeamStatsAndSave(teamId: number): Promise<void> {
    await randomSleep(89999, 120120); // Random sleep between 1 to 1.33 minutes
    const teamStats = await HLTV.getTeamStats({ id: teamId });

    const teamFilePath = path.join(outputPath, `team-${teamId}-stats.json`);
    fs.writeFileSync(teamFilePath, JSON.stringify(teamStats, null, 2), 'utf8');
    console.log(`Team stats for ${teamId} saved to ${teamFilePath}`);

    await randomSleep(89999, 120120); // Random sleep between 1 to 1.33 minutes
}

// Load team IDs from the JSON file
function loadTeamIds(filePath: string): number[] {
    if (!fs.existsSync(filePath)) {
        console.error(`File not found: ${filePath}`);
        return [];
    }

    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
    const teamIds = new Set<number>();

    data.forEach((match: { team1_id: number | string; team2_id: number | string }) => {
        if (typeof match.team1_id === 'number') teamIds.add(match.team1_id);
        if (typeof match.team2_id === 'number') teamIds.add(match.team2_id);
    });

    return Array.from(teamIds);
}

const teamDataFilePath = path.join(outputPath, 'filtered_match_data.json');
const teamIds: number[] = loadTeamIds(teamDataFilePath);

async function extractPlayerNamesAndIDs(): Promise<void> {
    const playerData: { name: string; id: number }[] = [];

    for (const teamId of teamIds) {
        const teamFilePath = path.join(outputPath, `team-${teamId}-stats.json`);
        if (!fs.existsSync(teamFilePath)) {
            console.error(`No stats file found for team ID ${teamId}, skipping.`);
            continue; // Skip this iteration if the file does not exist
        }
        const teamStats = JSON.parse(fs.readFileSync(teamFilePath, 'utf8'));
        if (teamStats && teamStats.players && Array.isArray(teamStats.players)) {
            teamStats.players.forEach((player: { name: string; id: number }) => {
                playerData.push({ name: player.name, id: player.id });
            });
        } else {
            console.error(`Player data is missing or not in expected format in ${teamFilePath}`);
        }
    }

    const playerFilePath = path.join(outputPath, 'player-data.txt');
    const playerDataString = playerData.map(player => `Name: ${player.name}, ID: ${player.id}`).join('\n');
    fs.writeFileSync(playerFilePath, playerDataString, 'utf8'); // Overwrites if file exists
    console.log(`Player data saved to ${playerFilePath}`);
}

afterAll(async () => {
    for (const teamId of teamIds) {
        await getTeamStatsAndSave(teamId);
    }

    // Extract player names and IDs after fetching all team stats
    await extractPlayerNamesAndIDs();

    // Run the new Python script to generate the upcoming games data
    const upcomingGamesScriptPath = path.join(__dirname, 'outputUpcomingGames.py');

    try {
        const { stdout, stderr } = await execAsync(`python "${upcomingGamesScriptPath}"`);
        console.log(`outputUpcomingGames.py script output: ${stdout}`);
        if (stderr) console.error(`outputUpcomingGames.py script stderr: ${stderr}`);
    } catch (error) {
        console.error(`Error executing outputUpcomingGames.py script: ${error}`);
    }
}, 3600000); // Extend the timeout to 1 hour if needed

interface Player {
    name: string;
    id: number;
}
