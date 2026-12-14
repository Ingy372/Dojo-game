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
