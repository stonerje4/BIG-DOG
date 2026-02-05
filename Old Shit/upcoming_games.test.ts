import HLTV from './aasd/HLTV/src';
import { sleep } from './aasd/HLTV/src/utils';
import * as fs from 'fs';
import * as path from 'path';
import { execSync } from 'child_process';

// Function to run a Python script
const runPythonScript = (scriptPath: string) => {
  console.log(`Running Python script: ${scriptPath}`);
  execSync(`python ${scriptPath}`);
};

// Function to get team names from the generated JSON file
const getTeamNames = (): string[] => {
  const jsonFilePath = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\upcoming games\\team_names.json';
  console.log(`Reading team names from: ${jsonFilePath}`);
  const teamNames = JSON.parse(fs.readFileSync(jsonFilePath, 'utf-8'));
  return teamNames;
};

// Function to get a unique file path to prevent overwriting
const getUniqueFilePath = (basePath: string, teamName: string, occurrence: number): string => {
  return path.join(basePath, `${teamName.replace(/\s+/g, '_')}_teamData${occurrence > 1 ? occurrence : ''}.json`);
};

test('getTeam', async () => {
  // Run the first Python script to generate team_names.json
  runPythonScript('C:\\Users\\Stoner2\\Desktop\\aasd\\HLTV\\__tests__\\extract_teams.py');

  // Get team names from the generated JSON file
  const teamNames = getTeamNames();
  console.log(`Team names extracted: ${teamNames}`);

  // Define the output directory
  const outputDir = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\upcoming games\\teams';
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  // Track occurrences of each team
  const teamOccurrences: { [key: string]: number } = {};

  // Process each team name
  for (const teamName of teamNames) {
    try {
      console.log(`Fetching data for team: ${teamName}`);
      const teamData = await HLTV.getTeamByName({ name: teamName });

      // Track the occurrence of the team
      if (!teamOccurrences[teamName]) {
        teamOccurrences[teamName] = 1;
      } else {
        teamOccurrences[teamName]++;
      }

      // Define a unique output file path for each team
      const outputPath = getUniqueFilePath(outputDir, teamName, teamOccurrences[teamName]);

      // Write the team data to the JSON file
      fs.writeFileSync(outputPath, JSON.stringify(teamData, null, 2));

      console.log(`Data for team ${teamName} has been saved to ${outputPath}.`);

      await sleep(3000);
    } catch (error) {
      console.error(`Failed to get data for team ${teamName}:`, error);
    }
  }

  // Run the second Python script to scrape player information
  runPythonScript('C:\\Users\\Stoner2\\Desktop\\aasd\\HLTV\\__tests__\\part2.py');

}, 300000);
