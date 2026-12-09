# Action Zone practice design

Date: Dec 3, 2026. Owner: Jay. Status: Jay described this in conversation and asked for it to be built
without a further review ("create the plan... pass the work off and get them building"). The section
"Calls Claude made" lists everything Jay has not seen in writing.
Companion to `docs/superpowers/specs/2026-12-03-three-powers-design.md` (project 1). This is project 2.

## Why

Jay wants "the ABCmouse of martial arts": a training tool that makes students better at their real
material and is fun enough that they open it. Action Zone is "the dojo training ground where the student
is able to practice ALL of their information, just like they were in the dojo, for coin rewards." Kata
practice exists. Self-defense and kick combos have nothing yet.

What practice is for (Jay): **"remembering the steps in the right order."**

## Goals

- A student can practice every kata, self-defense technique and kick combo they have reached.
- Practice is a memory game: tap the steps in order, and the hero performs them.
- The hero's motions are the real moves, so the game never teaches a wrong motion.
- "Make it real" shows what the moves are for, with a training partner.
- "Sensei calls" trains recall of any technique by its number.
- Clean practice pays coins and counts toward the Polished and Mastered looks on Tower powers.

## Not in this project

- Green belt and up (self-defense #16+, kick combos 4+, later katas). Same pattern, later.
- Any change to the Tower or its powers (project 1 owns that).
- Timing or reflex tests. Practice is about order, not speed.

## What would make this a failure

- A hero motion that does not match the real move.
- Practice that pays so well that tapping a three-step technique over and over is the best way to earn coins.
- A partner scene that looks like a real fight, or frightens a six-year-old.
- Anything here changing power strength, real rank, or Power Rating.

## Approaches considered

- **A. Everything in one release** (picked by Jay: "I have a long time"). Both practices, Sensei calls,
  Make it real and all the animations, built together.
- **B. In stages, in the air first** (Claude's pick). Testable sooner, but Jay preferred one release.
- **C. Make it real for kata first.** Fast to something impressive, but leaves the bigger gap open longer.

## The design

### Three kinds of practice, one pad

The Action Zone practice menu (opened where kata practice opens today) has four entries: **Kata**,
**Self-Defense**, **Kick Combos** and **Sensei Calls**. A student sees the material of every belt up
to and including their own (a white belt has Basic Form 1, self-defense #1–5 and kick combo 1).

- **Kata:** unchanged (tap the direction, then the move).
- **Self-defense and kick combos ("drills"):** no arrows. The student taps the steps in order and the
  hero performs each one to the air. A wrong tap gets a gentle buzz and is counted; after two misses on
  the same step the right button glows. **Watch** plays the drill and says each step aloud. **Hint**
  lights the next step. All of this works exactly as kata practice does today.
- **What stops a short technique being too easy:** the buttons show the drill's own moves plus a few
  "decoy" moves from similar techniques (for #3, the Elbow from #5). Buttons sit in a fixed order that
  is not the answer order.
- Kick combos build on each other, so combo 3 contains combos 1 and 2.

### Make it real

A switch on each kata and each self-defense technique. Kick combos do not have it.

- **Unlock:** per item, after its first clean run in the air.
- **What it changes:** only what is shown. The steps and buttons are the same.
- **Self-defense:** a training partner stands in front of the hero and feeds the technique's attack,
  slowly. It never lands. The game pauses for the student's taps; the hero's steps land on the partner,
  who reacts to each one (flinch, stagger, or a fall for a throw), then gets up and bows.
- **Kata:** attackers appear as needed (Jay). In Basic Form 1 an attacker appears to the left and
  reaches forward or kicks at the hero's side; the hero low blocks, steps forward and strikes; the
  attacker flies off screen comically or disappears; the next attacker appears where the kata turns.
  The game works the attackers out from the kata's own beats: a block beat brings an attacker from that
  direction with the attack that block answers, strike beats land on it, and it leaves when the kata
  turns away. A kata step can override this where the real application is special.
- **Partners** are friendly students in plain gis, never monsters. Nobody is hurt; flying off is a
  joke, not an injury.
- A Make it real run counts the same as an air run for coins and looks.

### Sensei Calls

A game mode for memory. Sensei calls a random technique number from the self-defense the student has
reached ("Number seven!", spoken and shown). No name and no steps are shown. The student taps the steps
from a bigger set of buttons (the called technique's moves plus decoys). Five calls make a round. The
result shows how many were clean, and the best round is remembered. Kata and kick combos may join later.

### Coins and looks

- Coins follow kata's pattern (a one-time amount for the first clean run, a smaller amount per clean
  run after, very little with mistakes or a hint), with **smaller amounts for short drills**, in the
  tuning file. The existing rule that repeats of the same thing pay less in one day applies.
- Every clean run (air or real, no hint, no mistakes) adds one to that item's clean-run count. These
  counts feed the Polished and Mastered looks from project 1. Counts are never lost.
- Sensei Calls pays per clean technique plus a small bonus for a perfect round.

### Animation

The tapping game is the small part; the animation is the large part. The hero needs each real move, made
in Blender from the same hero model the kata moves were made from (`incoming-art/claude-kata-moves`),
and partners (the same model with a different look) need the attacks they feed and their reactions.

- **A drill is hidden from players until all of its moves have their real animation.** Stand-in motions
  are for testing only.
- Jay approves every animation before it goes into the game (project rule).

### Steps data

The steps for kick combos 1–3 and self-defense #1–15 are written as data from `docs/curriculum.md` and
`docs/self-defense.md`, in Jay's words where he gave them. They wait on Jay's check, as the katas do.

## Constraints

- Practice rules live in `packages/sim` (deterministic, seeded random for Sensei's calls); the client draws.
- Drills, moves, decoys, words and coin amounts are data; no school is hardcoded.
- Phone first, landscape, touch alone; buttons readable on a small screen.
- Spoken words use the phone's own voice, as kata Watch does. No new libraries.
- No punishment: nothing is lost for not practicing.

## Calls Claude made (Jay can change any of them)

1. Make it real unlocks per item after the first clean air run, and pays and counts like an air run.
2. Decoy buttons on drills, so short techniques test memory.
3. Sensei Calls: self-defense only, five calls a round, no name or steps shown.
4. Drill coins: self-defense 60 first clean / 8 clean / 1 with mistakes; kick combos 120 / 15 / 2;
   Sensei Calls 8 per clean technique plus 40 for a perfect round. Kata stays 250 / 30 / 3.
5. Partners are students in plain gis who bow at the end.
6. The step lists (see the plan) are Claude's reading of Jay's descriptions. #1's "block" is not named
   in the notes; it is drafted as an outside block and flagged.
7. A weapon in #13 and #14 is shown as a padded training stick.
8. All new words are drafts.

## Left to the builders

- How the pad code is shared between kata and drills.
- Menu layout, button art and icons, following `docs/style-guide.md`.
- The order animations are made in, and how they are packed.
