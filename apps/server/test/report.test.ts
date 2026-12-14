import { describe, expect, it } from 'vitest';
import { buildReport, duration, escapeHtml, median, messagePage, renderReport, testerLabel, type ReportRows } from '../src/report';

const EMPTY: ReportRows = { testers: [], starts: [], play: [], tut: [], rooms: [], kos: [], runs: [], scenes: [], errors: [], events: [], feedback: [] };

const ROWS: ReportRows = {
  testers: [
    { tester: 'aaaaaa1111111111', sessions: 3, first_at: 1000, last_at: 9000, device: 'phone' },
    { tester: 'bbbbbb2222222222', sessions: 1, first_at: 2000, last_at: 3000, device: 'tablet' },
  ],
  starts: [{ tester: 'aaaaaa1111111111', days: 2, tier: 1 }],
  play: [
    { tester: 'aaaaaa1111111111', sessions: 3, secs: 1800 },
    { tester: 'bbbbbb2222222222', sessions: 1, secs: 600 },
  ],
  tut: [
    { tester: 'aaaaaa1111111111', step: 'move', secs: 10 },
    { tester: 'bbbbbb2222222222', step: 'move', secs: 30 },
    { tester: 'aaaaaa1111111111', step: 'counter', secs: 95 },
    { tester: 'aaaaaa1111111111', step: null, secs: 1 },
  ],
  rooms: [{ i: 0, n: 5 }, { i: 1, n: 3 }],
  kos: [{ i: 1, room: 'w-brute-and-swarm', n: 2, testers: 2 }, { i: 4, room: 'boss', n: 1, testers: 1 }],
  runs: [
    { event: 'run_start', result: null, n: 6, testers: 2 },
    { event: 'run_end', result: 'won', n: 2, testers: 1 },
    { event: 'run_end', result: 'lost', n: 3, testers: 2 },
  ],
  scenes: [{ name: 'Home', n: 12, testers: 2 }],
  errors: [{ msg: 'x is not a function (index-abc.js:1)', n: 4, testers: 2, last_at: 8000, build: '2026-12-14' }],
  events: [{ event: 'scene', n: 12, testers: 2 }],
  feedback: [{ tester: 'bbbbbb2222222222', scene: 'Game', tags: 'Bug, Too hard', text: 'The <boss> is "hard" & fast', device: 'tablet', at: 5000 }],
};

describe('beta tracking: the report', () => {
  it('adds up testers, sessions and play time', () => {
    const r = buildReport(ROWS);
    expect(r.testerCount).toBe(2);
    expect(r.sessionCount).toBe(4);
    expect(r.totalSecs).toBe(2400);
    expect(r.avgSecsPerTester).toBe(1200);
    expect(r.avgSecsPerSession).toBe(600);
    expect(r.testers[0]).toMatchObject({ label: 'T-aaaaaa', days: 2, tier: 1, secs: 1800 });
    // No session_start arrived for the second tester yet: still one day, belt unknown.
    expect(r.testers[1]).toMatchObject({ label: 'T-bbbbbb', days: 1, tier: null, secs: 600 });
  });

  it('builds the tutorial funnel: testers per step and the middle time', () => {
    expect(buildReport(ROWS).funnel).toEqual([
      { step: 'move', testers: 2, medianSecs: 20 },
      { step: 'counter', testers: 1, medianSecs: 95 },
    ]);
    expect(median([5, 1, 9])).toBe(5);
    expect(median([])).toBe(0);
  });

  it('counts runs and knock-outs room by room', () => {
    const r = buildReport(ROWS);
    expect(r.runs).toEqual({ started: 6, startedBy: 2, won: 2, lost: 3, rested: 0 });
    expect(r.rooms).toEqual([
      { room: 1, cleared: 5, knockOuts: 0 },
      { room: 2, cleared: 3, knockOuts: 2 },
      { room: 5, cleared: 0, knockOuts: 1 },
    ]);
    expect(r.knockOutRooms[0]).toEqual({ room: 2, name: 'w-brute-and-swarm', n: 2, testers: 2 });
  });

  it('an empty database still makes a page', () => {
    const r = buildReport(EMPTY);
    expect(r.testerCount).toBe(0);
    expect(r.avgSecsPerTester).toBe(0);
    const html = renderReport(r, 0);
    expect(html).toContain('No feedback yet.');
    expect(html).toContain('No testers yet.');
  });

  it('the page never lets a tester\'s words act as page code, and never shows a whole tester number', () => {
    const html = renderReport(buildReport(ROWS), 10_000);
    expect(html).toContain('The &lt;boss&gt; is &quot;hard&quot; &amp; fast');
    expect(html).not.toContain('<boss>');
    expect(html).not.toContain('bbbbbb2222222222');
    expect(html).toContain('T-bbbbbb');
    expect(html).toContain('<span class="tag">Too hard</span>');
    expect(html).toContain('w-brute-and-swarm');
    expect(messagePage('A <b>', ['one & two'])).toContain('one &amp; two');
  });

  it('says times in plain words', () => {
    expect(duration(45)).toBe('45 sec');
    expect(duration(12 * 60)).toBe('12 min');
    expect(duration(3900)).toBe('1 h 05 min');
    expect(escapeHtml("<a href='x'>")).toBe('&lt;a href=&#39;x&#39;&gt;');
    expect(testerLabel('abcdef0123')).toBe('T-abcdef');
  });
});
