# Monster jobs design (monsters that make problems, powers that answer them)

Date: Dec 3, 2026. Owner: Jay. Status: Jay approved the idea in conversation ("Yes, that's it"); this
write-up waits for his approval.
Builds on `docs/superpowers/specs/2026-12-03-three-powers-design.md` (the powers must be in first).

## Why

Jay, after playing the Three Powers build: "there realistically arent any situations. the 'tough'
situations are where your getting swarmed and have a hard time seeing when to tap counter because of all
of the red circle spam... the monsters feel really stupid and like I said, just a swarm to a magnet."

The powers are meant to be tools, and a kid should feel that one tool fits a problem better than
another. What success sounds like (Jay): two kids comparing notes, one saying floor 3 was easy because
they used the right technique for the thing that keeps wiping everyone out, the other wanting to go home
and try it. Today that cannot happen: every monster walks at the player and swings, so there is only one
kind of trouble and no tool can be "right".

What exists today: the data already has a shield monster, a thrower (Ladle Lobber), a charger (Rolling
Pin), a splitter (Dough Blob), a heavy (Brute) and small fast ones (Swarmer, Spark Sprite). All of them
use the same chase code (`chase` in `packages/sim/src/world.ts`), so they feel the same. Only two may
attack at once and the rest circle, but they circle less than a tile outside attack range, so it still
reads as a pile.

## Goals

- A swarm is readable: the player can always tell which attack is next and when to tap Counter.
- Each monster has one job a child can name after meeting it once.
- Each room is a problem a child can describe to a friend.
- Using the fitting power on a monster is rewarded loudly, so the child notices which tool was right.
- Every room can still be won with Counter and normal hits alone.

## Not in this project

- New monster art or animations. Behaviour only, with code-drawn tells.
- Bosses and Guardians (they already have their own patterns).
- Green belt and up. Same pattern later.
- New powers, or changes to what a power does. Powers only gain a "fits" tag.

## What would make this a failure

- A room that cannot be won without one particular power.
- A monster a 7-year-old cannot hit (a runner that never stops).
- More red on screen than today.
- Any attack without a warning (hard rule), or a warning hidden by another effect.
- The reward for the right tool being so strong that fights become "press the matching button".

## Approaches considered

1. **Tune numbers only** (speed, health, wind-up times). Cheap, but the monsters still all do the same
   thing. Rejected.
2. **Jobs for the existing monsters, rooms built as problems, a loud reward for the right tool**
   (picked by Jay). No new art; white to orange floors first.
3. **A new set of monsters designed around the powers.** Best fit, but needs new art and months.
   Later, once approach 2 has shown which jobs are fun.

## The design

### 1. A swarm you can read

- Monsters waiting their turn hang back clearly (a wider ring than today) and keep moving around the
  hero, so it looks like they are looking for an opening.
- Attacks come one after another, never at the same moment: a second wind-up may not start until the
  first is at least a set number of ticks along.
- Only the attack that will land next shows the full bright red warning. A second one shows faint, and
  turns bright when it becomes next.
- Counter always answers the attack that will land soonest.

### 2. Every monster has a job

A job is a way of moving plus one tell and one weakness. Jobs are data on each monster.

| Job | Monster today | What it does | Its weakness | Power that fits |
| --- | --- | --- | --- | --- |
| Rusher | Bopper | Walks in and swings | Counter it | (Counter) |
| Pack | Swarmer, Doughling | Many small ones surround the hero | They are close together | Kiai!, Breaker Punch |
| Heavy | Brute | Slow, big wind-up that a Counter only half stops | Its back is open after the slam; it gets winded | Lightning Slip (behind it), kick power |
| Darter | Spark Sprite | Runs in, hits, runs out of reach, then stops to catch its breath | Slow while it pants | Iron Grip |
| Thrower | Ladle Lobber | Keeps its distance, backs away, stays behind other monsters | Weak up close, slow to turn | Kick Rush |
| Blocker | Shield | Nothing hurts it from the front; turns slowly to face the hero | Its back and sides | Thunder Throw (breaks the guard) |
| Charger | Rolling Pin | Rolls down a lane (as today) | Stuck for a moment after a roll | Dash (as today) |
| Splitter | Dough Blob | Splits in two when beaten (as today) | The halves are a Pack | Kiai!, Breaker Punch |

- The Darter always pants within reach after two darts, so normal hits work.
- The Thrower backs away only so far and never leaves the room's open area.
- The Heavy's slam can be stepped out of, dashed out of, or half blocked. It is never unavoidable.

### 3. Each belt meets the jobs its powers answer

A belt's floors introduce the jobs that belt's own powers fit, so a new power always has a use.

| Floors | New jobs | Powers that student has |
| --- | --- | --- |
| White | Rusher, Pack, Heavy | Spin Kick, Kiai!, Lightning Slip |
| Yellow | Darter, Thrower | adds Iron Grip, Kick Rush |
| Orange | Blocker, Charger, Splitter | adds Thunder Throw, Breaker Punch |

A job is introduced alone, in an easy room, with a one-line Sensei hint (the monster's `senseiLine`),
before it appears mixed with others.

### 4. Rooms are named problems

A problem is two jobs that cover for each other, set up as a formation the monsters try to keep.

| Problem | What it is | Belt |
| --- | --- | --- |
| The Pile-On | A big Pack around one Rusher | White |
| The Big One | A Heavy with a few Pack members getting in the way | White |
| Hit and Run | Darters while a Rusher keeps the hero busy | Yellow |
| The Back Row | Throwers behind a line of Rushers | Yellow |
| The Wall | Blockers standing between the hero and a Thrower | Orange |
| The Lane | Chargers rolling through a Pack fight | Orange |

The problem's name shows for a moment when the room starts. Problems are data in `content/rooms/`.

### 5. The right tool gets a loud reward

- Each power lists the jobs it fits. When it hits a monster of that job, the game shows **"Great
  answer!"**, the monster is knocked silly for longer, and the hit does extra.
- The first Great answer on each kind of monster adds a stamp to its Monster Journal page ("You found
  its weakness") and pays a small coin bonus once.
- Nothing is lost for using a different power. The reward is a bonus, never a requirement.
- Great answer is smaller than any real-achievement celebration (hard rule).

## Constraints

- All behaviour lives in `packages/sim`, deterministic, 20 ticks per second. Jobs, formations, fits and
  numbers are data; tuning numbers in the single config file.
- Every attack keeps its warning. Guided, Standard and Challenge difficulty keep their counter windows.
- The balance checks and practice bots must still pass; bots learn the new behaviours.
- Phone first: tells are readable on a small screen and never rely on colour alone.
- New words (job names, problem names, "Great answer!") are drafts until Jay approves them.

## Calls Claude made (Jay can change any of them)

1. Which monster gets which job, and which belt meets which job (the two tables above).
2. Great answer starting numbers: +50% damage on that hit, the knocked-silly time doubled (inside the
   existing hold cap), 20 coins once per monster kind.
3. Second wind-up waits until the first is 8 ticks along; waiting monsters ring the hero about 2 tiles
   outside their attack range.
4. The Darter pants for 2 seconds after every second dart.
5. Bosses are untouched.
6. Problem names and "Great answer!" are draft words.

## Left to the builder

- How jobs are written in the monster data and how `chase` is split per job.
- How formations are described in room data and how monsters hold them.
- The code-drawn tells for each job, following `docs/style-guide.md`.
- Which existing rooms become which problems, and how many new rooms are needed.
