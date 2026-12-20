// Beta tracking (Dec 14): the database part. Two tables in Cloudflare's D1 database (SQLite):
// `events` (play notes) and `feedback` (what testers wrote). The tables are made on first use,
// so nobody has to run a set-up command.

import type { CleanBatch, CleanFeedback } from './validate';
import type { ReportRows } from './report';

/** The small part of Cloudflare's D1 database that this code uses. */
export interface D1Statement {
  bind(...values: unknown[]): D1Statement;
  run(): Promise<unknown>;
  all<T = Record<string, unknown>>(): Promise<{ results: T[] }>;
}
export interface D1Database {
  prepare(sql: string): D1Statement;
  batch<T = Record<string, unknown>>(statements: D1Statement[]): Promise<Array<{ results: T[] }>>;
}

export const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tester TEXT NOT NULL,
    session INTEGER NOT NULL,
    event TEXT NOT NULL,
    data TEXT NOT NULL,
    client_ms INTEGER NOT NULL,
    build TEXT NOT NULL,
    device TEXT NOT NULL,
    at INTEGER NOT NULL
  )`,
  `CREATE INDEX IF NOT EXISTS events_event ON events (event)`,
  `CREATE INDEX IF NOT EXISTS events_tester ON events (tester)`,
  `CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tester TEXT NOT NULL,
    scene TEXT NOT NULL,
    tags TEXT NOT NULL,
    text TEXT NOT NULL,
    build TEXT NOT NULL,
    device TEXT NOT NULL,
    at INTEGER NOT NULL
  )`,
];

// Once per running copy of the server (Cloudflare starts a fresh copy now and then).
const ready = new WeakSet<object>();

export async function ensureTables(db: D1Database): Promise<void> {
  if (ready.has(db)) return;
  await db.batch(SCHEMA.map((sql) => db.prepare(sql)));
  ready.add(db);
}

/** Stores a whole batch with one database call. `at` is the server's clock (milliseconds). */
export async function insertEvents(db: D1Database, batch: CleanBatch, at: number): Promise<void> {
  await ensureTables(db);
  await db
    .prepare(
      `INSERT INTO events (tester, session, event, data, client_ms, build, device, at)
       SELECT ?1, json_extract(value, '$.s'), json_extract(value, '$.e'), json_extract(value, '$.d'), json_extract(value, '$.t'), ?2, ?3, ?4
       FROM json_each(?5)`,
    )
    .bind(batch.tester, batch.build, batch.device, at, JSON.stringify(batch.events))
    .run();
}

export async function insertFeedback(db: D1Database, f: CleanFeedback, at: number): Promise<void> {
  await ensureTables(db);
  await db
    .prepare(`INSERT INTO feedback (tester, scene, tags, text, build, device, at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)`)
    .bind(f.tester, f.scene, f.tags.join(', '), f.text, f.build, f.device, at)
    .run();
}

/**
 * The report's questions. The database does the counting (so the page stays fast however many
 * notes there are); report.ts turns these short lists into the page.
 */
export const REPORT_SQL: Record<keyof ReportRows, string> = {
  testers: `SELECT tester, COUNT(DISTINCT session) AS sessions, MIN(at) AS first_at, MAX(at) AS last_at, MAX(device) AS device
            FROM events GROUP BY tester ORDER BY last_at DESC LIMIT 300`,
  starts: `SELECT e.tester AS tester, COUNT(DISTINCT json_extract(e.data, '$.day')) AS days,
                  MAX(json_extract(e.data, '$.tier')) AS tier
           FROM events e WHERE e.event = 'session_start' GROUP BY e.tester LIMIT 300`,
  play: `SELECT tester, COUNT(*) AS sessions, SUM(secs) AS secs FROM (
           SELECT tester, session, MAX(json_extract(data, '$.secs')) AS secs
           FROM events WHERE event = 'session_end' GROUP BY tester, session
         ) GROUP BY tester LIMIT 300`,
  tut: `SELECT tester, json_extract(data, '$.step') AS step, MIN(json_extract(data, '$.secs')) AS secs
        FROM events WHERE event = 'tut' GROUP BY tester, step LIMIT 5000`,
  rooms: `SELECT json_extract(data, '$.i') AS i, COUNT(*) AS n FROM events WHERE event = 'room' GROUP BY 1 ORDER BY 1 LIMIT 60`,
  kos: `SELECT json_extract(data, '$.i') AS i, json_extract(data, '$.room') AS room, COUNT(*) AS n, COUNT(DISTINCT tester) AS testers
        FROM events WHERE event = 'ko' GROUP BY 1, 2 ORDER BY n DESC LIMIT 100`,
  runs: `SELECT event, json_extract(data, '$.result') AS result, COUNT(*) AS n, COUNT(DISTINCT tester) AS testers
         FROM events WHERE event IN ('run_start', 'run_end') GROUP BY 1, 2 LIMIT 20`,
  scenes: `SELECT json_extract(data, '$.name') AS name, COUNT(*) AS n, COUNT(DISTINCT tester) AS testers
           FROM events WHERE event = 'scene' GROUP BY 1 ORDER BY n DESC LIMIT 30`,
  errors: `SELECT json_extract(data, '$.msg') AS msg, COUNT(*) AS n, COUNT(DISTINCT tester) AS testers, MAX(at) AS last_at, MAX(build) AS build
           FROM events WHERE event = 'error' GROUP BY 1 ORDER BY n DESC LIMIT 50`,
  events: `SELECT event, COUNT(*) AS n, COUNT(DISTINCT tester) AS testers FROM events GROUP BY event ORDER BY n DESC LIMIT 60`,
  feedback: `SELECT tester, scene, tags, text, device, at FROM feedback ORDER BY id DESC LIMIT 300`,
};

export async function loadReportRows(db: D1Database): Promise<ReportRows> {
  await ensureTables(db);
  const keys = Object.keys(REPORT_SQL) as Array<keyof ReportRows>;
  const answers = await db.batch(keys.map((k) => db.prepare(REPORT_SQL[k])));
  const rows: Record<string, unknown[]> = {};
  keys.forEach((k, i) => (rows[k] = answers[i]?.results ?? []));
  return rows as unknown as ReportRows;
}

/**
 * Dec 15 (Jay: "add what you need to accurately track the play test"): more tables for the report, mostly
 * for tuning the game. Each is one question the database answers; the page shows the rows as they come.
 * `j('x')` reads field x of a note.
 */
export interface ExtraTable {
  title: string;
  note: string;
  head: string[];
  rows: Array<Array<string | number | null>>;
}

const j = (k: string): string => `json_extract(data, '$.${k}')`;
const avg = (k: string, when = 'room'): string => `ROUND(AVG(CASE WHEN event = '${when}' THEN ${j(k)} END))`;

export const EXTRA_SQL: Array<{ title: string; note: string; head: string[]; sql: string }> = [
  {
    title: 'Every room: how hard it is',
    note: 'One row per room and kind of device. "Lowest health" is the lowest the player got, as a percent. COUNTER taps against Perfect Counters shows whether the timing is being found. Rooms with knock-outs come first.',
    head: ['Room', 'Kind', 'Device', 'Cleared', 'Knock-outs', 'Health lost', 'Lowest health %', 'Seconds', 'Perfect Counters', 'COUNTER taps', 'Blocks', 'Hits taken', 'Kicks', 'Dashes', 'Frames a second', 'Lowest frames'],
    sql: `SELECT ${j('room')}, MAX(${j('kind')}), device, SUM(event = 'room'), SUM(event = 'ko'), ${avg('dmg')}, ${avg('low')}, ${avg('secs')}, ${avg('perfects')},
                 ${avg('taps')}, ${avg('blocks')}, ${avg('hits')}, ${avg('strikes')}, ${avg('dashes')}, ${avg('fps')}, MIN(${j('fpsLow')})
          FROM events WHERE event IN ('room', 'ko') GROUP BY 1, 3 ORDER BY 5 DESC, 6 DESC LIMIT 300`,
  },
  {
    title: 'Knock-outs: what did it',
    note: 'The kind of enemy that landed the last hit, the wave, and how the player was fighting when it happened.',
    head: ['Room', 'Last hit by', 'Wave', 'Times', 'Testers', 'Seconds into the room', 'Perfect Counters', 'COUNTER taps', 'Hits taken', 'Kicks', 'Dashes', 'Player level', 'Difficulty'],
    sql: `SELECT ${j('room')}, ${j('by')}, ${j('wave')}, COUNT(*), COUNT(DISTINCT tester), ROUND(AVG(${j('secs')})), ROUND(AVG(${j('perfects')})), ROUND(AVG(${j('taps')})),
                 ROUND(AVG(${j('hits')})), ROUND(AVG(${j('strikes')})), ROUND(AVG(${j('dashes')})), ROUND(AVG(${j('level')})), ${j('diff')}
          FROM events WHERE event = 'ko' GROUP BY 1, 2, 3, 13 ORDER BY 4 DESC LIMIT 100`,
  },
  {
    title: 'Climbs by belt and difficulty',
    note: 'How climbs ended. Touch, mouse and keys are the average presses in one climb, so we can see how computer players play.',
    head: ['Belt', 'Difficulty', 'Device', 'Result', 'Climbs', 'Testers', 'Rooms cleared', 'Seconds', 'Touch taps', 'Mouse clicks', 'Key presses'],
    sql: `SELECT ${j('tier')}, ${j('diff')}, device, ${j('result')}, COUNT(*), COUNT(DISTINCT tester), ROUND(AVG(${j('rooms')}), 1), ROUND(AVG(${j('secs')})),
                 ROUND(AVG(${j('touch')})), ROUND(AVG(${j('mouse')})), ROUND(AVG(${j('keys')}))
          FROM events WHERE event = 'run_end' AND ${j('tutorial')} = 0 GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 3, 4 LIMIT 100`,
  },
  {
    title: 'Where play stopped',
    note: 'The screen (and the room, in a climb) each play session was on when the game was last closed or put away.',
    head: ['Screen', 'Room', 'Sessions', 'Testers'],
    sql: `SELECT ${j('scene')}, COALESCE(${j('room')}, ''), COUNT(*), COUNT(DISTINCT tester)
          FROM events WHERE event = 'session_end' AND id IN (SELECT MAX(id) FROM events WHERE event = 'session_end' GROUP BY tester, session)
          GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 60`,
  },
  {
    title: 'Speed on each device',
    note: 'Frames a second in fights for each tester (60 is smooth; under 40 feels slow), from their room notes.',
    head: ['Tester', 'Device', 'Rooms', 'Frames a second', 'Lowest'],
    sql: `SELECT substr(tester, 1, 4), device, COUNT(*), ROUND(AVG(${j('fps')})), MIN(${j('fpsLow')})
          FROM events WHERE event = 'room' AND ${j('fps')} IS NOT NULL GROUP BY tester, device ORDER BY 4 LIMIT 300`,
  },
  {
    title: 'Opening the game',
    note: 'Seconds from tapping the link to the first screen.',
    head: ['Device', 'Times opened', 'Usual seconds', 'Slowest seconds'],
    sql: `SELECT device, COUNT(*), ROUND(AVG(${j('ms')}) / 1000.0, 1), ROUND(MAX(${j('ms')}) / 1000.0, 1) FROM events WHERE event = 'loaded' GROUP BY 1 LIMIT 10`,
  },
  {
    title: 'Insights: offered and picked',
    note: 'An Insight that is offered often and almost never picked is weak or unclear; one that is always picked may be too strong.',
    head: ['Insight', 'Offered', 'Picked'],
    sql: `SELECT id, COUNT(*), SUM(picked) FROM (
            SELECT ${j('a')} AS id, ${j('a')} = ${j('pick')} AS picked FROM events WHERE event = 'insight'
            UNION ALL SELECT ${j('b')}, ${j('b')} = ${j('pick')} FROM events WHERE event = 'insight'
            UNION ALL SELECT ${j('c')}, ${j('c')} = ${j('pick')} FROM events WHERE event = 'insight'
          ) WHERE id <> '' GROUP BY 1 ORDER BY 2 DESC LIMIT 100`,
  },
  {
    title: 'What players walk in with',
    note: 'Counted at the start of each climb: the Strike, stance, kata power and self-defense power picked.',
    head: ['Slot', 'Pick', 'Climbs', 'Testers'],
    sql: ['strike', 'stance', 'kata', 'defense', 'virtue']
      .map((k) => `SELECT '${k}' AS slot, ${j(k)} AS pick, COUNT(*) AS n, COUNT(DISTINCT tester) AS t FROM events WHERE event = 'run_start' AND ${j(k)} IS NOT NULL GROUP BY 2`)
      .join(' UNION ALL ') + ' ORDER BY 1, 3 DESC LIMIT 200',
  },
  {
    title: 'Level, gear and coins at the start of climbs',
    note: 'The newest climb of each tester. "Rare or better" counts worn pieces.',
    head: ['Tester', 'Belt', 'Level', 'Climbs started', 'Gear worn', 'Rare or better', 'Pieces in the bag', 'Coins', 'Difficulty'],
    sql: `SELECT substr(tester, 1, 4), ${j('tier')}, ${j('level')}, ${j('runs')}, ${j('gear')}, ${j('rare')}, ${j('bag')}, ${j('coins')}, ${j('diff')}
          FROM events WHERE event = 'run_start' AND id IN (SELECT MAX(id) FROM events WHERE event = 'run_start' GROUP BY tester) ORDER BY 4 DESC LIMIT 300`,
  },
  {
    title: 'Street Smarts: answers picked',
    note: 'Answer 0 is the best answer in the script (on screen the order is mixed). "First tries" is how often it was the very first answer picked.',
    head: ['Lesson', 'Question', 'Answer', 'Stars', 'First tries', 'Times picked'],
    sql: `SELECT ${j('id')}, ${j('q')}, ${j('pick')}, MAX(${j('stars')}), SUM(${j('first')}), COUNT(*) FROM events WHERE event = 'ss_pick' GROUP BY 1, 2, 3 ORDER BY 1, 2, 3 LIMIT 300`,
  },
  {
    title: 'Parts of the game opened',
    note: 'Training Board tabs, My Path, the Book, Decorate and Settings. A part few testers open may be hard to find.',
    head: ['Part', 'Times', 'Testers'],
    sql: `SELECT ${j('name')}, COUNT(*), COUNT(DISTINCT tester) FROM events WHERE event = 'view' GROUP BY 1 ORDER BY 3 DESC, 2 DESC LIMIT 60`,
  },
  // Dec 20: the notes added before the first beta link went out.
  {
    title: 'Cut scenes: watched or skipped',
    note: 'How often each story scene was watched to the end or skipped, and the usual seconds in before Skip was tapped.',
    head: ['Scene', 'Watched', 'Skipped', 'Testers', 'Seconds before Skip'],
    sql: `SELECT ${j('name')}, SUM(${j('skipped')} = 0), SUM(${j('skipped')} = 1), COUNT(DISTINCT tester), ROUND(AVG(CASE WHEN ${j('skipped')} = 1 THEN ${j('secs')} END))
          FROM events WHERE event = 'cutscene' GROUP BY 1 ORDER BY 1 LIMIT 60`,
  },
  {
    title: 'Settings changed',
    note: 'A change of difficulty from steady to guided is the clearest sign the game felt too hard. Music and sound are steps 0 to 5.',
    head: ['Setting', 'From', 'To', 'Times', 'Testers'],
    sql: `SELECT ${j('name')}, ${j('from')}, ${j('to')}, COUNT(*), COUNT(DISTINCT tester) FROM events WHERE event = 'setting' GROUP BY 1, 2, 3 ORDER BY 1, 5 DESC LIMIT 100`,
  },
  {
    title: 'Full self-defense sets',
    note: 'A belt\'s whole set played in a row. "Clean" is the usual number of techniques done with no miss.',
    head: ['Belt', 'Finished', 'Testers', 'Misses', 'Clean', 'Techniques', 'Watched first'],
    sql: `SELECT ${j('belt')}, COUNT(*), COUNT(DISTINCT tester), ROUND(AVG(${j('wrong')}), 1), ROUND(AVG(${j('clean')}), 1), MAX(${j('of')}), SUM(${j('watch')} = 1)
          FROM events WHERE event = 'set_done' GROUP BY 1 ORDER BY 2 DESC LIMIT 40`,
  },
  {
    title: 'Where the feedback box was opened',
    note: 'Opened is not the same as sent: what was sent is at the top of this page.',
    head: ['From', 'Times', 'Testers'],
    sql: `SELECT ${j('from')}, COUNT(*), COUNT(DISTINCT tester) FROM events WHERE event = 'feedback_open' GROUP BY 1 ORDER BY 2 DESC LIMIT 20`,
  },
];

/** Runs the extra questions. One that fails (an old database, say) just shows as empty. */
export async function loadExtraTables(db: D1Database): Promise<ExtraTable[]> {
  await ensureTables(db);
  const out: ExtraTable[] = [];
  for (const q of EXTRA_SQL) {
    let rows: Array<Array<string | number | null>> = [];
    try {
      const res = await db.prepare(q.sql).all();
      rows = ((res.results ?? []) as Array<Record<string, string | number | null>>).map((r) => Object.values(r));
    } catch {
      rows = [];
    }
    out.push({ title: q.title, note: q.note, head: q.head, rows });
  }
  return out;
}
