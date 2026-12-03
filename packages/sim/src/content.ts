// Loads and cross-checks all the game's content (rooms, enemies, Insights, loot, abilities, the Home Dojo),
// so a mistake in a data file shows a clear message right away.

import { loadAbilities, type AbilityContent } from './abilities';
import { loadDojoContent, type DojoContent } from './dojo';
import { loadElites, type EliteRules } from './elite';
import { loadEnemy, type EnemyDef } from './enemy';
import { guardianScaleFor, loadGuardianScale, NO_GUARDIAN_SCALE, scaleEnemyDef, type GuardianScaleContent } from './guardScale';
import { loadNamed, type NamedContent } from './named';
import { loadInsights, type InsightDef } from './insight';
import { loadLootTables, type LootTables } from './loot';
import { loadRoom, type Room, type RoomKind } from './room';
import { TUTORIAL_FLOOR } from './run';
import { loadTwists, type TwistContent } from './twist';

export interface Content {
  rooms: Room[];
  enemies: Record<string, EnemyDef>;
  insights: InsightDef[];
  loot: LootTables;
  abilities: AbilityContent;
  dojo: DojoContent;
  twists: TwistContent;
  elites: EliteRules;
  named: NamedContent;
  /** GUARD-SCALE-01: Guardian size and the boss zoom-out. */
  guardianScale: GuardianScaleContent;
  /** L11-B2a: floorSet name -> live (content/settings/floor-sets.json). */
  floorSets: Record<string, boolean>;
}

export interface RawContent {
  rooms: unknown[];
  enemies: unknown[];
  insights: unknown;
  gear: unknown;
  drops: unknown;
  abilities: unknown;
  /** PB-02: content/abilities/seal-families.json. */
  sealFamilies: unknown;
  /** PB-03: content/abilities/strikes.json. */
  strikes: unknown;
  /** PB-04: content/abilities/kata-powers.json. */
  kataPowers: unknown;
  /** Tool Belt: content/abilities/tools.json (missing = no tools). */
  tools?: unknown;
  /** Tool Belt: content/abilities/kata-signatures.json (missing = no kata moves). */
  kataSignatures?: unknown;
  /** Three Powers: content/abilities/self-defense-powers.json (missing = no self-defense powers). */
  defensePowers?: unknown;
  dojoRoom: unknown;
  decorations: unknown;
  twists: unknown;
  elites: unknown;
  named: unknown;
  /** GUARD-SCALE-01: content/settings/guardian-scale.json (missing = no scaling). */
  guardianScale?: unknown;
  /** L11-B2a: content/settings/floor-sets.json (missing = every set off). */
  floorSets?: unknown;
}

export function loadContent(raw: RawContent): Content {
  const enemies: Record<string, EnemyDef> = {};
  const guardianScale = raw.guardianScale === undefined ? NO_GUARDIAN_SCALE : loadGuardianScale(raw.guardianScale);
  for (const data of raw.enemies) {
    const e0 = loadEnemy(data);
    const e = scaleEnemyDef(e0, guardianScaleFor(guardianScale, e0.id, e0.boss), guardianScale.attackGrowth, guardianScale.reachGrowth);
    if (enemies[e.id]) throw new Error(`Two enemy files use the id "${e.id}"`);
    enemies[e.id] = e;
  }
  for (const e of Object.values(enemies)) {
    if (e.summon && !enemies[e.summon.enemy]) throw new Error(`Enemy "${e.id}" calls in "${e.summon.enemy}", which doesn't exist`);
    if (e.split && !enemies[e.split.into]) throw new Error(`Enemy "${e.id}" splits into "${e.split.into}", which doesn't exist`);
  }
  const rooms = raw.rooms.map(loadRoom);
  const ids = new Set<string>();
  for (const r of rooms) {
    if (ids.has(r.id)) throw new Error(`Two room files use the id "${r.id}"`);
    ids.add(r.id);
    for (const s of r.enemySpawns) {
      if (!enemies[s.enemy]) throw new Error(`Room "${r.id}" uses enemy "${s.enemy}", which doesn't exist`);
      if (enemies[s.enemy].passive && !r.tutorial) throw new Error(`Room "${r.id}" uses practice dummy "${s.enemy}", but only tutorial rooms can`);
    }
  }
  const floorSets = loadFloorSets(raw.floorSets);
  for (const kind of ['battle', 'challenge', 'treasure', 'rest', 'boss'] as RoomKind[]) {
    if (!rooms.some((r) => r.kind === kind && !r.tutorial)) throw new Error(`There is no ${kind} room`);
  }
  // The tutorial floor (M7-P2, TUT-P1) needs each of its rooms, marked tutorial and of the right kind.
  for (const t of TUTORIAL_FLOOR.rooms) {
    const r = rooms.find((x) => x.id === t.id);
    if (!r?.tutorial || r.kind !== t.kind) throw new Error(`The tutorial floor needs a tutorial ${t.kind} room "${t.id}"`);
  }
  const elites = loadElites(raw.elites);
  for (const k of Object.values(elites.kinds)) {
    for (const id of k.enemies) {
      if (!enemies[id]) throw new Error(`Elites list enemy "${id}", which doesn't exist`);
      if (enemies[id].boss) throw new Error(`Elites list "${id}", but bosses are never elites`);
    }
  }
  const loot = loadLootTables(raw.gear, raw.drops);
  for (const id of Object.keys(loot.enemyDropChance)) {
    if (!enemies[id]) throw new Error(`Loot drops list enemy "${id}", which doesn't exist`);
  }
  const dojo = loadDojoContent(raw.dojoRoom, raw.decorations);
  for (const d of dojo.decorations) {
    if (d.monster && !enemies[d.monster]) throw new Error(`Trophy "${d.id}" is for monster "${d.monster}", which isn't an enemy`);
  }
  const named = loadNamed(raw.named, enemies);
  for (const m of named.monsters) {
    if (!dojo.decorations.some((d) => d.id === m.sticker && d.source === 'named')) throw new Error(`Named monster "${m.id}" gives sticker "${m.sticker}", which isn't a "named" decoration`);
  }
  return {
    rooms,
    enemies,
    insights: loadInsights(raw.insights),
    loot,
    abilities: loadAbilities(raw.abilities, raw.sealFamilies, raw.strikes, raw.kataPowers, raw.tools, raw.kataSignatures, raw.defensePowers),
    dojo,
    twists: loadTwists(raw.twists),
    elites,
    named,
    guardianScale,
    floorSets,
  };
}

/** L11-B2a: only a set the file marks true is live; a missing file, a missing set or any other value is off (shared rooms). */
function loadFloorSets(raw: unknown): Record<string, boolean> {
  const sets = (raw as { sets?: unknown } | null | undefined)?.sets;
  if (typeof sets !== 'object' || sets === null) return {};
  return Object.fromEntries(Object.entries(sets).map(([k, v]) => [k, v === true]));
}
