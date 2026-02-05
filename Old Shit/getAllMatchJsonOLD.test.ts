//////////////////////////////////////////////////////////////////
// DATE RANGE
//////////////////////////////////////////////////////////////////
const START_DATE = '2024-08-24';
const END_DATE   = '2024-09-30';
//////////////////////////////////////////////////////////////////

// Import deps (CommonJS-friendly style to avoid default-import errors)
import HLTV from 'hltv';
import * as fs from 'fs';
import * as path from 'path';
import fetch from 'node-fetch-commonjs';

// ------------------------------
// Simple date helpers (no date-fns)
// ------------------------------
function toISODate(d: Date) {
  // YYYY-MM-DD
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}
function parseISODate(s: string) {
  const [y, m, d] = s.split('-').map(Number);
  return new Date(y, (m - 1), d);
}
function addDays(d: Date, days: number) {
  const nd = new Date(d);
  nd.setDate(nd.getDate() + days);
  return nd;
}
function generateDateRange(start: string, end: string) {
  const s = parseISODate(start);
  const e = parseISODate(end);
  const out: string[] = [];
  for (let dt = new Date(s); dt <= e; dt = addDays(dt, 1)) {
    out.push(toISODate(dt));
  }
  return out;
}

// ------------------------------
// File system + timing helpers
// ------------------------------
function sleep(ms: number) {
  return new Promise((res) => setTimeout(res, ms));
}
function randomSleep(min: number, max: number) {
  return sleep(Math.floor(Math.random() * (max - min + 1) + min));
}

function ensureDir(p: string) {
  if (!fs.existsSync(p)) fs.mkdirSync(p, { recursive: true });
}

// ------------------------------
// Paths
// ------------------------------
const matchesPath = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\All_Games';
const detailsPath = 'C:\\Users\\Stoner2\\Desktop\\All CS DATA\\All_Games_Json';
ensureDir(matchesPath);
ensureDir(detailsPath);

// ------------------------------
// Types
// ------------------------------
interface MatchStat {
  mapStatsId: number;
  team1: { name: string };
  team2: { name: string };
}
interface FlareSolverrResponse {
  solution?: { content?: string };
}

// ------------------------------
// Core logic
// ------------------------------
function formatTeamName(name: string) {
  return name
    .toLowerCase()
    .replace(/[.,\/#!$%\^&\*;:{}=\-_`~()]/g, '')
    .replace(/\s+/g, '-');
}
function matchUrl(mapStatsId: number, descriptor: string) {
  return `https://www.hltv.org/stats/matches/mapstatsid/${mapStatsId}/${descriptor}`;
}

async function getMatchesStats(date: string, retry = 2) {
  const outFile = path.join(matchesPath, `matchDetails-${date}.json`);
  if (fs.existsSync(outFile)) {
    console.log(`✔ ${date}: match list already exists, skipping fetch`);
    return;
  }
  try {
    await randomSleep(3000, 3500);
    const stats: MatchStat[] = await HLTV.getMatchesStats({
      startDate: date,
      endDate: date,
      delayBetweenPageRequests: 5500
    });
    const matchDetails = stats.map((m) => {
      const t1 = formatTeamName(m.team1.name);
      const t2 = formatTeamName(m.team2.name);
      return { mapStatsId: m.mapStatsId, match: `${t1}-vs-${t2}`, date };
    });
    fs.writeFileSync(outFile, JSON.stringify(matchDetails, null, 2));
    console.log(`✔ ${date}: wrote ${matchDetails.length} matches → ${outFile}`);
    await randomSleep(3000, 3500);
  } catch (err: any) {
    const msg = String(err?.message || err);
    if (msg.includes('Access denied') && retry > 0) {
      console.warn(`⏳ ${date}: access denied. Retrying after backoff... (${retry})`);
      await sleep(retry === 2 ? 60_000 : 300_000);
      return getMatchesStats(date, retry - 1);
    }
    console.error(`✖ ${date}: getMatchesStats failed →`, err);
  }
}

async function processMatchDetails(date: string, retry = 2) {
  const outputFolder = path.join(detailsPath, date.replace(/-/g, ''));
  if (fs.existsSync(outputFolder)) {
    console.log(`✔ ${date}: details folder exists, skipping`);
    return;
  }

  const listFile = path.join(matchesPath, `matchDetails-${date}.json`);
  if (!fs.existsSync(listFile)) {
    console.warn(`⚠ ${date}: no match list at ${listFile}, skipping details`);
    return;
  }

  const matches = JSON.parse(fs.readFileSync(listFile, 'utf-8')) as Array<{
    mapStatsId: number; match: string; date: string;
  }>;
  ensureDir(outputFolder);

  try {
    for (const m of matches) {
      await randomSleep(3000, 3500);
      const url = matchUrl(m.mapStatsId, m.match);

      // FlareSolverr endpoint
      const flareSolverrURL = 'http://localhost:8191/v1';
      const resp = await fetch(flareSolverrURL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmd: 'request.get', url, maxTimeout: 60000 })
      });

      const data = (await resp.json()) as FlareSolverrResponse;
      const outFile = path.join(outputFolder, `${m.mapStatsId}.json`);
      fs.writeFileSync(outFile, JSON.stringify(data, null, 2), 'utf-8');
      console.log(`✔ ${date}: saved ${m.mapStatsId} → ${outFile}`);
    }
  } catch (err: any) {
    const msg = String(err?.message || err);
    if (msg.includes('Access denied') && retry > 0) {
      console.warn(`⏳ ${date}: details access denied. Retrying after 60–90s... (${retry})`);
      await randomSleep(60_000, 90_000);
      return processMatchDetails(date, retry - 1);
    }
    console.error(`✖ ${date}: processMatchDetails failed →`, err);

    // clean empty dir if nothing saved
    try {
      const files = fs.readdirSync(outputFolder);
      if (!files.length) fs.rmdirSync(outputFolder);
    } catch {}
  }
}

// ------------------------------
// Jest wrapper
// ------------------------------
jest.setTimeout(60 * 60 * 1000); // 1 hour

test('Fetch HLTV match lists + details for date range', async () => {
  const dates = generateDateRange(START_DATE, END_DATE);
  for (const d of dates) {
    console.log(`\n==== ${d} ====`);
    await getMatchesStats(d);
    await processMatchDetails(d);
  }
});
