//////////////////////////////////////////////////////////////////
// DATE RANGE
//////////////////////////////////////////////////////////////////
const startDate = '2025-08-23'; // Start date of the range
const endDate   = '2025-08-23'; // End date of the range (fixed leading zero)
//////////////////////////////////////////////////////////////////

// Import necessary modules
import HLTV from 'hltv'; // <-- use npm package, not local src
import * as fs from 'fs';
import fetch from 'node-fetch-commonjs';
import * as path from 'path';

// Tiny date utils (avoid date-fns ESM headaches in Jest)
function toISODate(d: Date) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}
function parseISODate(s: string) {
  const [y, m, d] = s.split('-').map(Number);
  return new Date(y, m - 1, d);
}
function addDays(d: Date, n: number) {
  const nd = new Date(d);
  nd.setDate(nd.getDate() + n);
  return nd;
}
function generateDateRange(start: string, end: string): string[] {
  const s = parseISODate(start);
  const e = parseISODate(end);
  const out: string[] = [];
  for (let dt = new Date(s); dt <= e; dt = addDays(dt, 1)) out.push(toISODate(dt));
  return out;
}

const matchesPath = 'C:\\Users\\Stoner2\\Desktop\\memories\\All CS DATA\\All_Games';
const detailsPath = 'C:\\Users\\Stoner2\\Desktop\\memories\\All CS DATA\\All_Games_Json';

// Ensure directories exist
for (const p of [matchesPath, detailsPath]) {
  if (!fs.existsSync(p)) fs.mkdirSync(p, { recursive: true });
}

interface MatchStat {
  mapStatsId: number;
  team1: { name: string };
  team2: { name: string };
}
interface FlareSolverrResponse {
  solution?: { content?: string };
}

function sleep(ms: number) { return new Promise(res => setTimeout(res, ms)); }
function randomSleep(min: number, max: number) {
  return sleep(Math.floor(Math.random() * (max - min + 1) + min));
}

function formatTeamName(name: string): string {
  return name.toLowerCase().replace(/[.,\/#!$%\^&\*;:{}=\-_`~()]/g, '').replace(/\s+/g, '-');
}
function constructURL(mapStatsId: number, descriptor: string): string {
  return `https://www.hltv.org/stats/matches/mapstatsid/${mapStatsId}/${descriptor}`;
}

async function getMatchesStats(date: string, retryCount = 2) {
  const outFile = path.join(matchesPath, `matchDetails-${date}.json`);
  if (fs.existsSync(outFile)) {
    console.log(`✔ Skipping fetch; list exists for ${date}`);
    return;
  }

  try {
    await randomSleep(2500, 3200);
    const stats: MatchStat[] = await HLTV.getMatchesStats({
      startDate: date,
      endDate: date,
      delayBetweenPageRequests: 5500
    });

    const matchDetails = stats.map(match => {
      const team1Name = formatTeamName(match.team1.name);
      const team2Name = formatTeamName(match.team2.name);
      return {
        mapStatsId: match.mapStatsId,
        match: `${team1Name}-vs-${team2Name}`,
        date
      };
    });

    fs.writeFileSync(outFile, JSON.stringify(matchDetails, null, 2));
    console.log(`✔ ${date}: wrote ${matchDetails.length} matches → ${outFile}`);
    await randomSleep(2500, 3200);
  } catch (error: any) {
    const msg = String(error?.message || error);
    if (msg.includes('Access denied') && retryCount > 0) {
      console.warn(`⏳ ${date}: access denied. Retrying... (${retryCount})`);
      await sleep(retryCount === 2 ? 60_000 : 300_000);
      return getMatchesStats(date, retryCount - 1);
    }
    console.error(`✖ Unhandled error fetching matches for ${date}:`, error);
  }
}

async function processMatchDetails(date: string, retryCount = 2) {
  const outputFolder = path.join(detailsPath, date.replace(/-/g, ''));

  const listFile = path.join(matchesPath, `matchDetails-${date}.json`);
  if (!fs.existsSync(listFile)) {
    console.warn(`⚠ No match list for ${date} at ${listFile}, skipping details`);
    return;
  }

  const matchDetails: Array<{ mapStatsId: number; match: string; date: string }> =
    JSON.parse(fs.readFileSync(listFile, 'utf-8'));

  fs.mkdirSync(outputFolder, { recursive: true });

  try {
    for (const match of matchDetails) {
      const outFile = path.join(outputFolder, `${match.mapStatsId}.json`);
      if (fs.existsSync(outFile)) {
        console.log(`✔ ${date}: skipping ${match.mapStatsId} (already exists)`);
        continue;
      }
      await randomSleep(2500, 3200);
      const url = constructURL(match.mapStatsId, match.match);

      const flareSolverrURL = 'http://localhost:8191/v1';
      const response = await fetch(flareSolverrURL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmd: 'request.get', url, maxTimeout: 60000 })
      });

      const data = (await response.json()) as FlareSolverrResponse;

      fs.writeFileSync(outFile, JSON.stringify(data, null, 2), 'utf-8');
      console.log(`✔ ${date}: saved ${match.mapStatsId} → ${outFile}`);
      await randomSleep(2500, 3200);
    }
  } catch (error: any) {
    const msg = String(error?.message || error);
    if (msg.includes('Access denied') && retryCount > 0) {
      console.warn(`⏳ ${date}: details denied. Retrying in 60–90s... (${retryCount})`);
      await randomSleep(60_000, 90_000);
      return processMatchDetails(date, retryCount - 1);
    }
    console.error(`✖ Unhandled error processing details for ${date}:`, error);

    try {
      const files = fs.readdirSync(outputFolder);
      if (!files.length) fs.rmdirSync(outputFolder);
    } catch {}
  }
}

const dates = generateDateRange(startDate, endDate);

jest.setTimeout(60 * 60 * 1000); // 1 hour
test('Process all dates sequentially', async () => {
  for (const date of dates) {
    console.log(`\n==== ${date} ====`);
    await getMatchesStats(date);
    await processMatchDetails(date);
  }
});

