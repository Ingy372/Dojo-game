// Beta tracking (Dec 14): turns the database's short lists into Jay's report page.
// Pure (no network, no database), so the tests can check it.

/** The lists the database hands back (see REPORT_SQL in store.ts). */
export interface ReportRows {
  testers: Array<{ tester: string; sessions: number; first_at: number; last_at: number; device: string }>;
  starts: Array<{ tester: string; days: number; tier: number | null }>;
  play: Array<{ tester: string; sessions: number; secs: number | null }>;
  tut: Array<{ tester: string; step: string | null; secs: number | null }>;
  rooms: Array<{ i: number | null; n: number }>;
  kos: Array<{ i: number | null; room: string | null; n: number; testers: number }>;
  runs: Array<{ event: string; result: string | null; n: number; testers: number }>;
  scenes: Array<{ name: string | null; n: number; testers: number }>;
  errors: Array<{ msg: string | null; n: number; testers: number; last_at: number; build: string }>;
  events: Array<{ event: string; n: number; testers: number }>;
  feedback: Array<{ tester: string; scene: string; tags: string; text: string; device: string; at: number }>;
}

export interface Report {
  testerCount: number;
  sessionCount: number;
  totalSecs: number;
  avgSecsPerTester: number;
  avgSecsPerSession: number;
  testers: Array<{ label: string; device: string; tier: number | null; sessions: number; days: number; secs: number; firstAt: number; lastAt: number }>;
  funnel: Array<{ step: string; testers: number; medianSecs: number }>;
  runs: { started: number; startedBy: number; won: number; lost: number; rested: number };
  rooms: Array<{ room: number; cleared: number; knockOuts: number }>;
  knockOutRooms: Array<{ room: number; name: string; n: number; testers: number }>;
  scenes: Array<{ name: string; n: number; testers: number }>;
  errors: Array<{ msg: string; n: number; testers: number; lastAt: number; build: string }>;
  events: Array<{ event: string; n: number; testers: number }>;
  feedback: Array<{ label: string; scene: string; tags: string; text: string; device: string; at: number }>;
}

/** A short name for a tester's random number, e.g. "T-4f9a2c". Never a real name. */
export function testerLabel(id: string): string {
  return `T-${id.slice(0, 6)}`;
}

export function median(values: number[]): number {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

const num = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) ? v : 0);

export function buildReport(rows: ReportRows): Report {
  const starts = new Map(rows.starts.map((r) => [r.tester, r]));
  const play = new Map(rows.play.map((r) => [r.tester, r]));
  const testers = rows.testers.map((r) => ({
    label: testerLabel(r.tester),
    device: r.device,
    tier: starts.get(r.tester)?.tier ?? null,
    sessions: num(r.sessions),
    // A tester whose first note is still on its way counts as one day.
    days: Math.max(1, num(starts.get(r.tester)?.days)),
    secs: num(play.get(r.tester)?.secs),
    firstAt: num(r.first_at),
    lastAt: num(r.last_at),
  }));
  const totalSecs = testers.reduce((a, t) => a + t.secs, 0);
  const sessionCount = testers.reduce((a, t) => a + t.sessions, 0);
  const timedSessions = rows.play.reduce((a, r) => a + num(r.sessions), 0);

  // The tutorial funnel: for each step, who reached it and how long it took them (the middle tester).
  const steps = new Map<string, number[]>();
  for (const r of rows.tut) {
    if (typeof r.step !== 'string' || r.step === '') continue;
    const list = steps.get(r.step) ?? [];
    list.push(num(r.secs));
    steps.set(r.step, list);
  }
  const funnel = [...steps.entries()]
    .map(([step, secs]) => ({ step, testers: secs.length, medianSecs: Math.round(median(secs)) }))
    .sort((a, b) => b.testers - a.testers || a.medianSecs - b.medianSecs || a.step.localeCompare(b.step));

  const runCount = (event: string, result?: string) =>
    rows.runs.filter((r) => r.event === event && (result === undefined || r.result === result)).reduce((a, r) => a + num(r.n), 0);
  const runs = {
    started: runCount('run_start'),
    startedBy: rows.runs.filter((r) => r.event === 'run_start').reduce((a, r) => Math.max(a, num(r.testers)), 0),
    won: runCount('run_end', 'won'),
    lost: runCount('run_end', 'lost'),
    rested: runCount('run_end', 'rested'),
  };

  // Room by room: how often it was cleared and how often a player was knocked out there.
  const byRoom = new Map<number, { cleared: number; knockOuts: number }>();
  const at = (i: number) => byRoom.get(i) ?? byRoom.set(i, { cleared: 0, knockOuts: 0 }).get(i)!;
  for (const r of rows.rooms) if (typeof r.i === 'number') at(r.i).cleared += num(r.n);
  for (const r of rows.kos) if (typeof r.i === 'number') at(r.i).knockOuts += num(r.n);
  const rooms = [...byRoom.entries()].sort((a, b) => a[0] - b[0]).map(([i, v]) => ({ room: i + 1, ...v }));

  return {
    testerCount: testers.length,
    sessionCount,
    totalSecs,
    avgSecsPerTester: testers.length ? Math.round(totalSecs / testers.length) : 0,
    avgSecsPerSession: timedSessions ? Math.round(totalSecs / timedSessions) : 0,
    testers,
    funnel,
    runs,
    rooms,
    knockOutRooms: rows.kos.map((r) => ({ room: num(r.i) + 1, name: r.room ?? '?', n: num(r.n), testers: num(r.testers) })),
    scenes: rows.scenes.map((r) => ({ name: r.name ?? '?', n: num(r.n), testers: num(r.testers) })),
    errors: rows.errors.map((r) => ({ msg: r.msg ?? '?', n: num(r.n), testers: num(r.testers), lastAt: num(r.last_at), build: r.build })),
    events: rows.events.map((r) => ({ event: r.event, n: num(r.n), testers: num(r.testers) })),
    feedback: rows.feedback.map((r) => ({ label: testerLabel(r.tester), scene: r.scene, tags: r.tags, text: r.text, device: r.device, at: num(r.at) })),
  };
}

/** "45 sec", "12 min", "1 h 05 min". */
export function duration(secs: number): string {
  const s = Math.max(0, Math.round(secs));
  if (s < 60) return `${s} sec`;
  const m = Math.round(s / 60);
  if (m < 60) return `${m} min`;
  return `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
}

export function escapeHtml(v: unknown): string {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}

/** A time the page shows in Jay's own time zone (a tiny script swaps the text; without it, world time shows). */
function when(ms: number): string {
  if (!ms) return '';
  const iso = new Date(ms).toISOString();
  return `<time datetime="${iso}">${iso.slice(0, 16).replace('T', ' ')} UTC</time>`;
}

function table(head: string[], body: string[][], empty: string): string {
  if (body.length === 0) return `<p class="none">${escapeHtml(empty)}</p>`;
  return `<div class="scroll"><table><thead><tr>${head.map((h) => `<th>${escapeHtml(h)}</th>`).join('')}</tr></thead><tbody>${body
    .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join('')}</tr>`)
    .join('')}</tbody></table></div>`;
}

const STYLE = `
:root{color-scheme:light}
body{margin:0;padding:16px;font:16px/1.45 system-ui,sans-serif;background:#f6f1e6;color:#2a2018}
main{max-width:860px;margin:0 auto}
h1{font-size:24px;margin:0 0 4px}
h2{font-size:19px;margin:28px 0 8px;padding-top:12px;border-top:2px solid #d9c9a8}
p{margin:6px 0}
.small{color:#6b5a48;font-size:14px}
.none{color:#6b5a48;font-style:italic}
.big{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.big div{background:#fff;border:1px solid #d9c9a8;border-radius:10px;padding:10px 14px;min-width:120px}
.big b{display:block;font-size:24px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{border:1px solid #d9c9a8;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#efe4cc;font-size:14px}
.note{background:#fff;border:1px solid #d9c9a8;border-radius:10px;padding:10px 14px;margin:10px 0}
.note p.text{white-space:pre-wrap;font-size:17px}
.tag{display:inline-block;background:#efe4cc;border-radius:8px;padding:1px 8px;margin-right:4px;font-size:14px}
`;

// Shows every time in the reader's own time zone.
const LOCAL_TIMES = `for(const t of document.querySelectorAll('time')){const d=new Date(t.dateTime);if(!isNaN(d))t.textContent=d.toLocaleString(undefined,{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})}`;

export function page(title: string, body: string): string {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>${escapeHtml(
    title,
  )}</title><style>${STYLE}</style></head><body><main>${body}</main><script>${LOCAL_TIMES}</script></body></html>`;
}

/** A page with one plain message (no report code, a wrong one, or no database yet). */
export function messagePage(heading: string, lines: string[]): string {
  return page(heading, `<h1>${escapeHtml(heading)}</h1>${lines.map((l) => `<p>${escapeHtml(l)}</p>`).join('')}`);
}

/** A table from the extra questions (store.ts): whatever came back, with empty cells for missing numbers. */
export interface ExtraTableView {
  title: string;
  note: string;
  head: string[];
  rows: Array<Array<string | number | null>>;
}

export function renderReport(r: Report, now: number, extras: ExtraTableView[] = []): string {
  const e = escapeHtml;
  const share = (n: number) => (r.testerCount ? ` (${Math.round((100 * n) / r.testerCount)}%)` : '');
  const finished = r.runs.won + r.runs.lost + r.runs.rested;
  const body = `
<h1>Dojo Ascent: beta report</h1>
<p class="small">Made ${when(now)}. Testers are shown as random numbers, never names. Reload the page for the newest numbers.</p>
<div class="big">
  <div><b>${r.testerCount}</b>testers</div>
  <div><b>${r.sessionCount}</b>play sessions</div>
  <div><b>${e(duration(r.totalSecs))}</b>played in all</div>
  <div><b>${e(duration(r.avgSecsPerTester))}</b>average per tester</div>
  <div><b>${e(duration(r.avgSecsPerSession))}</b>average per session</div>
</div>

<h2>What testers told us (${r.feedback.length})</h2>
${
  r.feedback.length === 0
    ? '<p class="none">No feedback yet.</p>'
    : r.feedback
        .map(
          (f) =>
            `<div class="note"><p class="small">${when(f.at)} · ${e(f.label)} · ${e(f.device)} · on the "${e(f.scene || '?')}" screen</p>${
              f.tags ? `<p>${f.tags.split(', ').map((t) => `<span class="tag">${e(t)}</span>`).join('')}</p>` : ''
            }${f.text ? `<p class="text">${e(f.text)}</p>` : ''}</div>`,
        )
        .join('')
}

<h2>Each tester</h2>
<p class="small">"Days" is how many different days they opened the game. "Belt" is the belt number they picked (1 = white).</p>
${table(
  ['Tester', 'Device', 'Belt', 'Sessions', 'Days', 'Time played', 'First seen', 'Last seen'],
  r.testers.map((t) => [e(t.label), e(t.device), t.tier === null ? '' : String(t.tier), String(t.sessions), String(t.days), e(duration(t.secs)), when(t.firstAt), when(t.lastAt)]),
  'No testers yet.',
)}

<h2>Tutorial steps</h2>
<p class="small">For each step: how many testers reached it, and the middle tester's time from the tutorial's start to that step.</p>
${table(
  ['Step', 'Testers who reached it', 'Middle time to reach it'],
  r.funnel.map((f) => [e(f.step), `${f.testers}${share(f.testers)}`, e(duration(f.medianSecs))]),
  'No tutorial steps yet.',
)}

<h2>Tower climbs</h2>
<p>${r.runs.started} started (by ${r.runs.startedBy} testers). Of the ${finished} that ended: ${r.runs.won} won, ${r.runs.lost} ended in a knock-out, ${r.runs.rested} ended by resting.</p>
${table(
  ['Room', 'Times cleared', 'Knock-outs here'],
  r.rooms.map((x) => [`Room ${x.room}`, String(x.cleared), String(x.knockOuts)]),
  'No rooms played yet.',
)}
<p class="small">Knock-outs by room name (most first):</p>
${table(
  ['Room name', 'Room', 'Knock-outs', 'Testers'],
  r.knockOutRooms.map((k) => [e(k.name), String(k.room), String(k.n), String(k.testers)]),
  'No knock-outs yet.',
)}

${extras
  .map(
    (x) =>
      `<h2>${e(x.title)}</h2><p class="small">${e(x.note)}</p>${table(
        x.head,
        x.rows.map((row) => row.map((c) => (c === null || c === undefined ? '' : e(String(c))))),
        'Nothing yet.',
      )}`,
  )
  .join('\n')}

<h2>Most visited screens</h2>
${table(['Screen', 'Visits', 'Testers'], r.scenes.map((s) => [e(s.name), String(s.n), String(s.testers)]), 'No screens yet.')}

<h2>Errors</h2>
<p class="small">Something broke inside the game. The same message is counted together. Show these to Claude.</p>
${table(
  ['Message', 'Times', 'Testers', 'Last seen', 'Game version'],
  r.errors.map((x) => [e(x.msg), String(x.n), String(x.testers), when(x.lastAt), e(x.build)]),
  'No errors. Good!',
)}

<h2>Everything counted</h2>
<p class="small">Every kind of play note and how often it came in. The list of what each one means is in docs/beta-tracking.md.</p>
${table(['Note', 'Times', 'Testers'], r.events.map((x) => [e(x.event), String(x.n), String(x.testers)]), 'Nothing yet.')}
`;
  return page('Dojo Ascent: beta report', body);
}
