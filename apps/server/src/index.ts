// Beta tracking (Dec 14): the game's own small server. It runs beside the game's files on Cloudflare:
//   POST /api/t         the game's anonymous play notes (batches)
//   POST /api/feedback  what a tester wrote in "Send feedback"
//   GET  /api/report    Jay's report page (needs the secret REPORT_CODE)
// Everything else is the game itself and is passed straight to the game's files, as before.
// Nothing here stores names, internet addresses or browser details. See docs/beta-tracking.md.

import { messagePage, buildReport, renderReport } from './report';
import { insertEvents, insertFeedback, loadExtraTables, loadReportRows, type D1Database } from './store';
import { LIMITS, codeMatches, parseBatch, parseFeedback, readJson, sameOrigin } from './validate';

export interface Env {
  /** The game's files. */
  ASSETS: { fetch(request: Request): Promise<Response> };
  /** The beta database (missing on links that have none; then notes are turned away quietly). */
  DB?: D1Database;
  /** The secret word for the report page. Jay sets it in the Cloudflare dashboard. */
  REPORT_CODE?: string;
}

const PRIVATE = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex', 'Referrer-Policy': 'no-referrer' };

function json(status: number, ok: boolean): Response {
  return new Response(JSON.stringify({ ok }), { status, headers: { 'Content-Type': 'application/json', ...PRIVATE } });
}

function html(status: number, body: string): Response {
  return new Response(body, { status, headers: { 'Content-Type': 'text/html; charset=utf-8', ...PRIVATE } });
}

/** Reads a POST's JSON, or says why not: 403 (another site), 413 (too big), 400 (not JSON). */
async function readPost(request: Request): Promise<{ status: number; value: unknown }> {
  if (!sameOrigin(request.url, request.headers.get('Origin'))) return { status: 403, value: null };
  if (Number(request.headers.get('Content-Length') ?? 0) > LIMITS.bodyBytes) return { status: 413, value: null };
  const text = await request.text();
  if (text.length > LIMITS.bodyBytes) return { status: 413, value: null };
  const value = readJson(text);
  return value === null ? { status: 400, value: null } : { status: 200, value };
}

export async function handleApi(request: Request, env: Env, now: number): Promise<Response> {
  const url = new URL(request.url);
  const route = `${request.method} ${url.pathname}`;

  if (route === 'POST /api/t' || route === 'POST /api/feedback') {
    const body = await readPost(request);
    if (body.status !== 200) return json(body.status, false);
    if (!env.DB) return json(503, false);
    if (route === 'POST /api/t') {
      const batch = parseBatch(body.value);
      if (!batch) return json(400, false);
      await insertEvents(env.DB, batch, now);
    } else {
      const note = parseFeedback(body.value);
      if (!note) return json(400, false);
      await insertFeedback(env.DB, note, now);
    }
    return json(200, true);
  }

  if (route === 'GET /api/report') {
    if (!env.REPORT_CODE) {
      return html(503, messagePage('The report is not set up yet', ['The secret report code (REPORT_CODE) has not been set in Cloudflare.', 'The steps are in docs/beta-tracking.md.']));
    }
    if (!codeMatches(url.searchParams.get('code'), env.REPORT_CODE)) {
      return html(403, messagePage('Report code needed', ['Open this page with your report code at the end of the address: /api/report?code=YOUR-CODE']));
    }
    if (!env.DB) return html(503, messagePage('No database on this link', ['This copy of the game has no beta database, so there is nothing to show. Use the live link.']));
    return html(200, renderReport(buildReport(await loadReportRows(env.DB)), now, await loadExtraTables(env.DB)));
  }

  return json(404, false);
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const { pathname } = new URL(request.url);
    // The game itself: exactly what Cloudflare served before this server existed.
    if (!pathname.startsWith('/api/')) return env.ASSETS.fetch(request);
    try {
      return await handleApi(request, env, Date.now());
    } catch {
      // Never show the inside of a failure; the game just tries again later.
      return json(500, false);
    }
  },
};
