# Three Powers design (replaces the Tool Belt)

Date: Dec 3, 2026. Owner: Jay. Status: waiting for Jay's approval.
Replaces `docs/superpowers/specs/2026-11-24-tool-belt-design.md`.

## Why

Jay's goal is "the ABCmouse of martial arts": a fun way to practice that makes students better, and a
game kids want to open. The Tool Belt works against that. It has 15 tools that fire by themselves, 7 of
them on the same trigger (a Perfect Counter), so a child cannot tell which tool did what. Jay: it is
"complex for kids to understand" and adds "randomness that a child will find confusing as opposed to fun."

Jay's answer is to split the game into three systems that tie into each other:

- **Action Zone:** the dojo training ground. Students practice all of their real material (kata,
  self-defense, kick combos) for coins.
- **The Tower:** a video game first. Real progress gives a few beautiful powers; it does not try to
  bring every training move into the fight.
- **Street Smarts:** real-life situations and the tools to handle them.

This document covers **project 1: the Tower's powers.** Action Zone practice for self-defense and kick
combos is project 2 and gets its own design. Street Smarts mostly exists and comes third.

## Goals

- A child understands every power: one button, one press, one clear and good-looking result.
- Every real sign-off still gives something in the game right away.
- Each of the three power buttons has a different job, so choosing which to press is easy.
- Powers look great, in the belt's color, drawn in code.

## Not in this project

- Practicing self-defense and kick combos in Action Zone (project 2).
- Powers for green belt and up (self-defense #16+, David and Goliath and later katas, kick combos 4+).
  They follow the same pattern later. Until then a higher belt uses the white to orange powers.
- New hero animations. Powers use today's motions (jab, counter, strike) as stand-ins.

## What would make this a failure

- A power that fires by itself, or whose result a child cannot see.
- A sign-off that gives nothing visible.
- So many effects in a fight that enemy attack warnings are hard to see. Every enemy attack must stay
  clearly telegraphed (hard rule).
- Practice in the game changing a power's strength (rule 10: Mastery gives no power).

## Approaches considered

1. **Keep the Tool Belt and simplify it** (fewer tools, clearer triggers). Cheapest, but tools still
   fire by themselves, which is the thing Jay finds confusing. Rejected.
2. **Bring back Seal families as they were** (always-on effects that add up per technique). The code
   exists, but the effects are invisible stat changes and each rank is a different effect. Rejected.
3. **Three pressed powers, one per kind of training** (picked by Jay). One button each for the kick
   power, the kata power and the self-defense power. Self-defense is grouped five techniques to one
   power that grows with each sign-off.

## The design

### The fight buttons

Counter and Dash stay as they are. Three power buttons sit beside them. Each button shows the **name of
the equipped power** (never "Kata" or "Strike") and refills with a ring after use.

| Button | Job, as a child learns it | Earned by |
| --- | --- | --- |
| Kick power (today's STRIKE button) | One big hit on one enemy | Kick combo sign-off |
| Kata power (today's KATA button) | Hits everyone, in its own way | Kata sign-off |
| Self-defense power (new) | Gets you out of trouble | Self-defense sign-offs |

A student with several belts has several powers of each kind and equips **one per button** on the
Fighting Style screen before a climb. With Sensei's Pick on, an empty button gets the newest earned
power. A button with nothing earned yet is not shown (the kick button always has Spin Kick).

### Self-defense powers

One power per family of five techniques (one family per belt). The power **unlocks at the first
sign-off in its family** and is the **same move at every level**; each further sign-off makes it
stronger and bigger (levels 1 to 5). Many students earn all five in one class and go straight to
level 5, which is fine. The button shows five small pips for the level.

| Family | Power | What it always does | What grows, level 1 to 5 |
| --- | --- | --- | --- |
| White, #1–5 | **Lightning Slip** | The hero flashes to the side in a streak of light, cannot be hit during the slip, and lands fast punches on the closest enemy | Punches: 2, 3, 4, 5, 6. The streak gets longer and brighter |
| Yellow, #6–10 | **Iron Grip** | The hero catches the closest enemy, which cannot move or attack while held, then strikes it | Hold time and the strength of the final strike |
| Orange, #11–15 | **Thunder Throw** | The hero throws the closest enemy down; the landing shakes the ground and hits enemies nearby | Throw strength and how wide the ground shake reaches |

Starting numbers (guesses, tuned with the balance bots; 20 ticks = 1 second; strength is a share of
Power like a Strike's):

| Power | Level 1 | Level 5 | Recharge |
| --- | --- | --- | --- |
| Lightning Slip | slip 1.5 tiles, safe for 8 ticks, 2 punches at 0.5 | 6 punches at 0.5 | 240 ticks |
| Iron Grip | hold 12 ticks, final strike 1.5 | hold 24 ticks (the hold cap), final strike 3.5 | 320 ticks |
| Thunder Throw | hit 2.0, down 30 ticks, shake radius 1.0 at half strength | hit 4.0, shake radius 2.0 | 360 ticks |

Levels 2 to 4 step evenly between. Holds and downs respect the existing hold cap
(`COMBAT.counter.holdCapTicks`). Bosses are not held or thrown: they take the hit only. Self-defense
powers cost no Focus; they only recharge.

### Kata powers

One per kata, unlocked by that kata's sign-off. A kata is a single sign-off, so there are no levels.

| Kata | Power | What it does | Why it fits |
| --- | --- | --- | --- |
| Basic Form 1 | **Kiai!** (unchanged) | A huge kiai stuns everyone around the hero | The form's kiai |
| Basic Form 2 | **Kick Rush** (replaces Four Corners) | The hero charges forward in a straight line with three front kicks and punches, hitting everything in the path | The form's run down the middle: front kick, punch, three times |
| Keon | **Breaker Punch** (Iron Wall renamed) | The hero guards for a moment, then one mighty reverse punch blasts everyone close | Keon is blocks answered by reverse punches |

Starting numbers: Kiai! as today. Kick Rush: 3 tiles forward in the facing direction, a path 1 tile
wide, three hits at 0.8, recharge 440 ticks. Breaker Punch: today's Iron Wall numbers (strength 4.0,
radius 1.6, recharge 560), plus hits do no damage during a 10-tick guard before the punch.

### Kick powers

Unchanged: Spin Kick, Jumping Spins, Butterfly Flow, one per kick combo. The only change is that the
button shows the power's name.

### How the powers look

- Effects are drawn in code (light streaks, rings, sparks, ground cracks, screen shake), in the color of
  the belt the power belongs to: white-gold, yellow, orange. This ties to the story's light.
- One power effect lasts about a second or less and never covers an enemy's attack warning.
- Jay approves each power's look before it goes live.

### Practice makes a power shine (the Action Zone tie)

Jay, Dec 3: practicing in the dojo should reward the Tower, **visually only**, without crowding the
screen. So practice changes the finish on a power the student already has; it adds nothing new to the
screen and never changes strength.

- Each power has three looks: plain, **Polished** and **Mastered**.
- Polished: the power's effect gains a gold edge. Mastered: it also ends with a short sparkle, and the
  button shows a small star.
- A look is earned by clean practice runs of the matching real material in Action Zone: the kata for a
  kata power, the family's self-defense for a self-defense power, the kick combo for a kick power.
  Starting numbers: 5 clean runs for Polished, 20 for Mastered (in the tuning file). Runs that used a
  hint or had mistakes do not count.
- Looks are never lost. Nothing fades for not playing (hard rule).
- Kata practice exists today, so kata powers can earn their looks in this project. Self-defense and
  kick power looks switch on when project 2 builds that practice.

### What a sign-off gives now

- **Self-defense, first in its family:** a "New power" card, for example "New power: Lightning Slip".
- **Self-defense, later in the family:** a smaller card: "Lightning Slip grew stronger (3 of 5)". Several
  at once are shown as one card with the final level.
- **Kata:** "New kata power: Kiai!". No Tool Belt pocket.
- **Kick combo:** as today.
- All sign-offs keep today's Power and Health boost. These cards stay smaller than the sign-off card
  itself, and real promotions keep the biggest celebration.

### What goes away

- The Tool Belt: its 15 tools, pockets, the pocket row on the Fighting Style screen, the "New tool"
  card and the Tool Belt lesson words.
- The leftover always-on kata power list (`content/abilities/kata-powers.json`, all placeholders).
- Seals stay hidden from players, as they are today.
- Old saves: equipped tools are dropped quietly; the kata pick is kept (Four Corners becomes Kick Rush,
  Iron Wall becomes Breaker Punch); the self-defense button gets the newest earned power.

## Constraints

- Rules live in `packages/sim`, deterministic, 20 ticks per second; the client only draws.
- Powers, names, words and numbers are data in `content/abilities/` (no school hardcoded); tuning
  numbers in the single config file.
- Phone first: five buttons must fit in landscape inside the safe areas and work by touch alone. On a
  computer the new button needs a key (builder picks a free one next to J, L and I).
- New words and looks need Jay's OK before going live.

## Calls Claude made (Jay can change any of them)

1. Self-defense powers recharge and cost no Focus. The kick power keeps its Focus cost for now, because
   its balance is already tuned; making all three recharge-only is a later choice.
2. Bosses cannot be held or thrown; they take the hit.
3. Three looks per power (plain, Polished, Mastered) at 5 and 20 clean practice runs.
4. Higher belts wait for a later project and use the white to orange powers meanwhile.
5. All names (Lightning Slip, Iron Grip, Thunder Throw, Kick Rush, Breaker Punch) and card words are
   drafts.

## Left to the builder

- How the data files are shaped and how the old Tool Belt and Seal code is removed or reused
  (`packages/sim/src/tools.ts`, `loadout.ts`, `rewards.ts`, `world.ts`, `kataPowers.ts`).
- Button layout, sizes and the pip and star marks, following `docs/style-guide.md`.
- Updating the tests, the practice bots (they must press the new button) and the tutorial lesson that
  teaches the Tool Belt today.
