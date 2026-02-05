import HLTV from '../src/index'; // Adjusted import to directly use HLTV
import axios from 'axios';
import { promisify } from 'util';
import * as fs from 'fs';
const writeFile = promisify(fs.writeFile);

// Function to fetch page content using FlareSolverr
const fetchPageWithFlareSolverr = async (url: string) => {
  const flaresolverr_url = 'http://localhost:8191/v1';
  const payload = {
    cmd: 'request.get',
    url: url,
    maxTimeout: 60000
  };

  const response = await axios.post(flaresolverr_url, payload);
  const result = response.data;

  if (result.status === 'ok') {
    return result.solution.response;
  } else {
    throw new Error('Failed to fetch the page through FlareSolverr');
  }
};

// Modify the HLTV config to use FlareSolverr for fetching pages
const config = {
  loadPage: fetchPageWithFlareSolverr
};

// Create an HLTV instance with the custom configuration
const hltvInstance = HLTV;

// Array of countries to fetch rankings for
const countries = [
  'Australia',
  'North America',
  'South America',
  'Europe',
  'Asia',
  'Oceania',
  'United States',
  'Argentina',
  'Brazil',
  'Czech Republic',
  'Denmark',
  'Finland',
  'France',
  'Kazakhstan',
  'Poland',
  'Portugal',
  'Russia',
  'Sweden',
  'Ukraine',
  'China',
  'India',
  'Mongolia',
  'Romania',
  'Norway',
  'Portugal',
  'Turkey',
  'Kosovo'
];

// Function to sleep for a given number of milliseconds
const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

// List to store all team rankings
let allRankings: any[] = [];

// Type for months
type Month =
  | 'january'
  | 'february'
  | 'march'
  | 'april'
  | 'may'
  | 'june'
  | 'july'
  | 'august'
  | 'september'
  | 'october'
  | 'november'
  | 'december';

// Function to fetch and store team rankings for a given country
const fetchAndStoreTeamRankings = async (country: string, year: 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024, month: Month, day: number) => {
  try {
    const specificCountryRanking = await hltvInstance.getTeamRanking({
      country: country,
      year: year,
      month: month,
      day: day
    });
    console.log(`Processing country: ${country} - Date: ${year}-${month}-${day}`);
    // Add the rankings to the list
    allRankings = allRankings.concat(specificCountryRanking);
  } catch (error) {
    console.error(`Error fetching team rankings for ${country}:`, error);
  }
};

// Loop through each country and fetch the rankings with a delay
const fetchAllCountryRankings = async (year: number, month: Month, day: number) => {
  for (const country of countries) {
    await fetchAndStoreTeamRankings(country, year as 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024, month, day);
    await sleep(5000); // 5-second delay
  }
  
  // Combine and rank all teams
  allRankings.sort((a, b) => b.points - a.points);
  
  // Remove duplicates, keeping the team with the highest points
  const uniqueRankings = allRankings.reduce((acc: any[], current: any) => {
    const x = acc.find((item: any) => item.team.id === current.team.id);
    if (!x) {
      return acc.concat([current]);
    } else {
      return acc;
    }
  }, []);

  uniqueRankings.forEach((team: any, index: number) => {
    team.place = index + 1;
  });

  // Save the combined rankings to a file
  const filePath = `C:/Users/Stoner2/Desktop/All CS DATA/teamRankingJSON/combined_team_rankings_${year}-${month}-${day}.json`;
  await writeFile(filePath, JSON.stringify(uniqueRankings, null, 2));
  console.log(`Combined rankings saved to: ${filePath}`);
};

// Function to convert date to year, month, day
const getYearMonthDay = (date: Date): { year: number, month: Month, day: number } => {
  const monthNames: Month[] = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
  return {
    year: date.getFullYear(),
    month: monthNames[date.getMonth()],
    day: date.getDate()
  };
};

// Function to loop for each date every 7 days
const loopDatesAndFetchRankings = async () => {
  const startDate = new Date(2024, 7, 19); // October 2, 2023
  const endDate = new Date(2024, 7, 19); // August 5, 2024

  for (let date = startDate; date <= endDate; date.setDate(date.getDate() + 7)) {
    const { year, month, day } = getYearMonthDay(date);
    await fetchAllCountryRankings(year, month, day);
    allRankings = []; // Reset the rankings for the next date
  }
};

loopDatesAndFetchRankings();
