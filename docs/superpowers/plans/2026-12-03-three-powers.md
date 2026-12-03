# Three Powers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Tool Belt with three pressed power buttons (kick, kata, self-defense), where each self-defense family of five techniques is one power that grows from level 1 to 5.

**Architecture:** Powers are data in `content/abilities/`. The rules package (`packages/sim`) loads them, works out what a student has earned and at what level, and runs them in `world.ts` as a new `'defense'` player action beside the existing `'kata'` and `'strike'` actions. The client only draws: a new button, the power names on all three buttons, code-drawn effects, and one Fighting Style slot in place of the Tool Belt pockets. The Tool Belt code is removed last, once the new powers work.

**Tech Stack:** TypeScript, Phaser 3, Vite, Vitest. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-03-three-powers-design.md` (read it first; it wins over this plan).

## Global Constraints

- Rules live in `packages/sim`: no Phaser, DOM, `Math.random()`, `Date.now()` or real time. 20 ticks per second.
- Names, words and numbers are data in `content/abilities/` or the tuning file `packages/sim/src/config.ts`. No school is hardcoded.
- Every enemy attack stays telegraphed; no power effect may cover an attack warning. One effect lasts about a second or less.
- Practice never changes a power's strength (looks only). Looks are never lost.
- Power Rating is never shown. Real promotions keep the biggest celebration; power cards are smaller than the sign-off card.
- Phone first: five fight buttons fit in landscape inside the safe areas and work by touch alone.
- New player-facing words are drafts until Jay approves them; list them in `docs/decisions.md`.
- Another session (visual polish) is editing drawing code in `apps/client/src/scenes/GameScene.ts`. Keep edits there small and in separate blocks; put new effect code in a new file.
- After every task: `npm test`, `npm run typecheck` and (client tasks) `npm run build` pass, then commit. Text files use Linux line endings.

## Review Focus

1. A power pressed with no enemy close: it plays, its recharge starts, nothing crashes. (Tasks 3, 4)
2. The target is a boss or an elite: it takes the hit but is never held or thrown. (Task 3)
3. Lightning Slip or Kick Rush aimed at a wall: the hero ends inside the room. (Tasks 3, 4)
4. An old save with equipped tools, or with the kata pick `four-corners` or `iron-wall`: it loads, tools are dropped, the kata pick becomes `kick-rush` or `breaker-punch`. (Tasks 4, 5)
5. A student with 0 self-defense sign-offs has no self-defense button; one with 3 of 5 is level 3; five signed off at once gives one card at level 5. (Tasks 2, 5, 6)

---

### Task 0: Branch

- [ ] Run `git fetch` and compare with `origin/main`. Create branch `claude/three-powers` from `claude/motion-test`. `apps/client/src/scenes/GameScene.ts` has an uncommitted change that is not ours: do not commit or discard it; ask Jay what it is before the first client task.

### Task 1: Self-defense power data

**Files:**
- Create: `content/abilities/self-defense-powers.json`
- Modify: `packages/sim/src/abilities.ts`, `packages/sim/src/content.ts`, `apps/client/src/game/content.ts`
- Test: `packages/sim/test/defense-powers-data.test.ts`

**Interfaces (produces):**

```ts
export type DefensePowerKind = 'slip' | 'grip' | 'throw';
export interface DefenseNumbers { hits: number; strength: number; holdTicks: number; radius: number; slipTiles: number; safeTicks: number }
export interface DefensePowerDef {
  id: string; name: string; text: string; kind: DefensePowerKind;
  /** Exactly five technique numbers; each sign-off is one level. */
  techniques: number[];
  cooldownTicks: number; anim: string;
  level1: DefenseNumbers; level5: DefenseNumbers;
}
export function loadDefensePowers(data: unknown): DefensePowerDef[];
// AbilityContent gains: defensePowers: DefensePowerDef[]  (empty when no file is given)
// loadAbilities gains a 7th optional parameter: defensePowerData?: unknown
```

Data (file root `{ "_note": ..., "powers": [...] }`):

| id | name | kind | techniques | cooldownTicks | anim | level1 | level5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `lightning-slip` | Lightning Slip | slip | 1–5 | 240 | jab | hits 2, strength 0.5, slipTiles 1.5, safeTicks 8 | hits 6, rest the same |
| `iron-grip` | Iron Grip | grip | 6–10 | 320 | counter | hits 1, strength 1.5, holdTicks 12 | hits 1, strength 3.5, holdTicks 24 |
| `thunder-throw` | Thunder Throw | throw | 11–15 | 360 | counter | hits 1, strength 2.0, holdTicks 30, radius 1.0 | hits 1, strength 4.0, holdTicks 30, radius 2.0 |

Unused numbers are 0. `text` comes from the spec's "What it always does" column.

- [ ] **Step 1:** Write failing tests: the real file loads three powers; each has exactly 5 techniques and no technique is in two powers; the loader throws on a repeated id, a `techniques` list that is not 5 whole numbers, an unknown `kind`, and `cooldownTicks` under 20; `loadAbilities` without the file gives `defensePowers: []`.
- [ ] **Step 2:** Run `npm test -- defense-powers-data` and see it fail.
- [ ] **Step 3:** Add the types and `loadDefensePowers` to `abilities.ts` in the style of `loadKataSignatures`; thread the file through `content.ts` (`defensePowers?: unknown` on the raw content) and the client's `game/content.ts` import.
- [ ] **Step 4:** Tests and typecheck pass. Commit.

### Task 2: Earned powers and levels

**Files:**
- Create: `packages/sim/src/defensePowers.ts` (export from `packages/sim/src/index.ts`)
- Test: `packages/sim/test/defense-powers-level.test.ts`

**Interfaces (consumes):** `DefensePowerDef`, `signedOffTechniques(training)` from `sealFamilies.ts`.

**Interfaces (produces):**

```ts
/** A power as a fight uses it. */
export interface DefenseSetup extends DefenseNumbers { id: string; kind: DefensePowerKind; level: number; cooldownTicks: number }
/** Signed-off techniques in the power's family: 0 (not earned) to 5. */
export function defenseLevel(training: TrainingState, def: DefensePowerDef): number;
/** Ids of powers at level 1 or more, in file order (oldest belt first). */
export function earnedDefensePowers(training: TrainingState, defs: readonly DefensePowerDef[]): string[];
/** Level 1 and level 5 numbers with even steps between; hits and ticks rounded. Level is clamped to 1..5. */
export function defenseSetup(def: DefensePowerDef, level: number): DefenseSetup;
```

- [ ] **Step 1:** Write failing tests with the fixtures in `fixtures/` (build `TrainingState` the way `packages/sim/test/tool-belt.test.ts` does): no sign-offs gives level 0 and no earned powers; techniques 1, 2 and 4 signed gives level 3 for `lightning-slip`; all of 1–5 gives 5; `defenseSetup(lightningSlip, 3).hits === 4`; `defenseSetup(ironGrip, 3)` has strength 2.5 and holdTicks 18; level 9 is treated as 5.
- [ ] **Step 2:** Run and see them fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task 3: The self-defense power in a fight

**Files:**
- Modify: `packages/sim/src/world.ts`
- Test: `packages/sim/test/defense-powers-fight.test.ts`

**Interfaces (produces):**

```ts
export type PlayerAction = 'strike' | 'counter' | 'dash' | 'stance' | 'virtue' | 'kata' | 'defense';
// PlayerState gains:   defense: DefenseSetup | null;  defenseCooldown: number;  safeTicks: number;
// player options gain: defense?: DefenseSetup | null;
// WorldEvent gains:    { kind: 'defensePower'; playerId: PlayerId; id: string; level: number; enemyId: EnemyId | null }
```

Rules (new function `useDefensePower(world, p, room)`, called when `input.action === 'defense' && p.defense && p.defenseCooldown === 0 && p.dashTicks === 0`):

- Always: start the recharge, clear `guardTicks` and `path`, push the `defensePower` event. The target is `nearestEnemy(world, p, 1.5)`; with none, nothing else happens.
- `safeTicks` counts down each tick. In the enemy swing loop a player with `safeTicks > 0` is skipped (no damage, no Block, no Counter).
- **slip:** move the hero `slipTiles` sideways from the line to the target (left of it; with no target, left of the facing), then `pushOutOfWalls`. Set `safeTicks`. Land `hits` hits of `strength` on the target with `landHit(world, p, e, 'strike', strength, 0)`, stopping if it is defeated.
- **grip:** land one hit. If the target is not a boss, not an elite and not defeated: `mode = 'stagger'`, `held = true`, `modeTicks = Math.min(COMBAT.counter.holdCapTicks, holdTicks)`.
- **throw:** land one hit. If the target is `throwable`, not a boss, not an elite and not defeated: `mode = 'thrown'`, `modeTicks = holdTicks`, tumble `COMBAT.counter.throwTumbleTiles` away, `pushOutOfWalls`, push the existing `thrown` event. Then every other present enemy within `radius` of the target's position takes a hit of `strength / 2`.
- The hit lands on the press; the "catch, then strike" timing is drawn by the client.

- [ ] **Step 1:** Write failing tests (build worlds the way `packages/sim/test/tools-fight.test.ts` does): slip level 1 lands 2 hits and level 5 lands 6; during the 8 safe ticks an enemy swing covering the hero does no damage, and on tick 9 it does; slip next to a wall leaves the hero inside the room; grip holds a normal enemy for 12 ticks at level 1 and 24 at level 5 and it does not attack while held; grip on a boss and on an elite deals damage and leaves `mode` unchanged; throw puts a throwable enemy in `'thrown'` for 30 ticks and damages a second enemy 1.5 tiles from it at level 5 but not at level 1; throw on a boss only damages; pressing with no enemy in 1.5 tiles starts the recharge and pushes the event with `enemyId: null`; pressing again during the recharge does nothing; the same inputs and seed give the same world twice.
- [ ] **Step 2:** Run and see them fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task 4: Kata powers: Kick Rush and Breaker Punch

**Files:**
- Modify: `content/abilities/kata-signatures.json`, `packages/sim/src/abilities.ts` (`KataSignatureDef`, `loadKataSignatures`), `packages/sim/src/kataPowers.ts` (`resolveKataSignatureId`), `packages/sim/src/world.ts` (`KataSignatureSetup`, `useKataMove`), `packages/sim/src/progression.ts` (the `kataMove` setup)
- Test: `packages/sim/test/kata-powers-fight.test.ts`; update `packages/sim/test/kata-moves.test.ts`

**Interfaces (produces):** `KataSignatureDef` and `KataSignatureSetup` gain optional fields, all defaulting to today's behavior:

```ts
shape?: 'burst' | 'rush';   // default 'burst'
rushTiles?: number;         // rush: how far the hero charges
rushWidth?: number;         // rush: width of the path
hits?: number;              // hits per enemy, default 1
safeTicks?: number;         // the hero cannot be hurt for this long, default 0
legacyIds?: string[];       // old ids that now mean this move (def only)
```

Data: `kiai` unchanged. Replace `four-corners` with `{ id: "kick-rush", name: "Kick Rush", shape: "rush", rushTiles: 3, rushWidth: 1, hits: 3, strength: 0.8, knockTiles: 0, staggerTicks: 0, radius: 0, cooldownTicks: 440, anim: "strike", legacyIds: ["four-corners"] }`. Rename `iron-wall` to `{ id: "breaker-punch", name: "Breaker Punch", safeTicks: 10, legacyIds: ["iron-wall"] }` with its other numbers unchanged. Texts from the spec.

Rush rule: the hero moves `rushTiles` along its facing, stopped by walls (`pushOutOfWalls`); every present enemy whose body is within `rushWidth / 2` of the path takes `hits` hits of `strength`. `safeTicks` sets the player's `safeTicks` from Task 3.

- [ ] **Step 1:** Write failing tests: Kick Rush moves the hero 3 tiles in an open room and less against a wall, staying inside; an enemy on the path takes 3 hits and one 2 tiles to the side takes none; Breaker Punch blocks a swing for 10 ticks and hits everyone within 1.6; `resolveKataSignatureId(defs, 'four-corners') === 'kick-rush'` and `'iron-wall'` gives `'breaker-punch'`; Kiai! behaves exactly as before.
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task 5: Equipping: the loadout and Sensei's Pick

**Files:**
- Modify: `packages/sim/src/profile.ts` (`Loadout`, `readLoadout`, empty loadout), `packages/sim/src/loadout.ts` (`LoadoutEarned`, `normalizeSlots`, Sensei's Pick), `packages/sim/src/progression.ts` (fight setup)
- Test: `packages/sim/test/power-loadout.test.ts`

**Interfaces (produces):** `Loadout` gains `defense: string | null`. `LoadoutEarned` gains `defensePowers: string[]`. The fight setup from `progression.ts` passes `defense: DefenseSetup | null`, built with `defenseSetup(def, defenseLevel(training, def))`. `Loadout.tools` stays readable until Task 8 but is no longer used to build a fight (`tools: []`).

- [ ] **Step 1:** Write failing tests: an equipped power that is not earned becomes null; with Sensei's Pick on and `defense: null` a yellow belt with techniques 1–7 gets `iron-grip` at level 2; with Sensei's Pick off it stays null and the fight setup has `defense: null`; a student with no self-defense sign-offs has `defense: null`; an old save with `tools: [1, 3]` and `kata: 'iron-wall'` loads with `kata: 'breaker-punch'` and builds a fight with no tools.
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task 6: Sign-off cards

**Files:**
- Modify: `packages/sim/src/rewards.ts`; the client card drawing in `apps/client/src/ui/Celebrations.ts`
- Test: `packages/sim/test/power-rewards.test.ts`

**Interfaces (produces):** `RewardMoment` loses `newTool` and gains

```ts
| { kind: 'newPower'; slot: 'defense' | 'kata'; id: string; name: string; text: string; level: number }  // level 1 for kata
| { kind: 'powerGrew'; id: string; name: string; level: number }
```

`rewardMoments` takes `defensePowers: readonly DefensePowerDef[]` and `kataSignatures: readonly KataSignatureDef[]` in place of `tools`. `abilityLabel` returns `Kata power: <name>` for a kata and `<power name> (<level> of 5)` for a self-defense technique.

Rules: a family going from level 0 to N in one snapshot change gives one `newPower` at level N. Going from M > 0 to N gives one `powerGrew` at level N. A new kata sign-off gives `newPower` with slot `kata`. These come after the sign-off cards and before `testApproved`.

- [ ] **Step 1:** Write failing tests for each rule above, plus: five techniques signed at once give exactly one `newPower` at level 5 and no `powerGrew`; a first-time player (no snapshot) gets no power cards beyond today's welcome cascade.
- [ ] **Step 2:** Fail. **Step 3:** Implement; draw both cards with the existing New tool card layout (smaller than the sign-off card). **Step 4:** Pass, typecheck, build, commit.

### Task 7: Practice looks (Polished and Mastered)

**Files:**
- Modify: `packages/sim/src/config.ts`, `packages/sim/src/profile.ts`, the place clean kata coins are paid (`packages/sim/src/economy.ts`, near `EARN.kataClean`)
- Create: `packages/sim/src/powerLooks.ts`
- Test: `packages/sim/test/power-looks.test.ts`

**Interfaces (produces):**

```ts
export const POWER_LOOKS = { polished: 5, mastered: 20 } as const;           // config.ts
// Profile gains: practiceClean: Record<string, number>   keys "kata:<kataId>"; later "defense:<powerId>", "kick:<combo>"
export type PowerLook = 'plain' | 'polished' | 'mastered';
export function powerLook(cleanRuns: number): PowerLook;
export function kataPowerLook(profile: Profile, move: KataSignatureDef): PowerLook;   // reads "kata:" + move.kata
```

- [ ] **Step 1:** Write failing tests: 4 runs is plain, 5 polished, 19 polished, 20 mastered; a clean run with no hint adds 1 to `practiceClean['kata:keon']`; a run with mistakes or a hint adds 0; an old save without the field reads as `{}`; the count never goes down.
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task 8: Remove the Tool Belt

**Files:**
- Delete: `packages/sim/src/tools.ts`, `content/abilities/tools.json`, `content/abilities/kata-powers.json`, `apps/client/src/ui/toolRow.ts`, and the tests `tool-belt.test.ts`, `tools-data.test.ts`, `tools-fight.test.ts`
- Modify: every file `grep -ril "tool" packages/sim/src apps/client/src content` lists: remove `ToolDef`, `ToolTrigger`, `loadTools`, `KataPowerDef`, `loadKataPowers`, `earnedKataPowers`, `kataPowerEffects`, `TOOL_BELT`, `toolPockets`, `fireTools`, `withTools`, `crowded`, the `toolFired` event, `Loadout.tools`, `seedToolBelt` and `toolBeltSeeded` (a saved `tools` or `toolBeltSeeded` field is ignored on load)
- Modify: `packages/sim/test/balance/bot.ts`: press `'defense'` when it is ready and an enemy is within 1.5 tiles (kid and masher always; a smart player only when that enemy is winding up)

- [ ] **Step 1:** Remove the code and data. Keep the effect types in `effects.ts` that charms or Insights still use; delete only the ones nothing references.
- [ ] **Step 2:** Fix or delete each remaining test that named tools (`grep -il "tool" packages/sim/test`). A test of a rule that still exists is rewritten, not deleted.
- [ ] **Step 3:** `npm test`, `npm run typecheck` and `npm run build` pass. If a balance test fails, report the numbers to Jay instead of loosening the test. Commit.

### Task 9: The fight buttons

**Files:**
- Modify: `apps/client/src/input/ActionButtons.ts`, `apps/client/src/ui/tokens.ts` (a color for the new button), the `ActionButtons` call in `apps/client/src/scenes/GameScene.ts`

**Interfaces (consumes):** `p.defense`, `p.defenseCooldown`, `p.kataMove`, the equipped `StrikeDef.name`, `PowerLook`.

- [ ] **Step 1:** The constructor's `has` becomes `{ virtue: boolean; kata?: { name: string; look: PowerLook }; defense?: { name: string; level: number; look: PowerLook }; strikeName: string }`. Each power button shows its power's name (two lines, shrunk to fit; never the words Kata or Strike).
- [ ] **Step 2:** Add the self-defense button with a recharge ring like the kata ring, five pips for the level, and a small star when the look is `mastered` (kata button too). Place it in thumb reach inside the safe areas, with at least 8 px between buttons at 667x375. Key `U` on a computer; add it to the key hints.
- [ ] **Step 3:** Check in the preview at 667x375 and 844x390 with a fixture that has all three powers and one that has none: no overlap, nothing under the safe areas, every button answers a tap. Take a screenshot for Jay. Build passes, commit.

### Task 10: Power effects

**Files:**
- Create: `apps/client/src/fx/powerFx.ts`
- Modify: `apps/client/src/scenes/GameScene.ts` (the `kataMove` case, a new `defensePower` case, remove the `toolFired` case and `toolRow`)

**Interfaces (produces):** `export function playPowerFx(scene: Phaser.Scene, id: string, at: { x: number; y: number }, opts: { color: number; level: number; look: PowerLook; target?: { x: number; y: number } }): void`

- [ ] **Step 1:** One code-drawn effect per power id, in the power's belt color (the color comes from the belt data, not a constant): `lightning-slip` a streak from the old spot to the new one, longer with level; `iron-grip` a ring that closes on the target; `thunder-throw` ground cracks and a ring sized to the level's radius, with a short screen shake; `kiai` an expanding ring; `kick-rush` a trail along the charge; `breaker-punch` a brief shield arc, then a blast. Each lasts 1 second or less.
- [ ] **Step 2:** `polished` adds a gold edge to the same shapes; `mastered` also ends with a short sparkle. No extra objects stay on screen.
- [ ] **Step 3:** In the preview, fire each power beside an enemy that is winding up and confirm the attack warning stays fully visible. Record a short clip or screenshots of all six for Jay's approval. Build passes, commit.

### Task 11: Fighting Style screen, lessons and words

**Files:**
- Modify: `apps/client/src/ui/fightingStyle.ts`, `apps/client/src/scenes/HomeScene.ts` (the slot lists), `content/abilities/fighting-style.json`, `content/abilities/fighting-style-help.json`, `content/tutorial/first-session-lessons.json`, `apps/client/src/scenes/GameScene.ts` (the lesson triggers)
- Test: update `packages/sim/test/p-prog-g-style-screen.test.ts`, `packages/sim/test/lessons.test.ts`

- [ ] **Step 1:** `StyleSlot` becomes `'stance' | 'virtue' | 'strike' | 'kata' | 'defense'`. The Tool Belt pocket cards and the "Learn a kata!" pocket are replaced by one self-defense card showing the power's name, text and level pips; its tray lists the earned powers. A student with none sees it locked with the line "Learn a self-defense move in class!" (draft).
- [ ] **Step 2:** Lessons: replace `lesson-tool-belt` (trigger `firstToolFired`) with `lesson-defense-power` (trigger `firstDefenseButton`, fired like `firstKataButton` in the first fight that has the button): "You learned self-defense. It gave you a power!" / "In trouble? Tap it to get out." (drafts). Change the kata lesson's second line to "Tap it when enemies are close." Still one new lesson per session.
- [ ] **Step 3:** Tests, typecheck and build pass. Walk the screen in the preview with a white, a yellow and an orange fixture. Commit.

### Task 12: Logs and preview

- [ ] **Step 1:** Add to `docs/decisions.md`: the Three Powers decision (Jay, Dec 3), the calls from the spec's "Calls Claude made", and the list of draft words and looks waiting for Jay. Mark `docs/superpowers/specs/2026-11-24-tool-belt-design.md` as replaced. Update `docs/progress.md` and `docs/work-board.md` (new items: Action Zone practice for self-defense and kick combos; powers for green belt and up).
- [ ] **Step 2:** Push the branch for a preview link and give Jay exact things to try on his phone: each power at white, yellow and orange; the three cards; the Fighting Style screen. `main` is untouched until Jay says so and the GitHub checks are green.
