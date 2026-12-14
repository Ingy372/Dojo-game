// Runs the real server code against a real SQLite database kept in memory (the same kind of
// database Cloudflare's D1 is), so the SQL itself is checked, not just the code around it.
import { describe, expect, it } from 'vitest';
import worker, { handleApi, type Env } from '../src/index';
import type { D1Database, D1Statement } from '../src/store';

declare const process: { getBuiltinModule?: (id: string) => any };

interface Sqlite {
  prepare(sql: string): { all(...p: unknown[]): unknown[]; run(...p: unknown[]): unknown };
}

function openSqlite(): Sqlite | null {
  try {
    const mod = process.getBuiltinModule?.('node:sqlite');
    return mod ? new mod.DatabaseSync(':memory:') : null;
  } catch {
    return null;
  }
}

/** A stand-in for Cloudflare's D1 on top of Node's own SQLite. */
function fakeD1(db: Sqlite): D1Database {
  const statement = (sql: string, params: unknown[] = []): D1Statement & { exec(): { results: any[] } } => ({
    bind: (...values: unknown[]) => statement(sql, values),
    exec: () => {
      const s = db.prepare(sql);
      if (/^\s*select/i.test(sql)) return { results: s.all(...(params as [])) as any[] };
      s.run(...(params as []));
      return { results: [] };
    },
    run: async () => statement(sql, params).exec(),
    all: async () => statement(sql, params).exec() as any,
  });
  return { prepare: (sql) => statement(sql), batch: async (list) => list.map((s) => (s as any).exec()) };
}

const sqlite = openSqlite();
const ASSETS = { fetch: async () => new Response('the game', { status: 200 }) };
const ID_A = 'aaaaaa1111111111';
const ID_B = 'bbbbbb2222222222';

const post = (path: string, body: unknown, headers: Record<string, string> = {}) =>
  new Request(`https://game.example${path}`, { method: 'POST', body: typeof body === 'string' ? body : JSON.stringify(body), headers });

describe.skipIf(!sqlite)('beta tracking: the server, end to end', () => {
  const env: Env = { ASSETS, DB: fakeD1(sqlite!), REPORT_CODE: 'maple-42' };
  const send = (id: string, events: unknown[], dev = 'phone') => handleApi(post('/api/t', { v: 1, id, b: 'build-1', dev, events }), env, 1_800_000_000_000);

  it('stores batches and feedback, then shows them in the report', async () => {
    const a = await send(ID_A, [
      { s: 1, t: 0, e: 'session_start', d: { day: '2026-12-15', tier: 1, diff: 'standard' } },
      { s: 1, t: 10, e: 'scene', d: { name: 'Title' } },
      { s: 1, t: 2000, e: 'scene', d: { name: 'Home' } },
      { s: 1, t: 3000, e: 'tut', d: { step: 'move', secs: 12 } },
      { s: 1, t: 3500, e: 'tut', d: { step: 'move', secs: 40 } },
      { s: 1, t: 4000, e: 'run_start', d: { tier: 1, diff: 'standard' } },
      { s: 1, t: 5000, e: 'room', d: { i: 0, secs: 31, dmg: 12, perfects: 2 } },
      { s: 1, t: 6000, e: 'ko', d: { i: 1, room: 'w-brute-and-swarm' } },
      { s: 1, t: 6001, e: 'run_end', d: { result: 'lost', secs: 80 } },
      { s: 1, t: 7000, e: 'session_end', d: { secs: 300 } },
      { s: 1, t: 9000, e: 'session_end', d: { secs: 420 } },
      { s: 2, t: 0, e: 'session_start', d: { day: '2026-12-16', tier: 1 } },
      { s: 2, t: 100, e: 'error', d: { msg: 'boom (index.js:1)' } },
      { s: 2, t: 9000, e: 'session_end', d: { secs: 180 } },
    ]);
    expect(a.status).toBe(200);
    const b = await send(ID_B, [
      { s: 1, t: 0, e: 'session_start', d: { day: '2026-12-15', tier: 3 } },
      { s: 1, t: 3000, e: 'tut', d: { step: 'move', secs: 20 } },
      { s: 1, t: 100, e: 'error', d: { msg: 'boom (index.js:1)' } },
      { s: 1, t: 200, e: 'run_start', d: {} },
      { s: 1, t: 300, e: 'run_end', d: { result: 'won', secs: 200 } },
      { s: 1, t: 9000, e: 'session_end', d: { secs: 600 } },
    ], 'tablet');
    expect(b.status).toBe(200);
    const fb = await handleApi(post('/api/feedback', { id: ID_B, dev: 'tablet', scene: 'Game', tags: ['Fun!'], text: 'I liked <the> dragon' }), env, 1_800_000_100_000);
    expect(fb.status).toBe(200);

    const res = await handleApi(new Request('https://game.example/api/report?code=maple-42'), env, 1_800_000_200_000);
    expect(res.status).toBe(200);
    expect(res.headers.get('Cache-Control')).toBe('no-store');
    const html = await res.text();
    expect(html).toContain('<b>2</b>testers');
    expect(html).toContain('<b>3</b>play sessions');
    // 420 (the longest note of session 1) + 180 + 600 seconds = 20 minutes.
    expect(html).toContain('<b>20 min</b>played in all');
    expect(html).toContain('I liked &lt;the&gt; dragon');
    expect(html).toContain('<td>move</td><td>2 (100%)</td><td>16 sec</td>');
    expect(html).toContain('2 started (by 2 testers). Of the 2 that ended: 1 won, 1 ended in a knock-out, 0 ended by resting.');
    expect(html).toContain('<td>Room 2</td><td>0</td><td>1</td>');
    expect(html).toContain('<td>boom (index.js:1)</td><td>2</td><td>2</td>');
    expect(html).toContain('<td>T-aaaaaa</td><td>phone</td><td>1</td><td>2</td><td>2</td><td>10 min</td>');
    expect(html).not.toContain(ID_A);
  });

  it('the report needs the right code', async () => {
    expect((await handleApi(new Request('https://game.example/api/report'), env, 0)).status).toBe(403);
    expect((await handleApi(new Request('https://game.example/api/report?code=wrong'), env, 0)).status).toBe(403);
    const unset = await handleApi(new Request('https://game.example/api/report?code='), { ...env, REPORT_CODE: undefined }, 0);
    expect(unset.status).toBe(503);
    expect(await unset.text()).not.toContain('testers');
  });

  it('turns away other sites, huge posts and nonsense', async () => {
    const good = { id: ID_A, events: [{ s: 1, t: 0, e: 'scene' }] };
    expect((await handleApi(post('/api/t', good, { Origin: 'https://other.example' }), env, 0)).status).toBe(403);
    expect((await handleApi(post('/api/t', good, { Origin: 'https://game.example' }), env, 0)).status).toBe(200);
    expect((await handleApi(post('/api/t', 'x'.repeat(70_000)), env, 0)).status).toBe(413);
    expect((await handleApi(post('/api/t', '{not json'), env, 0)).status).toBe(400);
    expect((await handleApi(post('/api/t', { id: ID_A, events: [] }), env, 0)).status).toBe(400);
    expect((await handleApi(post('/api/feedback', { id: ID_A, text: '' }), env, 0)).status).toBe(400);
    expect((await handleApi(new Request('https://game.example/api/t'), env, 0)).status).toBe(404);
    expect((await handleApi(post('/api/nothing', {}), env, 0)).status).toBe(404);
  });
});

describe('beta tracking: the server without a database', () => {
  it('passes everything that is not /api/ straight to the game files', async () => {
    const res = await worker.fetch(new Request('https://game.example/index.html'), { ASSETS });
    expect(await res.text()).toBe('the game');
    const missing = await worker.fetch(new Request('https://game.example/apiary'), { ASSETS });
    expect(await missing.text()).toBe('the game');
  });

  it('answers quietly when there is no database, and never crashes', async () => {
    const env: Env = { ASSETS, REPORT_CODE: 'maple-42' };
    expect((await worker.fetch(post('/api/t', { id: ID_A, events: [{ s: 1, t: 0, e: 'scene' }] }), env)).status).toBe(503);
    expect((await worker.fetch(new Request('https://game.example/api/report?code=maple-42'), env)).status).toBe(503);
    const broken: Env = { ASSETS, DB: { prepare: () => { throw new Error('down'); }, batch: async () => [] } };
    expect((await worker.fetch(post('/api/t', { id: ID_A, events: [{ s: 1, t: 0, e: 'scene' }] }), broken)).status).toBe(500);
  });
});
