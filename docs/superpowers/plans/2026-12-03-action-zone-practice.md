# Action Zone Practice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let students practice self-defense #1–15 and kick combos 1–3 as tap-the-steps memory drills in Action Zone, with a Sensei Calls mode and a Make it real partner view for kata and self-defense.

**Architecture:** Two sessions work in parallel on separate files. The **game session** (Part G) adds drill rules to `packages/sim`, drill data to `content/`, and extends the kata practice pad and menu in the client. The **art session** (Part A) makes the hero and partner animations in Blender and stages them for Jay's approval. The contract between them is the move list below: move ids and animation keys. Drills run on stand-in motions until the real animation exists, and are hidden from players until then.

**Tech Stack:** TypeScript, Phaser 3, Vite, Vitest; Blender 5.3 with the scripts in `incoming-art/tools/` and `incoming-art/claude-kata-moves/`. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-03-action-zone-practice-design.md` (read it first; it wins over this plan).

## Global Constraints

- Rules live in `packages/sim`: no Phaser, DOM, `Math.random()`, `Date.now()` or real time. Sensei's calls use the seeded random number generator.
- Drills, moves, decoys, words and coin amounts are data in `content/` or `packages/sim/src/config.ts`. No school is hardcoded.
- Kata practice keeps working exactly as today (tap direction, then move; Watch; Hint; time trial; 250 / 30 / 3 coins).
- A drill with any stand-in move is hidden from players (visible only with the testing flag).
- Partners are friendly students in plain gis. Nothing graphic or frightening. Nobody is hurt.
- Nothing here changes Tower rules, power strength, real rank or Power Rating.
- New words, step lists and every animation are drafts until Jay approves them.
- Do not edit: `packages/sim/src/world.ts`, `apps/client/src/scenes/GameScene.ts`, `apps/client/src/input/ActionButtons.ts`, `content/abilities/` (the Three Powers session owns them). Do not edit `docs/decisions.md`, `docs/progress.md`, `docs/work-board.md`; write notes to `docs/action-zone-practice-notes.md` (game) and `incoming-art/claude-drill-moves/README.md` (art).
- After every game task: `npm test`, `npm run typecheck`, `npm run build` pass, then commit. Linux line endings.

## The contract: moves and steps

Move ids, names and animation keys. "Exists" means the kata art already has it; reuse it.

| Move id | Button name | Animation key | Used by |
| --- | --- | --- | --- |
| `front-kick` | Front Kick | exists (the kata front kick) | kicks |
| `inside-kick` | Inside Kick | `drill_inside_kick` | kicks, #13, #14 |
| `outside-kick` | Outside Kick | `drill_outside_kick` | kicks |
| `spin-kick` | Spin Kick | `drill_spin_kick` | kicks, #14 |
| `jump-spin-kick` | Jumping Spin Kick | `drill_jump_spin_kick` | kicks |
| `round-kick` | Round Kick | `drill_round_kick` | kicks |
| `butterfly-kick` | Butterfly Kick | `drill_butterfly_kick` | kicks |
| `side-kick` | Side Kick | `drill_side_kick` | #13 |
| `parry` | Parry | `drill_parry` | #1, #2, #15 |
| `side-step` | Step to the Side | `drill_side_step` | #1, #2, #10, #15 |
| `double-punch` | Double Punch | `drill_double_punch` | #1, #2, #15 |
| `double-punch-low` | Double Punch Low | `drill_double_punch_low` | #4 |
| `punch-high` | Punch High | `drill_punch_high` | #4 |
| `inside-block` | Inside Block | exists | #3, #5 |
| `outside-block` | Outside Block | `drill_outside_block` | #1, #2, #4, #6, #7, #11, #12, #15 |
| `spin` | Spin | `drill_spin` | #3, #13, #14 |
| `back-fist` | Back Fist | `drill_back_fist` | #3, #5, #10 |
| `spin-elbow` | Spin Elbow | `drill_spin_elbow` | #5 |
| `arm-wrap` | Arm Wrap | `drill_arm_wrap` | #6, #7 |
| `chin-strike` | Chin Strike | `drill_chin_strike` | #6 |
| `hook-punch` | Hook Punch | `drill_hook_punch` | #6 |
| `elbow` | Elbow | `drill_elbow` | #6 |
| `palm-heel` | Palm Heel | `drill_palm_heel` | #7 |
| `block-strike-low` | Block and Strike Low | `drill_block_strike_low` | #8 |
| `block-strike-high` | Block and Strike High | `drill_block_strike_high` | #9 |
| `knifehand-block` | Double Knifehand Block | `drill_knifehand_block` | #10 |
| `grab` | Grab the Arm | `drill_grab` | #10 |
| `osotogari` | Osotogari | `drill_osotogari` | #11, #12 |
| `rib-punch` | Punch to the Ribs | `drill_rib_punch` | #11, #12 |
| `stomp` | Stomp | `drill_stomp` | #12 |
| `fighting-stance` | Jump to Fighting Stance | `drill_fighting_stance` | #13, #14 |

Partner animations (same model, played by a partner look): `partner_hook_punch`, `partner_jab`, `partner_reach`, `partner_stick_swing` (padded training stick prop), `partner_low_kick`, `partner_overhead`, `partner_flinch`, `partner_stagger`, `partner_fall`, `partner_get_up`; the bow already exists.

Steps (drafts from `docs/curriculum.md` and `docs/self-defense.md`; steps that "happen by themselves", like stepping across the center line, are not tapped):

| Drill | Attack fed | Steps | Decoys |
| --- | --- | --- | --- |
| Kick combo 1 | none | front-kick, front-kick, inside-kick, outside-kick, spin-kick | round-kick, side-kick |
| Kick combo 2 | none | combo 1, then jump-spin-kick x3 | round-kick, side-kick |
| Kick combo 3 | none | combo 2, then round-kick, butterfly-kick | side-kick |
| #1 | `partner_jab` | parry, outside-block (not named in Jay's notes: flag), side-step, double-punch | back-fist, inside-block |
| #2 | `partner_jab` | as #1, mirrored | back-fist, inside-block |
| #3 | `partner_hook_punch` | inside-block, spin, back-fist | spin-elbow, outside-block |
| #4 | `partner_reach` | outside-block, double-punch-low, punch-high | double-punch, inside-block |
| #5 | `partner_hook_punch` | inside-block, spin-elbow, back-fist | spin, outside-block |
| #6 | `partner_hook_punch` | outside-block, arm-wrap, chin-strike, hook-punch, elbow | palm-heel, back-fist |
| #7 | `partner_hook_punch` | outside-block, arm-wrap, palm-heel | chin-strike, elbow |
| #8 | `partner_hook_punch` | block-strike-low | block-strike-high, outside-block |
| #9 | `partner_hook_punch` | block-strike-high | block-strike-low, outside-block |
| #10 | `partner_hook_punch` | side-step, knifehand-block, grab, back-fist | arm-wrap, palm-heel |
| #11 | `partner_hook_punch` | outside-block, osotogari, rib-punch | stomp, arm-wrap |
| #12 | `partner_hook_punch` | outside-block, osotogari, rib-punch, stomp | arm-wrap, palm-heel |
| #13 | `partner_stick_swing` | fighting-stance, inside-kick, spin, side-kick | spin-kick, outside-kick |
| #14 | `partner_stick_swing` | fighting-stance, inside-kick, spin, spin-kick | side-kick, outside-kick |
| #15 | `partner_jab` | side-step, parry, outside-block, double-punch | inside-block, back-fist |

## Review Focus

1. A white belt sees only kick combo 1 and self-defense #1–5; an orange belt sees all three combos and #1–15. (G3)
2. A drill whose moves include a stand-in is not offered to players, and Sensei never calls it. (G1, G5)
3. A one-step technique (#8, #9): a wrong first tap counts, the glow comes after two misses, and the run still finishes. (G2)
4. Repeating a short drill many times in a day does not out-earn a Tower run. (G3)
5. An old save with no practice fields loads; Make it real is locked until a clean air run exists, and stays unlocked forever after. (G3, G6)

---

# Part G: the game session

### Task G1: Drill data

**Files:**
- Create: `content/dojo/drill-moves.json`, `content/drills/kick-combos.json`, `content/drills/self-defense.json`, `packages/sim/src/drills.ts` (export from `index.ts`)
- Modify: `apps/client/src/game/content.ts`
- Test: `packages/sim/test/drills-data.test.ts`

**Interfaces (produces):**

```ts
export type DrillKind = 'kick' | 'defense';
/** Same shape as KataMoveDef, so one button drawer serves both. */
export type DrillMoveDef = KataMoveDef;
export interface DrillBeat { move: string; mirror?: boolean; /** partner reaction in Make it real */ react?: 'flinch' | 'stagger' | 'fall' }
export interface DrillDef {
  id: string;            // "kick-1", "defense-3"
  kind: DrillKind;
  number: number;
  name: string;          // "Kick Combo 1", "Self-Defense #3"
  belt: string;          // belt id it is learned at
  attack: string | null; // partner animation that feeds it; null for kicks
  beats: DrillBeat[];
  decoys: string[];
}
export function parseDrillMoves(raw: unknown): DrillMoveDef[];
export function parseDrills(raw: unknown, moves: readonly DrillMoveDef[]): DrillDef[];
/** True when every beat's move is a real animation (no stand-in). */
export function drillReady(d: DrillDef, moves: readonly DrillMoveDef[]): boolean;
/** The drill's buttons: its own moves plus decoys, in drill-moves.json order, no repeats. */
export function drillButtons(d: DrillDef, moves: readonly DrillMoveDef[]): DrillMoveDef[];
```

Data comes from the contract tables. Every new move starts `standIn: true` with `anim` set to the closest existing hero motion; moves marked "exists" are `standIn: false`.

- [ ] **Step 1:** Failing tests: both files load; 3 kick drills and 15 defense drills; every beat and decoy names a known move; no decoy is also a step of its drill; `parseDrills` throws on an unknown move, a repeated id and an empty beat list; `drillButtons(defense3)` has 5 buttons in file order; kick combo 3's beats start with combo 2's; `drillReady` is false for any drill with a stand-in move; the belt of each drill matches `docs/curriculum.md` (white #1–5 and combo 1, yellow #6–10 and combo 2, orange #11–15 and combo 3).
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task G2: Drill run rules

**Files:** Modify `packages/sim/src/drills.ts`. Test: `packages/sim/test/drills-run.test.ts`.

**Interfaces (produces):**

```ts
export interface DrillRun { beats: DrillBeat[]; index: number; wrong: number; missesHere: number; hintHere: boolean; hinted: boolean }
export function newDrillRun(d: DrillDef): DrillRun;
export const drillDone: (r: DrillRun) => boolean;
export function tapDrillMove(r: DrillRun, move: string): 'ok' | 'wrong' | 'done';
/** The glow after KATA_HINT_AFTER misses on a step, or after the Hint button. */
export function drillHint(r: DrillRun): { move: string } | null;
export function askDrillHint(r: DrillRun): { move: string } | null;   // sets hinted
```

Same behavior as the kata run functions in `kataPractice.ts`, without directions. Do not change the kata functions.

- [ ] **Step 1:** Failing tests: right taps in order finish with `wrong === 0`; a wrong tap adds 1 to `wrong` and does not advance; `drillHint` is null after one miss and names the move after two; the miss count resets on the next step; `askDrillHint` sets `hinted`; a tap after the end returns `'done'`; the one-step drill #8 finishes on its single right tap.
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task G3: What a student may practice, coins and clean counts

**Files:** Modify `packages/sim/src/drills.ts`, `packages/sim/src/economy.ts`, `packages/sim/src/config.ts`, `packages/sim/src/profile.ts`. Test: `packages/sim/test/drills-earning.test.ts`.

**Interfaces (produces):**

```ts
/** Drills of every belt up to and including the current one, in number order; unready drills only when includeUnready. */
export function practiceDrills(drills: readonly DrillDef[], kind: DrillKind, beltIds: readonly string[], currentBelt: string, moves: readonly DrillMoveDef[], includeUnready?: boolean): DrillDef[];
// config.ts, in the coin earning block:
//   drillFirstClean: 60, drillClean: 8, drillWithMistakes: 1,
//   kickFirstClean: 120, kickClean: 15, kickWithMistakes: 2
export function drillCoins(profile: Profile, drill: DrillDef, wrong: number, hinted?: boolean): KataPay;   // one-time key: drill.id
// Profile gains: practiceClean: Record<string, number>   keys "kata:<kataId>", "defense:<number>", "kick:<number>"
export function recordPracticeClean(profile: Profile, key: string): void;   // +1
```

`practiceClean` is also added by the Three Powers plan (its Task 7) with the same name and type, so the two branches merge cleanly: if it already exists when you start, use it. A clean run is `wrong === 0 && !hinted`. Call `recordPracticeClean` for clean kata runs too (key `kata:<id>`) if the Three Powers branch has not already done so. Follow the existing rule in `economy.ts` that repeats of the same thing in one day pay less.

- [ ] **Step 1:** Failing tests: Review Focus 1 with the fixtures; first clean run of `defense-3` pays 60 and the second 8; mistakes pay 1; a hint pays 1; kick amounts likewise; a clean run adds 1 to `practiceClean['defense:3']` and a run with mistakes adds 0; an old save without the field reads `{}`; 50 clean runs of `defense-8` in one day pay less in total than the coin test's figure for one Tower run that day (read it from `packages/sim/test/balance/coin-rates.test.ts`).
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task G4: The pad and the menu

**Files:** Modify `apps/client/src/ui/kataPractice.ts`, `apps/client/src/scenes/InsideScene.ts`, `apps/client/src/art/player.ts`; create `content/dojo/practice-words.json`.

- [ ] **Step 1:** The practice menu gets four entries: Kata, Self-Defense, Kick Combos, Sensei Calls. Self-Defense and Kick Combos list `practiceDrills(...)`; each row shows its name, a tick once it has a clean run, and Watch.
- [ ] **Step 2:** The pad runs a drill: the same pad as kata with the arrows hidden, buttons from `drillButtons`, the hero playing each move's animation (mirrored when the beat says so), buzz and glow as kata, Watch speaking each move's name with `apps/client/src/audio/voice.ts`, Hint, and the result card with coins. Share the code with the kata pad; do not copy it. The kata pad's behavior must not change.
- [ ] **Step 3:** `addDrillMoves(scene, sprite, look): boolean` in `art/player.ts`, like `addKataMoves`, loading the drill animation pack when it exists and falling back to stand-ins when it does not.
- [ ] **Step 4:** A testing flag (URL `?drills=all`) shows unready drills. In the preview at 667x375, play kick combo 1 and #3 start to finish, a run with mistakes, Watch and Hint; play a kata to confirm nothing changed. Screenshots for Jay. Checks pass, commit.

### Task G5: Sensei Calls

**Files:** Create `packages/sim/src/senseiCalls.ts`; modify `config.ts`, `economy.ts`, `profile.ts`, the pad and menu. Test: `packages/sim/test/sensei-calls.test.ts`.

**Interfaces (produces):**

```ts
export const SENSEI_CALLS = { perRound: 5, coinsPerClean: 8, perfectBonus: 40, extraDecoys: 3 } as const;   // config.ts
export interface CallRound { calls: DrillDef[]; index: number; run: DrillRun; cleanCount: number }
/** perRound random ready defense drills the student has reached; no drill twice in a row; fewer than 2 available drills gives null. */
export function newCallRound(drills: readonly DrillDef[], seed: number): CallRound | null;
/** The called drill's buttons plus extraDecoys more moves from other reached drills, in file order. */
export function callButtons(round: CallRound, drills: readonly DrillDef[], moves: readonly DrillMoveDef[]): DrillMoveDef[];
export function tapCall(round: CallRound, move: string): 'ok' | 'wrong' | 'next' | 'done';   // 'next' when a technique finishes
// Profile gains: senseiCallsBest: number   (most clean in one round)
```

- [ ] **Step 1:** Failing tests: the same seed gives the same calls and a different seed can differ; no call repeats back to back; only ready, reached drills are called; a technique finished with no wrong taps adds 1 to `cleanCount`; a perfect round pays `5 * 8 + 40`; three clean pays 24; the best is kept when a later round is worse.
- [ ] **Step 2:** Fail. **Step 3:** Implement the rules, then the screen: Sensei's face, the number spoken and shown ("Number seven!"), no name or steps, the pad, then the round result. **Step 4:** Preview check, screenshots, checks pass, commit.

### Task G6: Make it real: rules

**Files:** Create `packages/sim/src/makeItReal.ts`; modify `content/dojo/kata-moves.json` (add `role` and `answers`), `packages/sim/src/kataPractice.ts` (parse them), `packages/sim/src/katas.ts` (optional per-beat override). Test: `packages/sim/test/make-it-real.test.ts`.

**Interfaces (produces):**

```ts
// KataMoveDef gains: role: 'block' | 'strike' | 'other';  answers?: 'partner_low_kick' | 'partner_reach' | 'partner_hook_punch' | 'partner_overhead'
// KataBeat gains (optional): real?: { attack?: string; keep?: boolean }
/** Unlocked once the item has a clean air run: practiceClean[key] >= 1, or the old first-clean coin record for katas. */
export function realUnlocked(profile: Profile, key: string): boolean;
export type PartnerCue =
  | { at: number; kind: 'appear'; dir: Facing; attack: string }
  | { at: number; kind: 'hit' }
  | { at: number; kind: 'leave' };       // flies off or vanishes after this beat
/** The attackers for a kata, worked out from its beats (index = beat). */
export function kataPartnerCues(k: KataDef, moves: readonly KataMoveDef[]): PartnerCue[];
/** A drill's partner: appear with drill.attack before beat 0, a hit on every beat with its react, leave (bow) after the last. */
export function drillPartnerCues(d: DrillDef): PartnerCue[];
```

Kata rule: a `block` beat with no attacker in that direction gives `appear` (attack from the move's `answers`, or the beat's `real.attack`); a `strike` beat gives `hit` on the attacker in that direction, or `appear` then `hit` if there is none; the attacker gets `leave` after a beat when the next beat faces another direction or is a block, unless `real.keep`; the last beat always ends with `leave`. Low Block answers `partner_low_kick`, High Block `partner_overhead`, the inside blocks `partner_hook_punch`.

- [ ] **Step 1:** Failing tests: Basic Form 1's first three beats (L low block, L front kick, L reverse punch...) give appear at 0 from L with `partner_low_kick`, hits on the strike beats, and a leave before the first R beat; every kata in `content/katas` gives cues where each `appear` is later followed by a `leave`, and no beat has a hit without an attacker; `realUnlocked` is false on a new save, true after one clean run, and true for a save whose `coinOnce` has `kata:keon`; `drillPartnerCues(defense12)` ends with a `fall` reaction before the bow.
- [ ] **Step 2:** Fail. **Step 3:** Implement. **Step 4:** Pass, commit.

### Task G7: Make it real: on screen

**Files:** Modify `apps/client/src/ui/kataPractice.ts`, `apps/client/src/scenes/InsideScene.ts`; create `apps/client/src/ui/practicePartner.ts`.

- [ ] **Step 1:** A "Make it real" switch on each kata and self-defense row, locked with a short line ("Do it clean once to unlock") until `realUnlocked`. Kick combos have none.
- [ ] **Step 2:** `practicePartner.ts` draws partners from the cues: a student in a plain gi (the hero model with a different look) who steps in, plays the attack slowly so it stops short of the hero, reacts to each hit, and for a drill gets up and bows. Kata attackers leave by flying off screen with a spin (a code tween) or fading; never more than two on screen.
- [ ] **Step 3:** The taps, buzz, glow, coins and clean counts are identical with the switch on.
- [ ] **Step 4:** Preview: Basic Form 1 real, and #3 and #12 real (use `?drills=all`). Confirm nothing looks like a real fight. Record clips or screenshots for Jay. Checks pass, commit.

### Task G8: Words and notes

- [ ] **Step 1:** All new words live in `content/dojo/practice-words.json`. List every draft word, the step lists, and the flagged #1 block in `docs/action-zone-practice-notes.md`, with what Jay should try and what still waits on animations.
- [ ] **Step 2:** One full review of the branch against the spec; fix what it finds. Final checks pass, commit.

---

# Part A: the art session

Work only in `incoming-art/claude-drill-moves/` (plus read-only use of `incoming-art/tools/`, `incoming-art/claude-kata-moves/` and `incoming-art/claude-hero-v3/`). Do not edit `apps/`, `packages/` or `content/`.

### Task A1: Learn the pipeline and prove one move

- [ ] Read `incoming-art/claude-kata-moves/README.md`, `incoming-art/NOTES-FOR-CLAUDE-CODE.md`, `docs/style-guide.md` and how the Hero v3 sheets were rendered (1.5x, same camera, same frame size and facings as the kata moves). Make `drill_back_fist` end to end: animate, render every facing and layer the kata moves have, build a preview sheet and a GIF beside an existing kata move at the same scale. Write the exact steps in the README. Commit.

### Task A2: Kicks

- [ ] `drill_inside_kick`, `drill_outside_kick`, `drill_spin_kick`, `drill_jump_spin_kick`, `drill_round_kick`, `drill_butterfly_kick`, `drill_side_kick`. Match Jay's descriptions in `docs/curriculum.md`. One preview sheet and GIF per move. Commit per move or small batch.

### Task A3: White belt self-defense (#1–5)

- [ ] `drill_parry`, `drill_side_step`, `drill_double_punch`, `drill_double_punch_low`, `drill_punch_high`, `drill_outside_block`, `drill_spin`, `drill_spin_elbow` (the back fist is done). Follow `docs/self-defense.md`. Previews. Commit.

### Task A4: Yellow belt self-defense (#6–10)

- [ ] `drill_arm_wrap`, `drill_chin_strike`, `drill_hook_punch`, `drill_elbow`, `drill_palm_heel`, `drill_block_strike_low`, `drill_block_strike_high`, `drill_knifehand_block`, `drill_grab`. Previews. Commit.

### Task A5: Orange belt self-defense (#11–15)

- [ ] `drill_osotogari`, `drill_rib_punch`, `drill_stomp`, `drill_fighting_stance`. Previews. Commit.

### Task A6: Partners

- [ ] `partner_hook_punch`, `partner_jab`, `partner_reach`, `partner_stick_swing` (with a padded training stick prop layer), `partner_low_kick`, `partner_overhead`, `partner_flinch`, `partner_stagger`, `partner_fall`, `partner_get_up`. Attacks are slow and stop short. For the paired moves (arm wrap, grab, osotogari) make a side-by-side preview of hero and partner so the contact lines up. Commit.

### Task A7: Hand-over

- [ ] One review page for Jay (`incoming-art/claude-drill-moves/preview/index.html` or a single contact sheet) showing every move by name beside its description from Jay's notes. In the README: the list of animation keys delivered, frame counts, facings, the exact import command for `tools/art-import/` to pack them as a `drill-moves` pack, and the added download size. Do not import into `assets/`: that happens after Jay approves.
