/// <reference types="vite/client" />
// Probe (not a normal test): how crowded fights are and how attacks bunch. Run: CROWD=1 npx vitest run test/balance/crowd-probe --silent=false
import { describe, it } from 'vitest';
declare const console: { log(...args: unknown[]): void };
import { testContent } from '../load-content';
import { createRunWorld, currentRoom, startRun, createRng, type WorldState } from '../../src';
import { SKILLS, playRoom } from './bot';

const enabled = !!(import.meta.env as Record<string, string | undefined>).CROWD;

describe.skipIf(!enabled)('crowd probe', () => {
  it('measures', () => {
    const content = testContent();
    const per: Record<string, { ticks: number; fight: number; w0: number; w1: number; w2: number; w3: number; stackPairs: number; pairs: number; nearP: number; alive: number; gaps: number[]; same: number; starts: number; overlapCircles: number; dmg: number; n: number; died: number }> = {};
    for (let seed = 1000; seed < 1000 + Number((import.meta.env as Record<string, string | undefined>).SEEDS ?? 40); seed++) {
      const run = startRun(content, { seed, dryRuns: 0, difficulty: 'standard' });
      const rng = createRng(seed * 7919 + 13);
      let guard = 0;
      while (run.status === 'playing' && guard++ < 20) {
        const room = currentRoom(content, run);
        const world = createRunWorld(content, run, { maxHealth: 100, power: 10, guard: 0 }, [], 'standard');
        const key = `${run.depth === 0 ? 'FIRST ' : ''}${room.id}`;
        const s = (per[key] ??= { ticks: 0, fight: 0, w0: 0, w1: 0, w2: 0, w3: 0, stackPairs: 0, pairs: 0, nearP: 0, alive: 0, gaps: [], same: 0, starts: 0, overlapCircles: 0, dmg: 0, n: 0, died: 0 });
        const prev = new Map<string, string>();
        let lastStart = -999;
        const onTick = (w: WorldState) => {
          const live = w.enemies.filter((e) => e.mode !== 'defeated' && e.mode !== 'waiting');
          if (live.length === 0) return;
          s.fight++;
          const wind = live.filter((e) => e.mode === 'windup');
          if (wind.length === 0) s.w0++; else if (wind.length === 1) s.w1++; else if (wind.length === 2) s.w2++; else s.w3++;
          if (wind.length >= 2) {
            const [a, b] = wind;
            // "same side": the two attackers stand less than 70 degrees apart around the player
            const pl = Object.values(w.players)[0]!;
            const ax = a.pos.x - pl.pos.x, ay = a.pos.y - pl.pos.y, bx = b.pos.x - pl.pos.x, by = b.pos.y - pl.pos.y;
            if ((ax * bx + ay * by) / ((Math.hypot(ax, ay) || 1) * (Math.hypot(bx, by) || 1)) > Math.cos((70 * Math.PI) / 180)) s.overlapCircles++;
          }
          const p = Object.values(w.players)[0]!;
          for (let i = 0; i < live.length; i++) {
            if (Math.hypot(live[i].pos.x - p.pos.x, live[i].pos.y - p.pos.y) < 1.3) s.nearP++;
            s.alive++;
            for (let j = i + 1; j < live.length; j++) {
              s.pairs++;
              // "looks stacked": centres closer than 0.8 tile (a sprite is about a tile wide)
              if (Math.hypot(live[i].pos.x - live[j].pos.x, live[i].pos.y - live[j].pos.y) < 0.8) s.stackPairs++;
            }
          }
          for (const e of w.enemies) {
            if (e.mode === 'windup' && prev.get(e.id) !== 'windup') {
              s.starts++;
              const gap = w.tick - lastStart;
              if (gap === 0) s.same++;
              s.gaps.push(gap);
              lastStart = w.tick;
            }
            prev.set(e.id, e.mode);
          }
        };
        const r = playRoom(content, run, world, room, 'smart', SKILLS.novice, rng, onTick);
        s.dmg += r.damage; s.n++; s.died += r.died ? 1 : 0; s.ticks += r.ticks;
      }
    }
    const pct = (a: number, b: number) => `${Math.round((100 * a) / Math.max(1, b))}%`.padStart(4);
    console.log('room'.padEnd(34), 'n  KO  dmg  secs | red circles: 0    1    2   3+ | same-side | starts <=3 ticks apart | same tick | enemies looking stacked | avg enemies within 1.3 of player');
    for (const [k, s] of Object.entries(per).sort((a, b) => b[1].dmg / b[1].n - a[1].dmg / a[1].n)) {
      if (s.fight === 0) continue;
      const close = s.gaps.filter((g) => g <= 3).length;
      console.log(k.padEnd(34), String(s.n).padStart(2), String(s.died).padStart(3), String(Math.round(s.dmg / s.n)).padStart(4), String(Math.round(s.ticks / s.n / 20)).padStart(5), '|', pct(s.w0, s.fight), pct(s.w1, s.fight), pct(s.w2, s.fight), pct(s.w3, s.fight), '|', pct(s.overlapCircles, s.w2), '|', pct(close, s.starts), '|', pct(s.same, s.starts), '|', pct(s.stackPairs, s.pairs), '|', (s.nearP / s.fight).toFixed(1));
    }
  });
});
