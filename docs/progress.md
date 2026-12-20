# Progress

## Dec 13: overnight art in the game (branch claude/art-in-world, not on main)
Jay approved all 12 overnight batches. Branch `claude/art-in-world` (folder `Desktop/Dojo-game-art-world`) holds the world art (Town v2, Tower floors v2 with torches/banners/lanterns, Home Dojo v3, the Gate, loot pouch, twist icons, spool, bow mat, hold ring, Star Wall), merged with `claude/art-in-ui` (icons B4, move icons, Street Smarts props and badges, birds and butterflies, story characters, auras, effect shapes, Seal medallion and slots, style icons, sharp hero, Sensei portrait, 3x stand). Typecheck, 1907 tests and both builds pass.

**Not yet seen on screen (check first):** the promotion ceremony with the sharp hero, the sharp hero in Equipment, the Seal medallion celebration, the chapter 1 ending, the little shades, the hold ring, and the Loom Keeper spool in a real fight.

**Known leftovers:**
- The "elite star" now circles dizzy enemies; the game has no elite dots.
- Turned sideways with a skin worn, the creator shows no skin (as before).
- The Home Dojo's top wall sits partly under the title bar on a landscape phone (old framing).
- Street House labels overlap on narrow screens (old).
- The Sensei goatee looks stepped (it's in the model).
- Town birds use `Math.random` (client only).

**Next:**
- Jay tries the preview on his phone.
- Then copy to `main` with his OK.
- Decide the sharp test.
- Fable takes over from here.

## Dec 12–13 overnight (branch claude/art-polish, not on main)
Full visual review plus new Blender art for Jay's morning review, all in new `incoming-art/claude-*` folders; no game code touched. Review page with before/after pictures: `docs/art-polish-2026-12-13.md`. Batches: icons (town, home, creator), Tower pieces and promotion Gate, Star Wall, Home Dojo room v3, practice move icons, Street Smarts props, birds/butterflies/Sensei badge, story characters, auras and effects, Town v2, Tower floors v2, sharper hero and Sensei portrait, 3x hero stand. Also a low-resolution audit (most world art is blown up about 3.6x on a phone). Next: Jay reviews; import approved batches; decide the sharp test.

## Milestone 0 — Setup (2026-10-05)

**Done**
- Repository layout from CLAUDE.md created; docs moved into `docs/`.
- Blank Phaser 3 + TypeScript + Vite game in `apps/client` showing a "Dojo Ascent" title screen: landscape, fills the screen, respects safe areas, "turn sideways" message in portrait, pauses in the background.
- Set up for Capacitor later (relative paths, `dist` output); Capacitor not yet installed.
- `packages/sim` with Vitest and one passing test (20 ticks per second).
- `docs/decisions.md` and `docs/progress.md` created.

- Cloudflare hosting connected (a Worker project named `dojo-ascent`, set up in `wrangler.jsonc`). The work was copied onto `main` so Cloudflare publishes it.

**Problems Jay reported**
- The Cloudflare Pages steps didn't match his screen: Cloudflare now creates a "Worker" project by default. Fixed by adding `wrangler.jsonc`.
- The first Cloudflare build failed because `main` didn't contain the game yet. Fixed by copying the work onto `main`.

**Confirmed**
- Jay opened the Visit link on his phone, turned it sideways, and saw the "Dojo Ascent" title screen. Milestone 0 is done.

**Next**
- Milestone 1: Movement (start in a fresh session).

## Milestone 1 — Movement (2026-10-06)

**Done**
- One training room (`content/rooms/training-room.json`) with outer walls, pillars, and a long inner wall.
- Movement rules in `packages/sim`: stick movement, tap-to-move with a route around walls, sliding along walls, 20 ticks per second. 13 automated tests pass (never through walls, same inputs always give the same result, saveable state).
- The Phaser game draws the room and a placeholder character (a white circle with a belt and a dot showing which way it faces), with a gold ring where it's walking to and a small walking bob.
- Title screen now says "Tap to start".
- Pushed to the `claude/determined-noether-ikwere` branch. The Cloudflare preview link was hard to find (Cloudflare moved previews to the build page), so with Jay's OK the work was copied onto `main` (the live link) on 2026-10-06.

**Confirmed**
- Jay tested on his phone: tap-to-move and the stick both work great. He asked for a slightly bigger character, which was done (about 35% bigger on screen). Milestone 1 is done.

**Next**
- Milestone 2: Combat core (fresh session).

## Milestone 2 — Combat core (2026-10-06)

**Done**
- Combat rules in `packages/sim`: automatic basic attacks, Strike, Counter with Perfect Counter / Block / Hit, Health, Focus, the combo counter and its bonus, the brute's routine (walk up, wind up, swing, recover), stagger, defeat and return to the room start, and the "only two attackers at once" rule. 41 automated tests pass (including: every attack is telegraphed for its full wind-up, the counter window is exact on each difficulty, stepping out of the red circle avoids damage, and the same button presses always give the same fight).
- The brute as a data file (`content/enemies/brute.json`) placed in the training room.
- In the game: the brute with its red warning circle, a "!" and a wind-up sound; the Strike and Counter buttons in the bottom-right corner (Strike fills up as Focus builds and pulses when ready); a health bar, a Focus bar and a combo counter; hit flashes, a short freeze on impact, screen shake, sparks, damage numbers, a big "PERFECT!" moment, and generated sounds.
- Pushed to the `claude/practical-pascal-jyrddw` branch, then copied onto `main` (the live link) with Jay's OK on 2026-10-06.

**Jay's feedback**
- Good for ages 10 and up; brute pace and damage are right. For Guided, the danger circle now fills at normal speed and then holds "nearly full" for 0.5 s (vs 0.3 s on Standard), so young kids still have to time the tap (testable with `?difficulty=guided` on the link).

**Confirmed**
- Jay approved the new Guided timing. Milestone 2 is done (2026-10-06).

**Decided for milestone 3 (fights with several enemies)**
- Attacks landing at the same moment stay as they are: one Counter covers one attack (Jay's call: realistic, forces judgement calls).
- Add a **Dash** button so players can get out of the way before overlapping attacks land. Plan its details with Jay first.
- Grunts move faster than brutes (see decisions).

**Next**
- Milestone 3: A full floor (fresh session).

## Milestone 3 — A full floor (2026-10-06)

**Done**
- **Dash** button (no protection mid-dash, per Jay).
- **Swarmer** and **Shield Guard** enemies, plus the **Floor Keeper** boss (two attacks, calls in swarmers at half health). Waiting enemies circle the player; still only two attack at once.
- **A 7-room floor** from a library of 10 hand-made rooms: door choices (battle, challenge, treasure, rest), health carrying over, chests, the rest shrine, challenge timers, then the boss and its chest, then the door home.
- **Room grades** S / A / B, with a bonus item for S.
- **9 Insights**: pick 1 of 3 after each battle or challenge room.
- **Loot**: hand wraps, gi and charms with rarity colors and chimes, the 70 / 22 / 7 / 1 rarity shares, and bad-luck protection (guaranteed Rare on the 5th dry run).
- **Home Dojo screen**: Enter the Tower, Practice room, last run summary, personal bests with "NEW!", and gear you can wear, with up/down arrows.
- Rooms, enemies, Insights and loot tables are data files in `content/`. 64 automated tests pass (including a full floor played start to finish, rarity shares, bad-luck protection, the same seed giving the same run, and defeat keeping your items).
- Checked on a phone-sized screen in a test browser: Home, a battle room, the grade, the Insight cards, treasure room and doors, the boss with its helpers, coming home to the summary, the gear screen, and the practice room's Home button.

**Not done / known limits**
- ~~A run in progress isn't saved if the app is closed.~~ Fixed in K11/M7-P11: the run is saved at the start of each room.
- Real fights haven't been balanced beyond the starting numbers; Jay's playtest decides.

**Next**
- Jay plays full runs on his phone and gives feedback (run length 10–15 minutes? enemy mix? Dash feel?).
- Milestone 4: Training link (mock data), in a fresh session.
- With Jay's OK, milestone 3 was copied onto `main` (the live link) on 2026-10-06 for testing.

**Jay's first playtest and changes (2026-10-06)**
- Lost twice, won once. Feedback: too many treasure rooms in a row; fights messy and crowded; swarmers and brutes too close in speed; no reason to run and pick off swarmers.
- Ran a balance simulation, then: treasure rooms never back to back (max 2 per floor), swarmers faster (4.0), brutes slower (1.2) and they get **winded** after a long chase (stop and take +50% damage), waiting enemies circle farther out, lighter freezes on small hits. 67 tests pass.
- Street Smarts doors idea saved for milestone 6 (see decisions).
- Copied onto `main` for Jay to test again.

**Next**
- Jay re-tests: can he now separate swarmers from the brute, and does running feel worth it? Is the crowding better?

**Claude's own playtest (2026-10-06)**
- Built a computer player that plays full runs (`npm run balance` in `packages/sim`) and used it to tune: enemy waves, tougher enemies, a catch-your-breath heal after fight rooms, fairer grades, less enemy loot, a gentler Training Yard. Typical players now win about 93% playing smart versus 78% standing and countering; the boss is the main challenge. 67 tests pass. Copied onto `main`.

**Next**
- Jay playtests: run time (shown on the run summary), whether waves feel less crowded, whether running and winded brutes feel good, and whether the difficulty feels right.

**Jay's second playtest (2026-10-06)**
- Waves made fights much cleaner. Leading swarmers away and fighting in groups works. Winded brutes are worth chasing, and the +50% damage is "perfect."
- Run time shown in the summary: 2:43 (about 3–4 minutes with menus). That's far below the docs' 10–15 minutes. Asked Jay to choose: longer floors, 5–7 minute floors (recommended), or keep as is until the student playtest.
- Guided (easy) mode not tried yet.
- Jay chose 5–7 minute runs (short phone sessions). Floors are now 8 rooms (7 + boss); docs updated. Copied onto `main`.

**Next**
- Jay confirms the run length feels right. Then milestone 3 is done.
- Milestone 4: Training link (mock data), in a fresh session. Try Guided (`?difficulty=guided`) when time allows.

**Final changes and sign-off (2026-10-06)**
- Fix: after a treasure room or rest shrine, every door leads to a fight; at most 2 rest shrines per floor (Jay found rest/treasure could skip all fights). 68 tests pass. Copied onto `main`.
- Dodge-only attacks (can't be Countered or Blocked) recorded for milestone 10.
- Jay is happy with the run length for now. **Milestone 3 is done.**

**Next**
- Milestone 4: Training link (mock data), in a fresh session.
- Still open: Jay to try Guided (`?difficulty=guided`) when he has time.
- Balance tool: `npm run balance` in `packages/sim` re-checks difficulty after any change.

## Milestone 4 — Training link with fake data (2026-10-07)

**Done**
- Three fake profiles of one student (Sam T.) in `fixtures/`, shaped like the DojoForge feed, with Action Zone's real belt list and technique names: brand-new white belt, white belt with 3 sign-offs and the Respect stripe, and yellow belt (all yellow signed off, approved to test, one white catch-up item).
- A hidden **testing screen** (tap "Home Dojo" 5 times). You can switch profiles, replay the celebrations, add levels, and see the **Power Rating** with its breakdown (hidden everywhere else).
- Abilities unlock from sign-offs: **Forms** (with a Form button in fights), **Strike upgrades**, **Technique Seals** (upgrading the Counter) and **Virtues** from stripes (with a Virtue button). Respect earned again becomes Shield of Respect II. A new **Abilities** tab shows each one with its real technique name, who signed it off and when, or what to sign off to unlock it.
- The character's **belt color and stripes** match the profile, in the Home Dojo and in fights.
- **Levels and experience**, capped by belt (10 per tier), with double experience below the expected level.
- **The Gate** tab: a lock per requirement, the time-in-rank sundial, Sensei's Seal with the test date, and "READY".
- **The Dojo Blessing** after class: glow, +50% experience, better loot.
- **Reward moments**, sized by importance, and the 4-step **promotion ceremony**.
- **The Path card**: next technique (or catch-up item), next class day, test day.
- The Insight "Second Wind" is renamed "Rally" (the Great Effort Virtue uses that name).
- 109 automated tests pass (new: profiles load, the curriculum's numbering, legacy grant and catch-up, Gate, Path card, Blessing, reward moment order, experience pacing and the level cap, the Power Rating split and its hard cap, and every Form, Seal and Virtue in a real fight).
- Checked on a phone-sized screen in a test browser:
  - the welcome
  - the stripe and sign-off moments
  - the full white → yellow ceremony
  - the Gate and Abilities tabs
  - the Virtue shield and Form switch in the practice room
  - experience after a run

**Not done / known limits**
- Spending Training Points, a loadout screen, Missions, the "Watch the real technique" videos, the promotion trophy and card, and Tower floors per belt are later milestones.
- Time in rank per belt now uses Jay's real numbers (2026-10-07). Classes before testing still assume 2 classes a week (open question in decisions).

**Next**
- Jay tests on his phone (steps in the session summary) and gives feedback.
- Milestone 5: Home Dojo basics, in a fresh session.

**Paused (Jay, 2026-10-07)**
- Milestone 4 is built and on the live link, but **paused, not signed off**. Grok bot is preparing material that should answer the open design questions (powers, numbers, black belt degrees) without back-and-forth. Come back to milestone 4 once that work arrives: compare it with `content/abilities/abilities.json`, the `PROGRESSION` / `POWER` settings and the open questions at the top of `docs/decisions.md`, then adjust.
- Jay's on-phone test of milestone 4 is still to do.
- Meanwhile: milestone 5 (Home Dojo basics), in a fresh session.

## Milestone 5 — Home Dojo basics (2026-10-07)

**Done**
- **A walk-around Home Dojo:** a small wooden room that fits the screen, the notice board (opens the Training Board, the old Home screen) and the door to the Tower.
- **The bow** when entering the dojo and at the start of each Tower floor (+15 Focus in the Tower).
- **Warm welcome cards** for the first visit and for coming back after 2+ days. Real reward moments now play in the dojo right after the bow.
- **Mess while away:** dust, leaves, scuffed mats and crooked weapons. Nothing for 4 hours, full at a week, and it stops there. It never removes anything or blocks play.
- **Cleaning:** sweep by walking over dust, tap Wipe on mats, tap Straighten at the rack, with puffs, sparkles and sounds. A full clean gives **Calm Mind** (Focus builds 20% faster for 3 Tower runs).
- **Decorating:** 11 decorations (3 starter gifts, 8 from Tower chests, the boss chest always has one). Drag to move, put away, place from the storage tray. Banners and scrolls go on the wall, and nothing can block the doorway.
- **Testing screen in the dojo** (tap "Home Dojo" 5 times): +1 day / +3 days / +1 week away, clean everything, get every decoration, start a new dojo.
- 128 automated tests pass. New tests cover: the mess curve and its cap, nothing ever removed, planned absences pausing mess, cleaning and Calm Mind, decorating rules (no blocking the door, wall items), saving and loading, boss-chest decorations, the bow's Focus, and Calm Mind's faster Focus.
- Checked on a phone-sized screen in a test browser: the bow, the first-visit card, the welcome back after a week, a messy dojo, sweeping, wiping, straightening, Calm Mind, dragging a mat, placing every decoration from storage, the testing screen, the Training Board's "◀ Dojo", and the bow at the start of a Tower floor.

**Not done / known limits**
- Watering plants, extra rooms per belt, visiting classmates, certified trophies (milestone 12) and real-life chores (after launch) aren't built.
- Planned absences pause mess in the rules, but nothing sends them until the DojoForge feed (milestone 9).
- Placeholder shapes until the art pack.

**Next**
- Copied onto `main` (the live link) with Jay's OK on 2026-10-07.
- Jay tests on his phone and gives feedback (does cleaning feel satisfying? is decorating easy? is the mess rate right?).
- Milestone 4 is still paused, waiting for Grok bot's design material.

**Jay's first test (2026-10-08)**
- It works. Fixed: the bow could be skipped by tapping elsewhere (now only the button counts, and Tower enemies wait hidden until the bow). The dojo was too zoomed out and decorations were hard to tap: the camera now zooms in and follows the character, and decorating is tap-to-pick, tap-to-place, with big arrow buttons. Copied onto `main`.
- Next: Jay re-tests decorating and the zoom on his phone.
- Jay: view much better, but moving was still clunky (a missed arrow tap moved the decoration across the room). Added a "Tap to move" or "Arrow pad" choice (asked the first time, changeable with the "Move" button); arrow mode ignores floor taps and catches near-misses. Copied onto `main`.
- Jay: the arrow pad covered the Done button. Fixed: top buttons always stay on top, and short screens get one row of big arrows. Checked at 844×390, 844×300 and 667×320. Copied onto `main`.

## Art in the game (2026-10-16)

Jay approved all four art batches from the Art Director bot. The placeholder shapes are replaced.

**Done**
- **The import step** (`tools/art-import/`): one command packs approved art from `incoming-art/` into small picture pages in `assets/art/` (about 10 MB in all).
- **The character** in the Tower, the dojo, the Training Board and the celebrations:
  - 13 moves in 8 directions, with the belt in the real rank's colours and stripes;
  - the promotion ceremony: bow, new belt tied, celebrate.
- **The four Tier 1 creatures:** moving, wind-ups with the warning glow, attacks, flinching, dizzy, winded, the boss calling for help, and the dissolve into light.
- **Tower rooms:** stone floors and walls, pillars, coloured doors with icons that open, the treasure chest's opening, and the glowing rest shrine.
- **Home Dojo:** the wooden room, all 11 decorations, scuffed mats, the crooked weapon rack, and the dust, footprints, towel and water bottle.
- 128 automated tests pass. Checked on a phone-sized screen in a test browser: walking, wind-up and attack, a treasure room's chest, a rest room, the practice room, the bow, the promotion ceremony, and a messy dojo with every decoration placed.
- Copied onto `main` (the live link) after each step, with Jay's OK.

**Not done / known limits**
- No special boss door yet (the boss uses the battle door).
- Style guide and fonts still to approve (open questions).
- Art may look slightly soft on high-end phones (see decisions).
- The menus, buttons and icons are still the simple placeholder style.

**Next**
- Jay tests on his phone (see the session summary for what to try) and gives feedback.
- Milestone 4 is still paused, waiting for the Grok bot's design material.

## Batches 5 and 6 in the game (2026-10-17)

**Done**
- The Floor Keeper's boss door, with its crown and gold glow, on the room before the boss.
- The customizable character: 2 bodies, 6 faces, 12 hair styles and the skin, hair and gi colours. It's used everywhere the character appears (Tower, dojo, Training Board, ceremony). Only the chosen look is downloaded.
- Try looks from the dojo's hidden testing screen (tap "Home Dojo" 5 times).
- 128 tests pass. Checked in a test browser: four different looks in the Tower, the promotion ceremony with body B, and the boss door.

**Next**
- The character creation screen, when Jay asks for it. Its open questions are answered: Boy/Girl bodies, numbered names for the other options.

## Character creation (2026-10-18)

**Done**
- A new student makes their character right after "Tap to start": Boy/Girl, Eyes 1–6, Hairstyle 1–12, skin, hair and gi colours. It's welcomed by their real name and belt.
- The Home Dojo's **Look** button changes it any time.
- The look is saved with the student's progress.
- 132 automated tests pass (new: the look is saved and loaded, old saves still work, a damaged look is ignored).
- Checked on 844×390 and 667×320 test screens: making a character, the dojo showing it, changing it, and Back.

**Next**
- Milestone 6 (Story and Street Smarts sample), which brings in Batch 7 (Sensei, Senpai, Kohai, the second instructor, the founder). It needs dialogue and quest drafts from the Content Writer, and Jay's approval of one Street Smarts script.

## Work-board item K1: docs check-up (2026-10-23)

**Done**
- Checked the game's belt list, kata names and requirement counts against `docs/curriculum.md`. The differences are listed for Jay in the K1 pull request; nothing was changed.
- Recorded Jay's work-board decisions in `docs/decisions.md`.
- `docs/GROK_BOTS.md`: the QA bot is active. Systems design (S1–S8) and the milestone 4 recommendations go to Dojo-Ascent Researcher & Planner (no sixth bot).
- Every "Claude Code" mention in `docs/` now says Dojo-Ascent Programmer.
- Sensei's Lessons: built in milestone 7, finished in milestone 10.
- Added Jay's self-defense #31–35 and kick combos 1–7, in his words. No game code changed.

**Next**
- Jay reviews the K1 pull request and answers its DECIDE list (including the term "party flex" in #33).
- Self-defense #36–45, kick combos 8–12 and the kata descriptions are still to come from Jay.

## J6: black belt time to 2nd degree (2026-10-23)

**Done**
- The three test profiles now give Black Belt 24 months (2 years) before 2nd degree, as Jay decided. Brown/Black stays at 12 months.
- The black belt tier's levels now take twice as much experience as brown/black's.
- New test checks this. 133 tests pass and the game builds.

**Next**
- Nic's DojoForge data needs the same 24-month value for black belt.

## G1: guided first Counter (2026-10-23)

**Done**
- New players get Sensei's guided first Counter (Learning proposal 6). On the first warning the game slows down. Once the circle is nearly full, it holds still with Counter pulsing until the player taps it, and that tap is always a Perfect Counter. On the next two warnings the help fades. It runs once per profile.
- Sensei's lines come from `content/tutorial/sensei-lessons.json`, copied word for word from the draft.
- 6 new tests. 140 pass (1 balance report skipped) and the game builds.
- The balance player has a new "masher" style that never Counters, for QA's never-Counters players.
- Checked on an 844×390 test screen: the game holds still, tapping Counter gives "PERFECT!" and "You did it! Perfect!", and the step is saved.

- Gentle nudge: after 5 seconds of holding still, Sensei shows a kind hint and Counter pulses more strongly. It repeats calmly and never ends the hold. The guide also runs in the practice room.

**Next**
- The Content Designer approves or replaces the nudge line.
- The guide teaches the Counter, but it does not win runs for someone who still never Counters afterward: the masher's win rate stays at 0%. The lessons that come after the guide (7–10, run 2 on) are the next step.
## S1 change 1: enemy mixes (2026-10-23)

**Done**
- Five new battle rooms that each ask one clear question (brute + swarmers, shield + swarmers, two shields). The harder ones only show up later in a floor.
- A new test plays 5 runs and checks they show at least 4 different enemy mixes (they show 2 without the new rooms).
- Novice win rate on Standard went from 35% to 41%, so no drop. 135 tests pass and the game builds.

**Next**
- Jay plays a few floors and says whether the mixes feel different. S1 change 2 (Perfect Counter chain) is in its own pull request.

## S1 change 2: Perfect Counter chain (2026-10-23)

**Done**
- Perfect Counters in a row give +25, +30, +35, then +40 Focus. A Hit ends the chain and a Block keeps it.
- The screen shows "PERFECT x2", "PERFECT x3"... with a brighter glow as the chain grows.
- New tests check the Focus steps, the Hit reset, the Block keeping the chain, and the Focus limit.
- The balance report now shows Strikes per fight room. They went from about 14 to about 16 per room (11–18% more; the limit was 20%).
- 137 tests pass and the game builds.

**Next**
- Jay tries a x3 chain on the preview and says whether it feels rewarding.

## S1 change 4: room twists (2026-10-23)

**Done**
- About 1 room in 4 now has a twist: Lantern Dark, Slippery Floor or Bell Room. Each one shows a banner, an icon and one Sensei line.
- New tests check how often twists come, that every warning still shows, that Dash goes farther on the slippery floor, and that the 3rd bell gives a bonus prize.
- 143 tests pass (1 skipped) and the game builds.

**Next**
- Jay plays a few runs on his phone and says whether the twists feel fun.

## K5: room twists follow-up (2026-10-23)

**Done**
- Main (with G1) is merged into the twists PR, and both work: room 1 never has a twist, so the guide stays calm.
- Slippery Floor no longer comes in the first 3 rooms of a floor. A new test checks it.
- The twist lines and the G1 nudge line are now the Content Designer's final text.
- 151 tests pass (1 skipped) and the game builds.

**Next**
- Jay plays a few runs on his phone.

## K6: twist banner fix and test link (2026-10-23)

**Done**
- The twist banner no longer covers the room name or the time goal. The banner sits at the top, and the room name and goal now show just below it. The small twist icon moved to the top right, under the timer.
- New test link: `?twist=lantern-dark`, `?twist=slippery-floor` or `?twist=bell-room` forces that twist in the next room that can have it. Slippery Floor still waits until room 4. A new test checks this.
- Checked with screenshots at 667x375, 844x390 and 932x430.
- 152 tests pass (1 skipped) and the game builds.

**Next**
- Jay opens each `?twist=` link on his phone and checks the banner is easy to read.

## K7: new art in the game (2026-10-24)

**Done**
- **Yellow belt Tower kit (Sunrise Garden).** Yellow belt students (belt tier 2) and above now see the new floor, walls, pillars, doors, chest and shrine in the Tower. White belts still see the Tier 1 look. Test link: `?tower=t2` (or `?tower=t1`). The new lantern, bamboo pot and basin decorations are packed but not placed yet.
- **Batch 8 icons.** All 28 icons show next to their names: on the "Choose an Insight" cards, on worn gear and bag items, and on the Technique Seals in the Abilities list. Each matches an existing id, so no content changed. Icons are kept at full size (128 px) so they stay sharp in menus.
- **Elite auras (art only).** The gold Swift and blue Guarding auras are packed for all 4 Tier 1 creatures and drawn back layer, creature, front layer, with nothing above the head. Elites don't exist in the game yet (S1 #3), so the auras only show with the test link `?aura=swift` or `?aura=guarding`, which puts that aura on every enemy and changes no rules.
- Checked with screenshots at 667x375 and 844x390.
- 152 tests pass (1 skipped) and the game builds.

**Next**
- S1 #3: elite rules (who becomes elite, Swift and Guarding effects), using these auras.
- Place the optional Sunrise Garden decorations in Tier 2 rooms.

## S1 #3: elites (2026-10-24)

**Done**
- **Elites from the 4th belt (green) up.** From room 3 on, a battle room has a 20% chance of an elite and a challenge room 35%. There can be 1 per room and 2 per floor. First the kind is rolled (Swift 60%, Guarding 40%). Then a random brute, swarmer or shield is picked from the whole room, later waves included. The boss and its summons are never picked.
- **Swift (gold aura):** 1.25x health, 1.25x speed, recovers faster. On Standard its wind-up is 0.8x (never under 10 ticks). Guided and Challenge keep the normal wind-up.
- **Guarding (blue aura):** only a brute or shield gets it. It has 1.25x health and protects the 2 closest enemies within 3 tiles, which take 0.67x damage. A blue line joins them. Perfect Counter and Strike-breaks-shield still work. There is no Guarding on Guided or on the first floor of a new belt; it becomes Swift instead.
- **Reward:** beating an elite gives +15 Focus (max 100) and a 50% chance of one extra decoration. No gear.
- All the numbers are in `content/elites/elites.json`.
- New 4th-belt test profile: `fixtures/4-green-belt.json`.
- Test link: `?elite=swift` or `?elite=guarding` puts that elite in the first fight room. It skips the normal rules.
- 171 tests pass (1 skipped) and the game builds.

**Next**
- Jay decides whether the typical player's win rate is OK: it drops from 100% to 93% at the 4th belt, more than the 5-point target.
- Tether art and a "snap" effect when a guard falls (now plain lines).
## K7-fix: QA fixes and new Insight icons (2026-10-24)

**Done**
- On a 667-wide phone, gear names and stats (worn and in the bag) and the Abilities rows now stay on one line. The text shrinks a little, then ends with "…" if it still doesn't fit. Narrow cards use a slightly smaller icon.
- When the Floor Keeper is up, Sensei's banner sits just under the boss bar and its name, so both can be read.
- Door labels never go under the top bar (health, Focus, "Room 1 of 8").
- The 9 new Insight icons from PR #56 are in the game. Each Insight card's border uses its icon's own colour.
- Removed a `node_modules` shortcut that K7 committed by mistake.
- Checked with screenshots at 667x375 and 844x390. 152 tests pass (1 skipped) and the game builds.

**Next**
- Jay checks the Gear and Abilities tabs on a small phone.

## K2: Street Smarts sample, "Separated in a store" (2026-10-24)

**Done**
- The Street Smarts scene from the approved script (PR #58, J11). The script is copied into `content/street-smarts/store-separated.json`, and the screen text is in `content/street-smarts/ui.json`. None of the words are in code.
- The rules package walks the script: Next, choices, gentle retries and stars (`packages/sim/src/streetSmarts.ts`). A choice that isn't the best one never shows danger. Sensei asks a question and the same choice comes back.
- Stars: the best answer on the first try earns 1 star each at "stay", "helper" and "offer", for 3 in all. Telling the worker what's wrong has to happen to go on, but it earns no star. The best score is saved. Street Smarts power stays at 0.
- The first time, the player picks Mom or Dad. The game remembers the pick, and the story says "{player}" and "Mom" or "Dad".
- The phone's built-in voice reads each line and its choices aloud. It's on by default for this 6–9 scenario, and the player can switch it off.
- How to open it: a "Street Smarts" button in the Home Dojo from the 2nd belt on, or the test link `?street=store-separated` at any belt.
- Choices are 2–4 buttons (CLAUDE.md). The helper question uses the trimmed 4-choice script (#79, wired in K2-trim).
- The picture is placeholder art for now: a drawn store aisle with a coloured circle for whoever is talking.
- 14 new tests. 185 tests pass (1 skipped), typecheck is clean and the game builds. Checked with screenshots at 667x375 and 844x390.

**Next**
- Street Smarts art (the store, the worker, Sensei, the reunion).
- Jay plays it on his phone with the sound on.

## K9: elites QA fixes (2026-10-24)
- The difficulty setting now reaches elites. The profile has a `difficulty` field, and `runDifficulty()` picks it (the `?difficulty=` test link wins, then the profile, then the default). The run and the room both use it, so a Guided player never meets a Guarding elite. A sim test walks 1,000 tier-4 Guided floors and finds none.
- No more ghost Guarding line on an empty floor: the tether is now hidden from the screen camera.
- The +15 Focus reward pops in bigger above the player and stays on screen about 1 second.
- The boss bar and name moved to the top strip, between the player's bars and the room label, so they no longer cover the Keeper.
- The testing screen says "four points in time" (it counts the profiles).
- The welcome card shows "35 techniques unlocked!", 4 examples and "…and 31 more" instead of a cramped 2-column list.
- Create screen: Eyes and Hairstyle show a row of dots (the chosen one gold) instead of "Eyes 3"; colour swatches have a light rim. Boy/Girl unchanged.
- 187 tests pass (1 skipped), typecheck clean, build passes. Screenshots at 667x375 and 844x390.

**Next**
- M7-P1 (the difficulty choice) only has to set `profile.difficulty`.

## M7-N1: named monsters, small version (2026-10-24)
- Three named monsters from the PR #47 spec: Old Thumper (brute), Zippy Zoom (swarmer) and Captain Clank (shield). Numbers and lines live in `content/named/named.json`; the sim reads them in `packages/sim/src/named.ts`.
- From the yellow belt (tier 2), after the first 3 runs, each Tower run has a 5% chance of one named monster. It shows up in a battle room from room 3 on, replacing one normal enemy of its type in that type's first wave. It has 1.5× Health and nothing else changes. That room gets no elite.
- On screen: a name plate under its feet for 3 s, then a small name tag above its head. Its tell from PR #60 plays during the windup: stamp dust (two beats, with a 2 px camera shake that is off when the phone asks for reduced motion), shield taps with a clank, or the dash trail. Art is the PR #53 pack, imported through approved.json.
- First meeting: Sensei greets it and the Monster Journal remembers it. First win: a cosmetic sticker for the Home Dojo wall. No counts, no buying.
- Home Dojo: a "Journal" button from the yellow belt opens the journal page (met cards show the name, fact and stamp; unmet cards say "Keep exploring!").
- Test link: `?named=old-thumper` (or `zippy-zoom`, `captain-clank`), optionally with `&room=`.
- Balance: over 20,000 tier-2 runs the roll hit 5.16% and a named monster actually appeared in 4.79% (a few rolls find no room with its type). Old Thumper 269, Captain Clank 330, Zippy Zoom 358. The 1,000-seed test sees 4.2%.
- 9 new tests. 196 tests pass (1 skipped), typecheck clean, build passes. Screenshots at 667x375 and 844x390.

**Next**
- Jay plays a yellow-belt run with `?named=` on his phone.
- Named monsters for later belts (the spec's bigger version).

## K10: K9 retest fixes (2026-10-24)
- From the K9 retest (PR #101). While a boss bar shows, the COMBO count (and its +% power line) moves under the player's bars on the left, clear of the boss bar and its name.
- Sensei's banner is placed every frame: under the boss bar when a boss is up, and pushed below any door label it would cover (e.g. HOME in the Keeper's room). This finishes the K7-fix and K9 banner work.
- The `?elite=guarding` test link now respects Guided: it gives a Swift elite instead.
- The store script's notes say "approved through J11, helper question trimmed to 4 choices (#79)" again, not the old DRAFT note.
- 197 tests pass (1 skipped), typecheck clean, build passes. Screenshots at 667x375 and 844x390.

### K10 follow-up (Manager review)
- Journal fact text is now 15px on screen (game body size) at 667x375 and 844x390: facts sit in notes beside the page. Screenshots: /workspace/k10-journal-667.png, /workspace/k10-journal-844.png.
- The Old Thumper fact no longer sits on the stamp art.
- `?named=` (and other test-link) runs no longer write the Monster Journal or give the sticker. New test in packages/sim/test/named.test.ts; checked in the browser too (journal stayed empty).
- 198 tests pass, 1 skipped; typecheck and build clean.

## K12: Q3 named-monster fixes (2026-10-24)
- From the Q3 QA report (drafts/qa/2026-10-24-q3-named-monsters.md).
- Sensei's banner wraps long lines and uses 20px text on screens under 720px wide, so the "freed" line fits at 667x375. The gold "Decoration: … Sticker" label moves under the banner whenever it would sit on it, every frame.
- `?named=X` without `&room=` always gives X: from room 3, test runs pick battle (or challenge) rooms that have X's type, and X can be in a challenge room on a test run only. Checked on 200 seeds for each monster.
- Equal mix: a rolled named monster no longer swaps to "another monster whose type is in the room". It waits for the first battle room from room 3 that has its type. Over 6,000 floors each monster is about 1/3. The overall rate at tier 2 drops a little (3.9% on the 1,000-seed test).
- The first named monster a student ever meets also gets Sensei's journal intro ("You met a named monster! I've started your Monster Journal.") before its greeting.
- Name plates move above the head if another creature or the player is under its feet. Near the top of the screen (under the HUD), the head tag moves under the feet. Both hide once it's beaten.
- Reduced motion: a "Reduced motion: On/Off" switch on the Title screen (bottom right). It saves on this device and starts On if the phone asks for reduced motion. When on, it turns off screen shake (hits and the stamp), named sparkles, the dash trail, the white hit flash, screen flashes, the golden "set free" flash and stars, the Dojo sparkles and the Title pulse. Text is in content/settings/motion.json.
- Character creator: dark swatches get a thicker, solid light rim (A7).
- 200 tests pass (1 skipped), typecheck and build clean. Screenshots: /workspace/k12-{667,844}-{title-motion-on,title-motion-off,swatches,intro-plate,freed}.png.
- **2026-10-24 (K12, #119):** named monsters are rarer: chancePerRun 0.0333, about 1 in 30 eligible runs, measured at 2.8%. The frequency test band is now 0.02–0.045.
- **2026-10-24 (K12, #119):** main merged in (#111). Bopper art imported as `enemy-bopper`, viewable with `?skin=bopper`. Screenshots: /workspace/k12-{667,844}-bopper-2.png.

## K11 / M7-P1: Guided by default for young and new players (2026-10-24)
- A new profile (no runs yet) starts on **Guided** if the student's age band tops out at 9 or under, or they're a white belt with 0 sign-offs. Everyone else starts on **Standard** (the default). The rules are in `content/settings/difficulty.json`.
- `profile.difficulty` now always gets a real value. It is set the first time the Home Dojo opens or a Tower run starts (`settleDifficulty`). It is never changed again after the player picks one: `difficultyChosenByPlayer` is saved when they do.
- New **Settings** button in the Home Dojo. It opens the difficulty choice screen: Guided / **Steady** (the kid-facing name for Standard) / Challenge.
- While a player is on an automatic Guided, the Home Dojo shows "You're on Guided. Change anytime in Settings."
- `TrainingState` now has `ageBand` from the feed.
- New tests in `packages/sim/test/difficulty.test.ts`. In the browser: the new white belt starts on Guided; tapping Steady sticks after a reload; the green belt starts on Standard. 204 tests pass, 1 skipped.

## K11 / M7-P9 — Play-time limit (grown-up setting)

- Settings → "For grown-ups" (press and hold 2 s) → Play-time limit: Off / 15 / 30 / 45 / 60 min. Default Off. Saved as `profile.playLimitMinutes`.
- When time is up, Sensei says "Nice work! Let's finish this room, then rest." The current room plays out; at the door the run ends as `rested` with a "Great training today!" card, and everything found is kept (normal finishRun). No timer or countdown is shown to the child.
- A session is time played with no break of 30+ min (content/settings/play-time.json `sessionBreakMinutes`); the clock is in localStorage `dojo-ascent-play-clock` and counts time in the dojo and the tower.
- Test link: `?playlimit=N` overrides the setting with N minutes.
- Tests: run.test.ts "play-time limit (M7-P9)". Screenshots: k11-p9-{667,844}-{wrapup,rest,home,settings,playlimit}.png.

## K11 / M7-P11 — Fix open notes

I checked every "Next" and "Not done / known limits" note. Only one is a bug: **a run in progress isn't saved if the app is closed.** The rest are playtests for Jay, later milestones, art, or open decisions.

- **Fixed:** the Tower run is saved to localStorage (`dojo-ascent-run-in-progress`) at the start of every room. It's cleared as soon as the run ends and is banked.
- **Next time the Home Dojo opens** (after the bow and welcome cards), a card says "Your climb is waiting! Room X of Y." **Keep climbing** restarts that room with the same insights, health, loot and floor. **Rest for now** banks the run like a play-time rest, so nothing found is lost.
- A save from a room that no longer exists in the content, or a broken save, is dropped quietly.
- **Limit:** you replay the room you were in. Anything picked up in that room before the app closed isn't kept, because the save is taken at the room's start.
- **Tests:** `packages/sim/test/runSave.test.ts`. Screenshots: `k11-p11-{667,844}-{resume,resumed,rested}.png`.

- **2026-10-24 (K11 update, #108):** P1 reworked per Manager + Learning Designer: everyone starts on Standard, kind Guided offer after 2 losses on one floor (max once a day, never automatic), one-time home line, "The usual pace", 6-9 fixture. Screens: /workspace/k11-p1-{667,844}-{home-line,home-again,settings,offer,after-offer}.png.

- **2026-10-24 (K11 update, #110):** P9 reworked: daily play time (resets at local midnight), math-question grown-up gate, Tower door rests when time is up. Merged origin/main and the updated #108. Screens: /workspace/k11-p9-{667,844}-{wrapup,rest,home,door-resting,settings,gate,playlimit}.png.

- **2026-10-24 (K11 update, #113):** merged origin/main and the updated #110 (which has #108). `bankRun` now also records the floor result for the Guided offer. The Manager accepted losing a room's pickups on resume (decisions.md). Screens re-taken: /workspace/k11-p11-{667,844}-{resume,resumed,rested}.png.
- **2026-10-24 (C9 wording, #108):** Content Designer wording (PR #115) applied to content/settings/difficulty.json. The Guided offer now uses the #114 wording ("Want more time to COUNTER?", "Try it" / "No thanks"), which settles the Guided/Steady question. The ✓ on the picked difficulty is confirmed. Menu buttons are in normal case; only fight buttons are in caps.
- **2026-10-24 (C9 wording, #110):** merged P1's C9 update. play-time.json wrap-up, rest and help lines follow C9. The rest card shows all 3 lines.
- **2026-10-24 (C9 wording, #113):** merged P9's C9 update; run-resume line per C9.

## K12b (2026-10-24)
- Merged origin/main. Reduced motion now in Settings. Bopper added as data-driven enemy, Yellow belt+, with disarmed push. Tests 218 passed / 1 skipped; typecheck + build clean. Screenshots k12b-*.png.

## Decor Tier 1 import (2026-10-24)
- 27 Tier 1 decorations imported and drawn in the dojo (tinted pieces use belt colour / tan on White). mustTouchWall rule + test. Testing screen has "Try the new decorations". Tests 220 passed / 1 skipped; typecheck + build clean. Screenshots /workspace/decor1-{667,844}-{white,yellow}-{left,right}.png. Next: earning PR.

## Decor earning (2026-10-24)
- New `packages/sim/src/earning.ts`: class pieces at the dojo (welcome piece, then every 2/3 classes), Journal trophies, keeper statues, folding screen. Surprise pool (tower + random) at S7 rates with 3-copy cap and colour roll. Pieces remember their drop belt. Test runs award nothing (bankRun leak fixed). C11 names. Tests 239 passed / 1 skipped (key rules checked to fail when removed); typecheck + build clean. Screenshots /workspace/earn-{667,844}-{card0,card1,dojo-left,dojo-right}.png.

## Journal kinds (2026-10-24)
- The Monster Journal now has pages for the monster kinds, with ‹ › page-turn buttons. Tests 240 passed / 1 skipped; typecheck and build pass. Screenshots: /workspace/jkinds-{667,844}-p{0,1,2}.png.
- Merged main (#134). Met cards now show the plain enemy name (`shortName` in enemy content). Tests 240 passed / 1 skipped; typecheck and build pass. Screenshots: /workspace/jkinds2-{667,844}-p{1,2}.png. A8 silhouettes for Floor Keeper and Bopper are pending.

## Rest refresh (2026-10-24)
- Fixed: pieces banked by "Rest for now" in the dojo now show at once. Tests 239 passed / 1 skipped; typecheck and build pass. Screenshots: /workspace/rest-{before,after}-{667,844}-storage.png (before: 1 stored, after: 4).

## K14 Journal silhouettes + Form idles (2026-10-24)
- A8 (#136) silhouettes imported into the named-monster pack. Unmet Journal cards for Floor Keeper and Bopper now show journal-silhouette-keeper / journal-silhouette-padded instead of '?' (each trophy names its `silhouette` in decorations.json).
- A2 (#121) stance idles merged into every player-a/b rig (Rooted = option A). Each Form idles in its own stance; the Beginner's Stance keeps the guard idle. Tests 242 passed / 1 skipped; typecheck and build pass. Screenshots: /workspace/k14-{667,844}-journal-keeper-bopper.png, /workspace/k14-{667,844}-idle-{beginners-stance,rooted-form,flowing-form}[-zoom].png, /workspace/k14-{667,844}-idles-strip.png.
## M7-P2 tutorial floor (2026-10-24)
- Brand-new profiles go from Create straight into a 3-room tutorial floor: bow, walk to the glowing spot, guided Brute Counter, automatic Insight, a chest (always Uncommon or better), then an easy Floor Keeper where Strike is taught when Focus fills. Can't lose (health floor of 1).
- Timed browser check: first Perfect Counter about 40 s after "Tap to start" at both 667 and 844 wide (including 15 s idling on Create). Sim: under 60 s over 20 seeds.
- Tests 250 passed / 1 skipped; typecheck and build pass. Screenshots /workspace/p2-{667,844}-*.png.
- Follow-up: the combo HUD is hidden until the guided Counter, and the tutorial Brute starts low so the Sensei banner no longer covers it.

## K16 Kid-facing rarity names (2026-10-24)
- C7 names (PR #92) now shown everywhere a rarity appears: Everyday, Special, Rare, Epic, Legendary. Names live in `content/loot/gear.json` (`rarityNames`), checked at load; the `RARITY_NAME` strings in theme.ts are gone. Internal ids unchanged. Screens: Training Board last run, Gear details, in-run loot popup. Tests 253 passed / 1 skipped; typecheck and build pass. Screenshots: /workspace/k16-{667,844}-{home-run,home-gear,loot}.png.

## K17 / M7-P5 Sensei's Lessons and the Lesson Scroll (2026-10-24)
- New lessons now come one per session (a calendar day with a run) and one per room; Perfect, Block and Step-out ignore the session limit. Each lesson has a triggerKey fired from play (Dash, Insights, Decorating, Perfect, Block, Step-out).
- Sensei's Scroll in the Home Dojo lists every lesson seen (not the fading follow-ups or the welcome line); tap to replay, plus "Replay the tutorial floor".
- Tests 261 passed / 1 skipped (new packages/sim/test/lessons.test.ts: two sessions in a row give one new lesson each, never two; every seen lesson is on the Scroll and replays). Typecheck and build pass. Screenshots /workspace/k17-{667,844}-{dojo,scroll,replay,replay2}.png.

## K18 / M7-P4 Unlock cascade on the first return home (2026-10-24)
- First return home: Sensei's welcome line, then "You've already earned these in the dojo.", then each sign-off in the order earned, then each stripe. A brand-new white belt sees the Beginner's Stance and what the first sign-off unlocks. Nothing plays twice.
- New packages/sim/test/cascade.test.ts runs over all 5 fake profiles. Screenshots /workspace/k18-{667,844}-*.png.

## K20 / M7-P10 Three next goals (2026-10-24)
- After a run, Home shows "Your next goals" once a day: one in the Tower, one to collect, one in the real dojo (e.g. "Get Self-Defense #2 signed off to unlock Technique Seal: Escape Step."). Shows after the celebrations; tap to close.
- New `packages/sim/src/goals.ts`. Tests 272 passed / 1 skipped (new packages/sim/test/goals.test.ts: all 5 fixtures get exactly 3 goals and the real-world one names the Path's next technique; no-next-technique line; once per day survives save/load). Typecheck and build pass. Screenshots /workspace/k20-{667,844}-{p2-1..3,p4-1..3,p4-sameday}.png.

## K19 / M7-P7 Gradual unlock schedule and Welcome Week (2026-10-24)
- Existing students (any sign-off, or a belt above white) get every earned ability on day 1, and meet the dojo's systems one per day (Street Smarts, Journal, Scroll) through a short Sensei card. This shares the one-new-thing-a-day budget with Sensei's Lessons. New students are unchanged.
- The testing screen's "+1 day away" now moves the session day forward too (a dev-only day offset).
- New `packages/sim/src/unlocks.ts` and `content/settings/unlock-schedule.json`. Tests: 271 passed / 1 skipped (new unlocks.test.ts covers the fixtures, the yellow belt day by day, gaps, the shared budget, old saves and kind wording). Typecheck and build pass. Screenshots: /workspace/k19-{667,844}-{day1..3-sensei,day1..4-dojo,testing}.png.

## K22 / M7-P13 Learning Designer fixes (2026-10-24)
- The goals card now starts at session 2. In session 1 the first return home shows only the welcome line and the cascade. Kid text fixes: "glowing COUNTER" (no colour-only pointer), "until you go home", fight-button capitals (COUNTER/STRIKE/DASH), "Show Sensei {X} in class", and "You're ready for your next belt test!". Every change is listed in decisions.md.
- Tests 285 passed / 1 skipped (new goals test: session 1 never shows the card; session 2 does, once). Typecheck and build pass. Screenshots at 667×375: /workspace/k22-*.png.

## K22b Locked-card wording and wrapping Abilities cards (2026-10-24)
- Locked ability cards say "Show Sensei {X} in class to unlock" (same template as the goals card). Abilities descriptions wrap instead of being cut off. Tests 285 passed / 1 skipped; typecheck and build pass. Screenshots /workspace/k22b-{667,844}-abilities*.png.

## K23 / M7-P12 playtest fixes (2026-10-24)
- First floor ends with a simple card (grade, one reward, Continue); Sensei comes after. Chest icon replaces '$'. Title/Create/Guided/Street Smarts lines are one short sentence each, in content data (new content/settings/screens.json). Room-clear health number dropped. Sensei banner keeps off doors at 667. Combo clears when the fight ends. Named monster plate and freed line checked by hand. Every change is listed in decisions.md.
- Tests 285 passed / 1 skipped; typecheck and build pass. Screenshots /workspace/k23-*.png at 667 and 844.

## K23b Banner layout fixes (2026-10-24)
- Sensei's banner now keeps off the floor chest and the "Ouch! The run is over" message, as well as doors (one list of boxes in placeSensei). K23's four lines are approved.
- Screenshots /workspace/k23b-*.png at 667 and 844.

## S3-P1 Kata cards + Keon spelling (2026-10-24)
- "Keon" replaces "Key On" everywhere students see it (Jay's call via the Manager). Ids unchanged, so saves load as before.
- Earned katas get a card on the Abilities tab: name, step count and direction arrows (no arrow where the direction is still open). Data in content/katas/. New test file katas.test.ts (4 tests). Screenshots /workspace/s3p1-*.png at 667 and 844.
## K23c Ability pop-up placement (2026-10-24)
- The Insight name pop-up after room 1 no longer covers the treasure door, Sensei's banner or the "Room clear!" line (same protected boxes as the banner). Screenshots /workspace/k23b-c-*.png at 667 and 844.

## M7-P8 Music and Sound controls (2026-10-24)
- Music player (apps/client/src/audio/Music.ts) and the screen-to-track map (content/settings/audio.json). It fades between tracks, starts after the first touch, pauses in the background and stays silent if a file is missing.
- Music and Sound − / + controls (0–5) in Settings, saved as dojo.musicVol / dojo.sfxVol. Sfx no longer uses a fixed 0.5.
- Checked in the preview: with the files missing, nothing breaks and there are no page errors. With stand-in tones at the expected paths, the Dojo plays the temple loop and the Tower switches to the road loop. Volumes survive a reload. Screenshots: /workspace/m7p8-{667,844}-settings.png.
- Music added in assets/audio/music/: mountain-temple-loop.ogg (The Great Hall I, 2.96 MB), long-road-loop.ogg (The Grass Road I, 4.42 MB) and both WAFU licence texts. Not re-encoded. Downloaded by the Programmer through the box browser from WAFU's free itch.io pages.
- Checked in the preview with the real files: Dojo, Home and Street Smarts play the temple loop (132.5 s) and the Tower plays the road loop (201.3 s), with no page errors. The build's dist/audio is 7.1 MB.

## K24a Tutorial tips wait for the player
- Tutorial tips come from content/tutorial/tutorial-floor.json (moved from drafts/). Each waits for Got it, then for the player to try the move. No timers.
- See-through tip box (65%) with outlined text, kept off the action.
- New waves: 3 Swarmers plus a Brute, a small Swarmer group, Swarmers from two sides. DASH pulses on the dash tip.
- Session 2: lesson-dash is a short reminder.
- Sim: enemyHold/waveHold/releaseWave plus the tutorial flow API, with 7 new tests (step flow, health floor at 1).

- K24c: tower view 6.75 tiles tall; game draws at full retina sharpness (DPR camera zoom + view() helper). Screens: /workspace/qa/k24c/ (sharp-844.png is before/after).
- K24b: wind-up "!" + fill ring before enemy attacks; COUNTER flashes/rings gold in the counter window; Reduced motion respected. Screens: /workspace/qa/k24b/.

## S3-P1b Kata cards
- Bigger drawn kata arrows (same height as the step numbers) and a Kata group at the top of Abilities. Screens: /workspace/qa/s3p1b/final/.

## R-BAL-9c Live enemy numbers
- Swarmer, Shield, Brute and Floor-keeper set to the #188 numbers; all in band on Standard and Challenge (drafts/planning/r-bal-9c-check.py). D1–D5 logged as Jay's calls.

## R-BAL-4 Bad-luck counter test
- New test locks `guaranteedRareOnRun` at 5 or lower. Checked it fails when set to 6.
## R-BAL-5 XP step weights (k+11)
- Done: progression.ts uses weights step+11. Matches balance-sim.py section 3; no step goes over 10 runs.
## K25 Slower tempo and calmer shake
- Game runs about 12% slower (one `TEMPO.speed` value); wind-ups and counter windows are longer in real time, never shorter.
- No screen shake on the player's own attacks. The being-hit shake only happens at Brown belt and up or on Challenge, at 65% strength, and never with Reduced motion.
- New tests: packages/sim/test/k25-tempo-shake.test.ts (6). Preview playthroughs at 667 and 844: /workspace/qa/k25/.

## K25b Block never shakes
- Done: Block gives 0 shake; being hit is unchanged. Test added.

## R-BAL-9b Per-tier gear caps
- Done: 10-tier GEAR_CAPS, white cut, Jade capped. Test: r-bal-9b-gear-caps.test.ts.

## R-BAL-12 Training powers combat
- Done: training stats, stripesByBelt migration (never lowers), per-belt enemy scale. UI words (12d) are still open.
- Enemy scale retuned (Manager option B): live enemies are in the #188 bands at all 10 belts for all three model students; Bopper base is now 66/11. Test: r-bal-12-bands.test.ts.

## K28 K25 feel fixes (QA B1–B4)
- Done: the wind-up sound and the "two attacks at once" warning timer use real time (realMsPerTick). Challenge timers are 60 real seconds. The shake rule checks belt rank (tier 8 = Brown and up), not the id 'brown'. Named-monster wind-up shakes (Brute stamp) follow the same rule. Test: k28-real-time-rank.test.ts.
## K27 — tutorial fixes from Q5 (2026-10-24)
**Done**
- Q5 B1–B6 fixed: boss "!" clear of the boss bar, boss tip closes on Got it and keeps off the boss; chest tip only in the vault; tip box keeps off HOME, the hero and STRIKE; COUNTER is never dimmed with a gold ring; new closing line (Manager's call).
- Checked at 667x375 and 844x390 with Reduced motion on and off (headless browser, full tutorial run).
**Next**
- Tester re-checks Q5.
- Retest fix (Manager's call after the K27 retest): the boss "!" is drawn at full strength (opaque disc, solid colors) above the boss, or beside it when the boss bar leaves no room above, and never over a door label or the boss bar. Tutorial tips avoid the cue where it actually sits.

## K29 — end-of-run clock in real seconds (2026-10-25)
**Done**
- Room-clear line, Last run time and Fastest floor show real seconds (`realClock`, same conversion as the Challenge timer). Par times and grades stay in game time.
- Test: packages/sim/test/k29-real-clock.test.ts.
**Next**
- None; the shake rank mapping for other dojos is noted in decisions.md.

## K30 — HOME label clear of the boss (2026-10-25)
**Done**
- Door labels slide aside when they would overlap the boss's head, health bar or name (`keepLabelOffBoss`).
- Checked at 667x375 and 844x390 with Reduced motion off and on (/workspace/k30-shots/).
**Next**
- Tester re-check of the boss room.

## K31 — boss name and small bar never touch (2026-10-25)

- Added `bossTagLayout` + `BOSS_TAG` in sim, wired in GameScene (`placeBossTag`), cue avoids the pair. Test: packages/sim/test/k31-boss-tag.test.ts. Shots in /workspace/k31-shots/ (`*-top-*` frames teleport the boss to the top wall).

## K31 QA fixes (2026-10-25)

- One x for the name + bar pair (edge clamp, HOME slide together); below spot avoids COMBO and "+N% power". Re-ran the Tester's /workspace/qa/k31/run/tag.mjs against this build.
- 2026-10-25: K31 last fix: '!' cue no longer falls back onto the sliding name + bar; 8 px padding removed. tag.mjs 0 bad spots at 667 (RM off/on) and 844 (RM off/on).

## K32 gear icons (2026-10-25)

- Imported the 15 #212 gear icons to assets/art/gear-drop/ and wired them into the Gear screen, results, first-floor card and loot note. Test: packages/sim/test/gear-icons.test.ts (every GEAR_SLOTS x RARITIES has a file; checked that it fails when one is missing). Shots and overlap/clip reports in /workspace/k32-shots/ (667x375 and 844x390, reduced motion off/on).


## R-BAL-12d Gain words after real training
- Sign-off card, multi sign-off list and Character Stripe screen now show what real training gave, in green/gold: "You got stronger! +1 Power, +4 Health", "You got tougher! +7 Guard". Gains only, no nag, no streaks, nothing about what's missing.
- Words in content/settings/training-gains.json (for Jay's review). Sim helpers signOffGain / stripeGain / gainText use each piece's own belt. New test r-bal-12d-gain-words.test.ts (4). Screens at 667 and 844: /workspace/qa/r-bal-12d/.
- Delivery Note: depends on #208 (R-BAL-12); PR base is bot-code/R-BAL-12.

## R-BAL-12e disarmedPower scaled
- Done (stacked on #208).


## K26 Sign-off list columns never collide
- Several-sign-offs screen: each column now has a fixed width and long names wrap inside it, so no name runs into the other column. If the list is too tall it steps 14 → 13 → 12 px (no smaller); if it still doesn't fit it shows what fits plus "…and N more! See them all on the Board."
- Checked by script at 667×375 and 844×390 with the yellow (13) and green (24) profiles, which include the longest real names ("Self-Defense #7: Technique Seal: Create Distance", "#10 … Follow Through"): zero overlapping boxes, nothing off-screen. Screens: /workspace/qa/k26/.
- Delivery Note: same layout as #213, so cut from bot-code/R-BAL-12d and based on it (depends on #213 → #208).

## P-MENU-a shared button + motion tokens
- Training Board buttons now use one shared rounded button: press down (0.96, brighter, soft tap), spring back, act on finger-up, cancel on slide-off, 44 x 44 tap area at least.
- Blessing glow is a slow breath (2400 ms, alpha 0.25 to 0.15, no scale), still with Reduced motion on.
- Vitest checks the 44 x 44 rule for every HomeScene button. Screenshots at 667x375 and 844x390, Reduced motion off and on: no tap-area, button or label overlaps.
- P-MENU-a QA follow-up: the Blessing glow alpha you see now really breathes 0.25 to 0.15. The summary card's Continue is the shared 44-tall button. Checked at 667x375 and 844x390.

## B-WRAP Capacitor 8 wrap
- apps/client now has capacitor.config.ts (PLACEHOLDER app id `com.placeholder.dojoascent`, "Dojo Ascent"), plus the generated android/ and ios/ projects. Landscape lock, full screen, and the game loop, music and sound effects pause in the background.
- To make a debug APK: in apps/client, run `npm run build`, then `npx cap sync android`, then `cd android && ./gradlew assembleDebug`. This needs Node 22+, JDK 21 and the Android SDK.
- Vitest, typecheck and the web build pass. Web screenshots at 667x375 and 844x390, Reduced motion off and on, show no regressions.

## node-22
- The repo now asks for Node 22+ (`engines`, `.nvmrc`), the same as Capacitor 8. No CI workflows exist yet. Typecheck, Vitest and the web build pass on Node 22.23.4.

## B-BELT grown-up belt entry
- A grown-up can set the real belt and stripes: For grown-ups, answer the sum, then Belt & stripes. "Yellow, 2 stripes" shows Yellow with 2 stripes and unlocks the White items, and the next visit plays the promotion ceremony. It stays after a restart and can only go up.
- Vitest covers entry, saving and loading, and never lowering (8 tests). Screenshots at 667x375 and 844x390, Reduced motion off and on: no text overlaps on either screen. The entry lasts through a reload, and a lower pick is ignored.

## R-BAL-14b
- Charm amounts wired: Kind Stone multiplies low-health Focus by 1 + amount (Rally stays x2), Great Lamp and Feather tested, and check-c7 passes again.

## P-MENU-b
- The Training Board is split into a shell (background, left column, panel frame), a tab bar and a panel. Tab, page, gear-pick, Wear and Let go taps redraw only the panel. The tab underline slides in 180 ms and the panel slides in: 12 pt for a tab, 24 pt for a page. With Reduced motion on there is no slide, just a 120 ms fade. A gear pick stays instant. Code was only moved, nothing restyled.
## B-SAFE kid-safety items
- Outside links go through the grown-up gate (`openOutsideLink`). There are no outside links yet; a Vitest scan blocks any other way to open one.
- Grown-ups get an "Erase progress" button on the play-time screen, behind the gate, with an Erase / Keep confirm. Erase removes every saved key and restarts fresh.
- First launch shows a "Saved on this phone" note (privacy-page wording from #240) until it's tapped.
- `npm run build:beta` makes a beta build with every URL test flag, the dev day offset and the hidden testing screens off. I checked this on the built files: in the normal build `?street=` opens Street Smarts; in the beta build it's ignored.
- 7 new Vitest tests (`packages/sim/test/b-safe.test.ts`). Screenshots at 667x375 and 844x390, Reduced motion off and on.
## fix-celebrate-rm
- With Reduced motion on, the Celebrations rays stay still and no confetti shows. The Congratulations card says "practiced" for techniques counted from an earlier rank (legacy) and keeps "signed off" for real sign-offs.
## P-MENU-c
- Training Board left column tidied per plan §3a: one 44 pt header row (◀ Dojo 96x44), a 64 pt character block, Level + cap on one line with a 10 pt bar, ENTER 52 and Practice room 44, rounded Path card. The XP bar fills over 400 ms after a run (instant with Reduced motion on).
- Grown-up gate, play-time (choices, Belt & stripes, Done, Erase progress), wipe confirm, belt entry (chips and Back/Save) and CreateScene now use the shared rounded `button()`.
- New Vitest file `packages/sim/test/p-menu-c-buttons.test.ts`: no square buttons left in those screens, every button ≥44 pt, tap zones above dim layers, XP fill. Screenshots at 667x375 and 844x390, Reduced motion off and on, no text overlaps, nothing offscreen.
## fix-celebrate-rm
- With Reduced motion on, the Celebrations rays stay still and no confetti shows. The Congratulations card says "practiced" for techniques counted from an earlier rank (legacy) and keeps "signed off" for real sign-offs.

## practiced-cards
- The full-screen sign-off cards (and the welcome cascade on the first trip home) say "practiced" for techniques counted from an earlier rank, and keep "signed off" with who signed it for real sign-offs.

- P-MENU-d: Gear tab rebuilt. 56 pt button() cards with ▲▼= marks, a fixed grid, a slide-up detail sheet (Wear / Let go with a confirm), page dots, a Wear pop, an empty-bag icon and a mixed sign-off ✓. Seeded 33-item screenshots at 667/844/932 with Reduced motion on and off.
- P-MENU-e: the Dojo's lesson card, Sensei's Scroll, Settings (difficulty cards, Reduced motion, For grown-ups), the resume offer and the Dojo's top buttons use the shared rounded button() at 44 pt; the Gate READY chip pops once; CreateScene buttons are 44 tall. Screenshots at 667/844/932 with Reduced motion on and off.
- B-GEAR-BUG: worn-slot cards are tappable and open the detail sheet with Take off, so worn gear can be removed or swapped. Touch-tap proof (equip A, swap to B, take off, let go) at 844x390 and 932x430.
- B-LASTRUN: Last run panel stacks by measured height; no overlaps or clipping at 844x390, 932x430 and 667x375 (bounding-box check, Reduced motion on and off); Vitest layout test.
- P-MENU-f: Gate locks radius 22 (min 18) with 12 pt labels on at most 2 lines; heading 22; sundial and Seal on two equal 96-tall cards pinned to the panel bottom with a 28 radius circle; the lit Seal gets a soft gold ring, and its first light pops once with a soft code-made bell (once per Seal, saved in sealsSeen; old saves migrate silently). Screenshots at 667/844/932 with Reduced motion on and off.
- B-POLISH-1: empty-bag hint hidden behind an open worn-item sheet; Last run says "N items in your Gear" when no item row fits. Vitest for both; screenshots at 667x375, 844x390, 932x430 with Reduced motion on and off.
- P-MENU2-a: warm-wood mood frame (code-drawn) on the Training Board panel; Abilities gets a Trophy Case | Fighting Style switch (2 x button(), 44 tall, at most 120 wide); Fighting Style is a placeholder card; BOARD cubby/slot/tile/ribbon tokens; Vitest. Screenshots at 667x375, 844x390, 932x430 with Reduced motion on and off, overlap/clipping/tap-size checked.
- 2026-10-25 P-MENU2-b: Trophy Case (ribbon, shelves, cubbies, page dots, detail sheet). Wording in content/abilities/trophy-case.json; test p-menu2-b-trophy-case.

## P-MENU2-c — Trophy Case unlock moment (2026-10-25)

**Done**
- A newly earned cubby plays a paper-to-wood sweep, a small pop and the Seal bell, once per unlock (saved in `trophiesSeen`). Reduced motion: a plain fade plus the bell.
- Old saves load fine and never replay past unlocks. Vitest covers once-only, paging, save/load and old saves.
- Screenshots at 667, 844 and 932 wide, Reduced motion on and off.

**Next**
- P-MENU2-d (loadout). Polish later: a few px of side padding on cubby labels at 844 ('Self-Defense #1' and '#3' run edge to edge).
## P-MENU2-d — Fighting Style data (2026-10-25)

**Done**
- Profile `loadout` (starting Form + Virtue), read safely from old saves. The fight setup (`characterSetup`) uses it; with no loadout it gives exactly today's setup.
- Golden test of today's default play (captured from main before the change), plus tests for a chosen Stance, a chosen Virtue, old saves and unearned picks.

**Next**
- P-MENU2-e: the Fighting Style screen, where students make these picks.
## P-MENU2-e — Fighting Style screen (2026-10-25)

**Done**
- The Fighting Style tab: Stance and Virtue slot cards, a tray to tap to equip, a preview in plain words, and the "Always with you" row. Not-yet picks open a "Ask Sensei" sheet.
- Picks save to the loadout and survive a restart. With no pick, today's default play is unchanged (the golden test still passes).
- Screenshots at 667, 844 and 932 wide, Reduced motion on and off.

**Next**
- Read-aloud (after beta). Real art from #265 when it is approved. A long preview title (e.g. "Beginner's Stance" at 667) shows "…".

## B-POLISH-2 — Trophy Case polish (2026-10-25)
- Unlock pop now scales 1 → 1.06 → 1 (no snap to 0.9 after the sweep). Reduced motion: fade only.
- Detail sheet description allows 3 lines; Basic Form 1 at 667 shows its full text ending '15% slower.'
- Cubby labels keep 8 px side padding: a too-wide hyphenated label breaks after the hyphen, labels allow 3 lines at 12 px and the icon shrinks to fit, so "Learn this at the dojo" shows in full.
- Removed unused COMBAT.rootedFormBonusTicks; tests read the Rooted bonus from content (golden unchanged).
- Vitest b-polish-2.test.ts covers the pop keyframes, the line cap and the padding. Screenshots at 667, 844 and 932, Reduced motion on and off.

**Next**
- P-MENU2-e, once #270 is in.

- B-POLISH-2 (2nd Tester fix + #272 merge): the stroke-aware cubby padding, full-size icons with 3-line labels fitting inside the stroke, and the Fighting Style polish (hint, 2-line title, locked names, placeholder perk icon, re-tap no-op). Vitest 645 passed, 1 skipped; typecheck and build clean.
- B-POLISH-2: Fighting Style tray labels now use the cubby padding and wrap rules (2 tiles at 667). Smallest tray gap is 8.0 px. Vitest 646 passed, 1 skipped.

## P-MENU2-g — Last run "Scroll of the Climb" (2026-10-25)

**Done**
- New Last run screen: paper scroll, banner in kind words, room chips, 4–5 stat tiles that count up once per run, XP fill toward the next level, Found strip (every tile opens its sheet), "Always with you", "New for you" (only when there is one) and a big Again! that starts a climb. Bests is a sheet of personal bests only.
- `ui/lastRun.ts` (model + layout) and `content/settings/last-run.json` (words). No sim changes.
- Vitest `p-menu2-g-lastrun.test.ts`: count-up once (and never with Reduced motion), every found item reachable and tappable across pages, layout fits with taps ≥ 44 at 667/844/932, no text under 12, "New for you" only when earned and unseen, kind words. `b-lastrun-layout.test.ts` updated for the new layout.
- Screenshots at 667, 844 and 932, Reduced motion on and off: first open (counting), new trophy, reopen, Bests sheet, found item sheets, 24 found items (2 pages), nothing found.

**Next**
- Manager: confirm "New for you" = the newest unseen Trophy Case cubby (runs don't earn techniques), or switch it to this run's dojo pieces.
## P-MENU2-f — Gear polish (2026-10-25)
**Done**
- The Gear screen now has a paper doll on the left with one ring per slot (hands, gi, charm) showing what's worn. Tapping a ring, or the matching filter button, shows only that slot. Tapping it again shows everything.
- The bag is a grid of tiles with as many columns as fit, never fewer than 3 (3, 4 and 5 at 667, 844 and 932). Each tile shows its rarity word (from content) under the icon at 12 px. It pages with ◀ ▶ and dots like the Trophy Case. The grid never moves on pick, wear or filter: worn items stay in place with a gold ✓.
- The sheet shows ↑/↓ per stat in calm colours (no red) and plain words. The numbers sit behind Details. Wear is 52 tall.
- Wearing flies the item to its ring with a small pop and a glow on the doll. With Reduced motion on, it's a plain swap. The save works as before.
- Fighting Style: when the tray pages (1 tile per page at 667), page dots now show under it, with no numbers.
- The art is placeholder drawn in code. No #265 art is used. The words are in content/loot/gear-board.json.
- **#273 Tester fixes (2026-10-25):** every rarity word, Legendary included, now has 8 px clear each side inside the 2 px border (tiles 84 wide). Manager: at 667 the bag is 2 columns with ◀ ▶ paging so the student figure stays; 844 and 932 keep 4 and 5. The sheet is 172 tall: long names wrap to 2 lines, the compare line wraps, and Details moved to the button row, 8 px from Let go (all 52 tall). The Vitest test checks Legendary padding at all 3 widths.
**Next**
- Swap in the real art once Jay OKs #265.
## B-T3 — tier 3 Ember Kitchens, Orange belt (2026-10-25)

**Done**
- 8 Ember rooms, 6 Orange enemies and the Hearth Cook Guardian (3 phases), with tier 3 art and client wiring.
- Supper Rush Challenge 90 s from PR #275 (pending Jay).
- Guardian sim check: Orange typical, 30 seeds, Standard and Challenge, reaches and beats the Guardian. Vitest 801 passed, 1 skipped; typecheck and build clean.
- Screenshots of every room and the Guardian (3 phases) at 667, 844 and 932, Reduced motion on and off.

**Next**
- Rolling pin: replace the round danger area with the real lane shape.
- Guardian may be too easy: probes at 40 seeds beat it every time, taking about 4–18% damage in about 9–12 s.
- Re-check Supper Rush against #275 once Jay decides.
## R-STANCE-a — Forms are now Stances (2026-10-25)
**Done**
- Rename only: Rooted Stance and Flowing Stance, a STANCE button in runs, "Stance" in My Style and rewards. Kata names keep "Form".
- Old saves load with their stance (idempotent migration, tested with fixtures/saves/old-form-loadout.json).
- Golden run unchanged apart from the renamed ids. A new test blocks "Form" in player text outside kata names.
**Next**
- R-STANCE-b and later items in the R-STANCE plan.

## B-T3-TUNE — Hearth Cook and Supper Rush polish (2026-10-25)
**Done**
- Hearth Cook 549/17 (#280); phases stay 0.66/0.33. The #279 probe is in packages/sim/test; the drafts copy is deleted.
- Challenge timer keeps sim ticks; the per-frame cap is 10 ticks. In-time and out-of-time words live in each challenge room's content; Supper Rush says "Time's up! The soup cooled, but you still earned a chest."
**Next**
- Manager: other challenge rooms could get their own out-of-time lines.

## B-T3-TUNE-2a+2c — Hearth Cook pot lid and phase pause (2026-10-25)

**Done**
- Hearth Cook takes no damage while its sparks are up (clang, no number); new phase patterns with pins in every phase.
- About a 1 s pause at 66% and 33% with a roar, glow and Sensei's line.
- Bot check (Orange gear, great-hearth, 60 seeds) in packages/sim/test/b-t3-tune-2-boss-levers.test.ts: typical 60/60, masher 46/56 (82%) on Standard; typical fight 13.3 s without pauses, 15.1 s with.

**Next**
- Jay to OK real lid / clang / roar art and sound (placeholders now).

## R-STANCE-d1 — Cat, Front, Fighting and Horse stances (2026-10-25)

**Done**
- The four real stances replace Rooted and Flowing, using the #290 numbers and the #288 one-liners.
- Old saves with Rooted or Flowing moved to the default stance (since R-STANCE-g that is Open Leg for those saves, not Beginner's). A stance that isn't unlocked is dropped from the loadout.
- Horse shows the approved rooted idle. The golden run was re-captured.

**Next**
- R-STANCE-d2: sign-off unlocks. R-STANCE-b: stance icons. Jay's howToStand questions are still open.
## B-MASHER — Mash guard, shield bounce Focus, kid bot (2026-10-25)
**Done**
- Hits that land mid-swing count as a Block; shield bounces give +6 Focus with a gold glow (steady tint in Reduced motion).
- Kid bot gate (BALANCE): wins 137/200 (68.5%), room-1 KOs 0/200. Masher typical wins 14 → 59/200, room-1 KOs 148 → 0. Smart bot wins 200/200 both ways, run time within 2%.
**Next**
- Manager: b-t3-tune-2 boss-levers 15–20 s band misses at 14.86 s (main 15.1 s); smart damage taken per room down ~30%.

## B-MASHER-2 — Mash guard fades after 3 Perfect Counters (2026-10-25)
**Done**
- Mash guard turns off after a room's 3rd Perfect Counter and resets each room; "Sensei steps back" shows once per run.
- Kid gate: wins 113/200 (56.5%), room-1 KOs 0/200. Smart damage per room vs 911ce19: 28.60 → 23.51 (−17.8%), 26.23 → 22.10 (−15.7%), 28.65 → 23.74 (−17.1%).
**Next**
- Manager: smart damage −16 to −18% accepted for the beta (200/200 smart wins, bands 293/293). Final mash-guard wording from the Content Designer landed; shots in b-masher-shots/v3.
## B-CF-BUILD — Cloudflare build fixed (2026-10-25)
**Done**
- Removed the stray `pnpm-lock.yaml` that sent Cloudflare to pnpm (nothing installed, `tsc` not found); pinned `packageManager` to npm@10.9.2; guard test for stray lockfiles.
**Next**
- Watch the 'Workers Builds: dojo-ascent' check go green on main after merge.
## P-MENU2-i (2026-10-25)
- menu2 art imported (61 frames, 1 page) and drawn in Trophies (cubbies, shelf, seal, lantern, shine, unlock sweep, belt knots), Gear (doll backing, rings, bag tiles) and Last run (stat tiles and icons, XP bar, found tiles). Code-drawn fallback kept everywhere.
- New test packages/sim/test/p-menu2-i-art.test.ts (7 tests). npm test: 857 passed, 1 skipped.
## C-RENAME-3-code (2026-10-25)
- Code strings now say Great Counter / GREAT x / GREAT! / "N Great". Two tests that still asserted #307's old content lines updated (main was red on them).
## P-MENU2-SPACE — Training Board on short landscape phones (2026-10-25)
**Done**
- Left column compacts below 369 pt; panel contents scroll inside the frame when the screen is short; stat number/label gap 12–13 px; stat icons 8+ pt from the number; My Style slot label overlap fixed.
- Measured at 667x375, 667x320, 800x290, 844x390, 932x430 with Reduced motion on and off: no text overlaps, nothing within 8 px of the screen edge, 0 console errors. Shots in docs/shots/p-menu2-space.
- Round 2: taps clipped to the visible window (edge-tap script: 0 fails), Path card always shows, fade and chevron scroll cue, empty Last run doesn't scroll, Gate label shows in full at 667x320.
**Next**
- Jay to try it on his iPhone in Safari landscape.
## B-T3-TUNE-2b — Hearth Cook wind-ups, lid and lid icon (2026-10-25)
**Done**
- Imported the #299 Hearth Cook art (P1/P2 pin, P3 bonk, P2/P3 lid overlay, 24 px lid icon). The importer now merges overlay layers and reads inline static sprites.
- Lid layer follows lidUp; the boss bar shows the lid icon at 24 px over the grey wash; stand-in wind-ups removed. Tests: b-t3-art (frames/fps = 26 and 20 ticks, lid layer, icon).
- Shots at 667x375, 667x320, 844x390, 932x430, Reduced motion on and off, 0 console errors: docs/shots/b-t3-tune-2b.
**Next**
- Tester pass on a phone; art author may want to look at the lid hidden on the P3 bonk facing E.
## A-LEGENDARY-wire — Legendary frame wired in (2026-10-25)
**Done**
- Legendary gear uses the golden-orange frame (Jay OK'd #304) instead of the Epic stand-in: Gear bag tiles (9-slice + gem crest), doll rings (normal/glow/pressed) and Last run found tiles. Imported via tools/art-import (menu2 pack, +6 frames).
- Word "Legendary" lifted 4 px on its tile: #5a2e08 ≥4.52:1 on every glyph pixel (median 9.28:1).
- Before/after shots with forced Legendary items at 667x375, 667x320, 844x390, 932x430, Reduced motion on/off, 0 console errors: docs/shots/a-legendary.
- Round 2: the word clears the rim by ≥8 px below and at the sides (9.5 / 9.5 / 9.0 px at DPR 2, all sizes, Reduced motion on/off; contrast ≥8.96:1). A picked Legendary keeps its frame and crest, with the highlight drawn on top.
**Next**
- Optional: the Legendary shine overlay (6 frames, once, skipped under Reduced motion) as its own item.
## R-STANCE-d2 — stance sign-off unlocks (2026-10-25)
**Done**
- Stances unlock only from their own teacher sign-off in the feed (`stanceSignOffs`, placeholder DojoForge ids in content and fixtures). No legacy grant, not in the Gate or Power Rating, katas unlock nothing. Picker shows Ready plus all 4; unsigned ones show the not-yet card.
- New test packages/sim/test/r-stance-d2-signoffs.test.ts (9 tests, including the idempotent load). npm test 902 passed, 2 skipped; typecheck and build pass.
- Shots at 667x375, 667x320, 844x390, 932x430, Reduced motion on and off, 0 console errors: docs/shots/r-stance-d2.
**Next**
- Swap the placeholder ids for the real DojoForge ids when DojoForge adds stance sign-offs.

## R-STANCE-g — Beginner's Stance and Open Leg (2026-10-26)
**Done**
- Beginner's Stance (plain standing, all 0) is where new players start. Ready is now Open Leg Stance (`ready-stance`, stances[1]) with its own sign-off; old players keep it through a one-time, idempotent save migration; an old save with a retired pick (Rooted or Flowing) lands in Open Leg. After that, unsigned picks fall back to Beginner.
- Beginner, locked Open Leg and welcome lines from #312, in content/abilities/fighting-style.json.
- New test packages/sim/test/r-stance-g-ready.test.ts (8 tests). npm test 910 passed, 2 skipped; typecheck and build pass. Golden re-captured on purpose (runs unchanged).
- Shots at 667x375, 667x320, 844x390, 932x430, Reduced motion on and off, 0 console errors: docs/shots/r-stance-g.
**Next**
- Open Leg plays the same as Beginner (both all 0) until the Researcher or Jay gives it numbers. Stance-tagged idle art. Real DojoForge id for the Open Leg sign-off.

## R-STANCE-READY-NUM — Open Leg Stance numbers (2026-10-26)
**Done**
- Open Leg (`ready-stance`): power +3%, Dash recharge −10%, blocks let 45% through, Focus +8%; counter window 0, no downside (#314). Beginner stays default and all 0.
- New BALANCE-gated sim report (smart, kid, masher × Beginner vs Open Leg): `packages/sim/test/balance/ready-stance.test.ts`. Same setup as the kid gate (belts 1-10 x 20 seeds). Wins before → after: smart 200 → 200, kid 113 → 139, masher 59 → 85 (of 200); room-1 KOs 0/200 throughout.
- npm test 911 passed, 3 skipped; typecheck and build pass. Golden re-captured on purpose (runs unchanged).
**Next**
- Manager confirmed all 4 bonuses, no downside. Real DojoForge id for the Open Leg sign-off.

## Q-PREM-F2 — Done button in Settings (2026-10-26)
**Done**
- Settings (dojo → Settings) has a green "Done" button in the top-right corner (96×44); one tap closes it.
- Touch script `docs/shots/q-prem-f2/f2-touch.mjs`: 3 single taps each (centre and two inner corners) at 667x375, 667x320, 844x390 and 932x430, Reduced motion on and off: 24 of 24 closed Settings in one tap. Logs `tap-*.txt`, shots `settings-*.png`.
- npm test 911 passed, 3 skipped; typecheck and build pass.
**Next**
- Q-PREM-F1 (Bow on first tap).

## Q-PREM-F4 — Nothing over the loss message (2026-10-26)
- When the hero goes down, the boss tag and bar, the fight buttons and the joystick disappear and stop taking taps.
- Script `docs/shots/q-prem-f4/f4-loss.mjs` (`?room=keepers-hall&seed=7&difficulty=guided`, test profile 4-green-belt; it sets health 1 and the floor's minHealth 0 to force the loss): 8 of 8 runs (667x375, 667x320, 844x390, 932x430 × Reduced motion on/off) show no boss name, 0 fight buttons, 0 stick parts, and taps after the loss give no action or move. Log `tap-loss.txt`, shots `loss-down-*.png` and `loss-card-*.png`.
- npm test 911 passed, 3 skipped; typecheck and build pass.
**Next**
- Q-PREM-F5 (Try again).
- Follow-up: on playerDown, floating texts and pop words still on screen are removed, new ones are skipped, and the GREAT xN chain clears with the combo, so nothing touches the loss message.
- verify-ui-shots pass `docs/shots/q-prem-f4/f4-verify.mjs` (log `verify-log.txt`, shots `verify-{fade,card}-{start,mid,end}-*.png`): it freezes the game loop on the first frame of the loss fade and of the card fade-in, reads Reduced motion back before each shot. 274 PASS, 14 FAIL, all on the existing run-over card: Try again text contrast 3.12:1 (all sizes) and card buttons 42 px tall at 667x320. Not changed here (card belongs with F5).

- Q-PREM-F4 QA fix: Sensei bubble cleared on a natural loss. `docs/shots/q-prem-f4/f4-natural.mjs` checks a natural standard-difficulty loss with a Sensei bubble up at all 4 sizes × Reduced motion on/off (log in natural-log.txt).
## Q-PREM-F5 — Back home only (2026-10-26)
**Done**
- The "Good effort!" card after a lost run shows one button, Back home, at least 44 px tall at every size.
- verify-ui-shots `docs/shots/q-prem-f5/f5-verify.mjs` (log `verify-log.txt`, shots `card-{start,mid,end}-*.png`) at 844x390, 667x375, 667x320, 932x430, Reduced motion on/off (read back before each shot): 216 PASS, 0 FAIL, including one Back home tap going Home in all 8 runs.
- npm test 911 passed, 3 skipped; typecheck and build pass.
## Q-PREM-F1 — First-tap bow and arrival tap-through (2026-10-26)
**Done**
- "Tap to continue" at the end of the dojo arrival can't move the hero or start a run: a press echoed within 450 ms after the last card is dropped (DojoScene). 40/40 at 667x375, 667x320, 844x390 and 932x430, Reduced motion on and off; it was 30/36 on main.
- Bow: 10/10 single taps bowed on the dojo entry and the floor at 667x375. Top-bar taps while the prompt is up pulse Bow and open nothing, at all 4 sizes (dojo 8/8, floor 3/3). Both already held on main, so bow.ts is unchanged.
- npm test 911 passed, 3 skipped; typecheck and build pass. Shots and touch scripts: docs/shots/q-prem-f1/.
**Next**
- Tester: retest (c) on a real phone. Real-phone repro needed if a bow tap still misses.

## Q-PREM-COLOR (2026-10-26)
- Shared GREEN #277a56 in all 26 places. verify-ui-shots on Title OK, Create "Let's go!", Street Smarts choices, rest card "Back home" and DASH at 667x320, 667x375, 844x390, 932x430, Reduced motion on/off, pixel-sampled (docs/shots/q-prem-color/verify-log.txt). Test: packages/sim/test/q-prem-color-green.test.ts.
## Q-PREM-F6 (2026-10-26)
- Again! fully visible at 667x320, 667x375, 844x390, 932x430; Reduced motion on/off; hands-on tap starts Game. verify-ui-shots 244 PASS / 0 FAIL (docs/shots/q-prem-f6/verify-log.txt). Test: packages/sim/test/q-prem-f6-again.test.ts.

## Q-PREM-F8 (2026-10-26)
- Nothing tappable within 8 px above Again! (12 px measured) at 667x320, 667x375, 844x390 and 932x430, with Reduced motion on and off, scrolled to the top, halfway and the end. Hands-on touches 2, 4 and 6 px above Again! open nothing, and Again! still starts Game. verify-ui-shots: 308 PASS, 0 FAIL (docs/shots/q-prem-f8/verify-log.txt). Test: packages/sim/test/q-prem-f6-again.test.ts (F8 gap check at all 4 sizes).

## Q-PREM-F9 (2026-10-26)
- COUNTER, STRIKE and VIRTUE ready, not-ready and flash labels all reach 4.5:1 or more (pixel-sampled). Decorate's Done and Street Smarts are 44 px at 667x320, 667x375, 844x390 and 932x430, with Reduced motion on and off. Hands-on: each action button queues its action, Done returns to play, and Street Smarts opens its scene. verify-ui-shots: 488 PASS, 0 FAIL (docs/shots/q-prem-f9/verify-log.txt). Test: packages/sim/test/q-prem-f9-actions.test.ts.
## Q-PREM-F10 (2026-10-26)
- Stat tile number and label at least 4 px apart, with nothing overlapping (tile icons, New for you label, icon and sparkle checked against every panel text and picture), at 667x320, 667x375, 844x390 and 932x430, with Reduced motion on and off. Text is at least 12 px, F8's 12 px above Again! is kept, and a hands-on tap on Again! starts a run. verify-ui-shots: 766 PASS, 0 FAIL (docs/shots/q-prem-f10/verify-log.txt). Test: packages/sim/test/b-lastrun-layout.test.ts (Q-PREM-F10 block).

## Q-PREM-TRY (2026-10-26)
- Retry line changed in the 10 listed lessons; the test checks them against the draft list; shots at 4 sizes, 20 PASS / 0 FAIL (docs/shots/q-prem-try/verify-log.txt).
## B-MASHER-d1 — knock-out flow (2026-10-26)
**Done**
- A Tower knock-out is three kind screens: "Sensei helps you up." (tap skips), "You kept everything you found!" with the finds and one Head home button (tap anywhere too, no timer), then "Welcome home!" on the Training Board with one pointer (class first, else the Tower; none when play time is up). Time-limit endings share Screen 2 with the resting line; the old rest card is gone. Guided offer comes after Screen 2. Practice KO gets the kind words and keeps going (controls now come back).
- "Ouch! The run is over" / "Back to the start": 0 in client and content (test: packages/sim/test/b-masher-d1-knockout.test.ts).
- npm test 953 passed, 3 skipped; typecheck and build pass. verify-ui-shots at 667x320, 667x375, 844x390, 932x430, Reduced motion on/off: docs/shots/b-masher-d1/verify-log.txt.
**Next**
- Tester: play a Tower knock-out and a play-time-up ending on a phone.
- Read-aloud of these screens is a separate item.
## Q-PREM-GRADE (2026-10-26)
- Grade letters, the grade sound, Last run grade chips, the tutorial card letter and "Most S grades" now show on Challenge only (`showGrades`). Run summaries save their difficulty. verify-ui-shots: 4 sizes × guided/standard/challenge, 72 PASS / 0 FAIL (docs/shots/q-prem-grade/verify-log.txt). Test: packages/sim/test/q-prem-grade.test.ts.
**Next**
- Tester: clear rooms on Standard (no letters, no grade chime, "Room clear!" stays) and on Challenge (letters back).
## Q-PREM-BOSSWIN (2026-10-26)
- First real Floor Keeper clear shows "Floor Keeper defeated!" once per save; old saves count as celebrated only when the last run was a real (non-tutorial) Floor Keeper clear; a tutorial-only save still gets it. verify-ui-shots at 667x375, 844x390, 932x430, 1024x768, Reduced motion on/off, frames 0/600/1500 ms, hands-on tap continues: 224 PASS / 0 FAIL (docs/shots/q-prem-bosswin/verify-log.txt). Test: packages/sim/test/q-prem-bosswin.test.ts.
**Next**
- Tester: beat the Floor Keeper on a fresh save (moment plays), then again (normal clear). Q-PREM-GRADE next.
- Q-PREM-F9 QA fix: DASH/STANCE solid dim faces (6.44:1 / 6.89:1), Counter lockout ring, Decorate wall row clear of the 60 px bar. verify-ui-shots 656 PASS, 0 FAIL (4 sizes × Reduced motion on/off).
## R-PREMIUM-b3 (2026-10-26)
- 13 sound events play CC0 files (20 files plus licences, 349 KB) with per-file gains from `tools/audio-sfx/build.mjs`; the rest stay made in code, and each file event falls back to code. "perfect" is now `greatCounter()`. Loudness at the speakers: all peaks −7 dBFS or lower, 0 errors (docs/shots/r-premium-b3/loudness.txt). Hands-on: 80 real taps in training, files played for hit, dash and insight, 0 missing files, 0 errors (hands-on.txt). Test: packages/sim/test/r-premium-b3-sfx.test.ts.
**Next**
- Jay: listen on the preview link before merge.
- 2026-10-31: merged main (no conflicts); `sfx.levelUp()` now plays once when the Home levels-gained screen shows (`takeLevelUpSound`, 3 new tests in `r-premium-b3-sfx.test.ts`). Suite 1207 passed, 11 skipped; typecheck and build exit 0; golden fixture unchanged. No UI change, so no shots.
- 2026-10-31 QA fix: the level-up sound now fires from the XP fill tween's `onComplete` (it was ~600 ms early, on a delayedCall); measured 0-1 ms after the last bar frame. Merged main 98f38586; one new test pinning the timing. Whoosh levels untouched.

## 2026-10-26 — Q-PREM-F11
- A tap on KO Screen 1 goes straight to Screen 2 (90–275 ms after the tap, was about 1.75 s). Head home is ≥48 px at every size. New test: packages/sim/test/q-prem-f11-ko.test.ts. Shots and log: docs/shots/q-prem-f11 (88 PASS, 0 FAIL, 4 sizes × RM on/off).
## Q-PREM-TRY fix (2026-10-26)
- Retry line in the 10 lessons is now "Nice work. Let's keep practicing."; test updated.
- lesson-counter-guided retry: "So close! Let's keep practicing."; test bans 'try again' in all lessons; shots include the guided line.
- All 11 lesson retry lines are "Nice work. Let's keep practicing."; test bans 'So close' and 'try again'.

- 2026-10-26 L-PREMIUM-a2: locked Trophy Case cubbies show a one-line hint (content/hints/locked-hints.json). Tests in packages/sim/test/l-premium-a2-hints.test.ts; shots in docs/shots/l-premium-a2.
## Q-PREM-F11 QA fix (2026-10-26)
- 500 ms tap guard on Screen 2; source test + shot check (mash inside the window stays, a tap after goes Home), 112 PASS, 0 FAIL at 4 sizes, RM on/off.
- 2026-10-26 L-PREMIUM-a2: kata cubbies show "Learn a kata in class with Sensei!" (cubbies.kata-cubby); kata sheet shots re-run.
- 2026-10-26 B-TUNE-GUIDED: Guided enemy Power ×0.75 via DIFFICULTY.enemyPowerScale; "Orange typical" testing fixture (6-orange-typical, pinned 333/46/34). Kid bot on Guided 78% -> 95% overall, white belt 57% -> 90%; Standard and Challenge unchanged.
## L-PREMIUM-b (2026-10-26)
- Counter hint built: sim event + rules, client tip/pulse, 7 tests (200-run kid ≤1/room, smart 0, Challenge 0), shots in docs/shots/l-premium-b (104 PASS, 0 FAIL).

## L-PREMIUM-b QA fix (2026-10-26)
- Mash-guard Blocks count as misses; threshold 3; test overrides removed. No-override 200-run sim: kid 164 tips in 1,228 rooms (max 1 per room), smart 0 in 1,600, Challenge 0 in 939. Shots 104 PASS, 0 FAIL.
## Q-PREM-F11 QA fix (2026-10-26)
- 500 ms tap guard on Screen 2; source test + shot check (mash inside the window stays, a tap after goes Home), 112 PASS, 0 FAIL at 4 sizes, RM on/off.
- B-MAIN-TRY11: q-prem-try test updated for the 11-lesson draft from #355; main green again.
- B-W-ROOMS-TESTS: #359 tests fit the white rooms (mixes, K12, old-thumper at belt 2, golden re-captured for white runs only).
- B-BRIDGE-GOLDENS: p-menu2 golden re-captured for the #361 bridge swarmer move (revert proof passes).
- R-B1-RAMP-2: pin test for the 15 white room copies, ?room= link maps to the white copy, background shots match the originals; #361 note corrected to 8 run entries.
- Q-DOOR-LABELS: side door labels clamped 8 px inside the view, unknown ?room= console warning; 8 tests; shots 60 PASS, 0 FAIL at 3 sizes, RM on/off (gauntlet CHALLENGE label moved from -47 px to 8 px at 667x375).
- R-CHALLENGE P1: Challenge wind-ups never under 10 ticks (jab and dart 9 -> 10); golden moves only in its rooted Challenge row; next Q-DOOR-LABELS, then P6.
- R-CHALLENGE P2: enemy `challenge` blocks (loader checks, one switch in createWorld, pattern stepping, two-part followUp hits, landing flag); 23 tests with test-only sample enemies; golden byte-identical; no content yet (C1).
- R-CHALLENGE P3: Challenge pattern attacks start on screen (SIM_VIEW 9 x 6.75 tiles, tied to the client camera), one pattern wind-up at a time, no other attack during a two-part attack, no flagged lane over a red circle; 10 tests incl. a 1,000-room sweep at belts 4-10; golden byte-identical.
- R-CHALLENGE P5: balance bot answers Challenge patterns: a typical bot steps out of a landing circle when it can clear the edge in time (else Counters), and a typical or sharp bot holds Strike between the two hits of a double hit; novice/kid unchanged. TEST-ONLY sample blocks (C1-C5 shapes) in test/balance/sample-patterns.ts, nothing in content/. BALANCE=1 prints the plan's section 4 table. Guided/Standard byte-equal with samples on/off; golden byte-identical.
- Q-DOOR-LABELS-2: door label side clamp runs after the camera update (FOLLOW_UPDATE), so labels stay 8 px in from the edge on scroll-start frames; tests for the moved view; scroll-start shots 48 PASS, 0 FAIL at 3 sizes, RM on/off (30 frames each).
- R-CHALLENGE P6: Challenge difficulty locked below the 4th belt (plays and shows as Steady, the stored pick is kept); 6 tests; no golden or fixture diff; Settings shots 16 PASS, 0 FAIL at 2 phone sizes, RM on/off, belts 3 and 4.
- R-CHALLENGE P4: pattern tells. Lane (striped strip, stripes slide unless Reduced motion), landing spot (dashed hop line + inner ring), circle (as before), drawn from the first wind-up frame; first time per enemy+attack (saved `patternsSeen`) Sensei says the attack's `senseiLine` (clears after 2.6 s); boss phase line skipped when the shockwave line already played that fight; double slam's 2nd hit redraws. Sensei's guided Counter no longer picks an uncounterable (dash-only) warning. 7 tests; golden byte-identical. Shots: docs/shots/r-challenge-p4/{lane,landing,circle}.png.

- 2026-10-27 Q-SWARM-JAB: tests lock the swarmer jab at 10 or more ticks on Challenge, elites and play included (packages/sim/test/q-swarm-jab.test.ts). The elites loader now requires minWindupTicks >= MIN_WINDUP_TICKS. No golden change.
- 2026-10-27 Q-FAIR-EDGE: downed players count for the pattern on-screen check; red circles no longer start under a winding-up flagged lane (either step order). Tests: packages/sim/test/q-fair-edge.test.ts (downed edge, both step orders, 1,000-room sweep belts 4-10: 0 off-screen, 0 overlaps).
- Q-LOCK-CARD: locked Challenge card is solid and answers a tap with a sound, a line pulse and a small shake (no shake with reduced motion); `{belt}` placeholder in the locked line from school data; 4 tests; shots 63 PASS, 0 FAIL at 667x320, 667x375, 844x390, RM on/off, plus belt 4 unlocked.

- R-CHALLENGE P4 banner fix: the Sensei banner is placed no higher than the bottom of the top bar (room/wave label, timer, boss bar) + 6px, so at 667x375 it cannot cover the top bar during wind-ups. Shot: docs/shots/r-challenge-p4/667x375-windup-shockwave.png.
- 2026-10-27 R-CHALLENGE P4 QA fixes: (1) every Sensei line (senseiSay, placeSensei, placeOffPlayers / the Mash guard lesson banner, the Counter tip, the twist banner) sits at max(senseiTop, topBarBottom + 6); topBarBottom now includes the health and Focus bars (y 51). A tall lesson banner with no room clear of the hero goes full width at 20px and retries. (2) Stale "Sensei: COUNTER!" fixed with a new `guideCancel` sim event (test reproduces: 65 stale dash-only wind-ups before, 0 after). (3) `?force=wide-bonk` test link forces the bopper's wide bonk. Tests 1119 passed / 4 skipped; golden unchanged; shots 80 PASS / 0 FAIL at 667x375 and 844x390, reduced motion on and off.
- 2026-10-27 Q-BOW-OVER-MENU: the dojo bow prompt waits while a menu, panel or the arrival sequence is open, then shows once after it closes (`bowGate` in apps/client/src/ui/bowGate.ts); 2 tests (packages/sim/test/bow-gate.test.ts); shots 26 PASS, 0 FAIL at 844x390 and 667x375 (arrival panel and Settings, open then closed). Fix after QA FAIL: the bow is also held for the whole arrival, "Welcome home" splash included, and shows once after it. Root cause: the gate read 'arrival open' from `mode !== 'play' || cardsOpen > 0`. The "Welcome home" splash is a Celebrations overlay, not a card(), so cardsOpen stays 0, and arrive() never set the mode itself (it trusted tryBow to have set 'arriving'). So when arrive() ran with the mode at 'play', nothing marked the arrival as open, and the bow drew under the splash's input layer, where taps couldn't reach it. Also, the once-per-scene bowShown latch meant a bow that came due after the first bow could never show at all. arrive() now owns an `arriving` flag (passed to bowGate), and the latch resets after each bow; +1 test; shots 4 configs PASS (844x390 and 667x375, RM on/off), in /workspace/qa/bow381.
- 2026-10-27 R-CHALLENGE P7: the P5 balance table and pattern tests now use the real C1 content (content/enemies); the test-only sample-patterns.ts is deleted. BALANCE=1 warns for each Challenge cell more than 5 win points off the §4b L+B row (2 warnings at 40 seeds: kid b8 25 vs 33, kid b10 20 vs 30; newer and careful match at 100). Guided/Standard byte-equal with the real patterns on and off; golden byte-identical.

- Q-SHAKE-CENTER: the locked Challenge card shake is now a sine wave around its resting spot (same 4px left and right, 3 cycles, 250ms), ending exactly where it started; a second tap stops the old shake first. Test in packages/sim/test/q-lock-card.test.ts. verify-ui-shots 26/26 frame by frame at 844x390 and 667x375.
- 2026-10-27 Q-P7-SEEDS: the BALANCE=1 Challenge table (r-challenge-p5.test.ts) runs 100 seeds per cell instead of 40. Result: Challenge kid 26/39/37/30/32/32/31 (b4-b10), newer and careful 100; 0 WARN lines (the 40-seed b8/b10 warnings were noise). Default npm test unchanged (table is skipped without BALANCE=1).

## Q-STANCE-BANNER — Sensei's banner never covers Stance (2026-10-27)
- In Practice, when the lesson banner can't sit above the hero, it now goes into free space beside/above the bottom button row (bottom-left strip), never over Stance or any action button. Before: `docs/shots/q-stance-banner/before-667x375-practice.png`; after: `contact-sheet.png`.
- One rule: `pickBannerSpot` / `overArena` in `ui/senseiPlace.ts`; the action buttons (+8px) are a hard keep-out. No room → shrink to the small-phone size (20px); still none → over the arena, never over buttons.
- Test: `packages/sim/test/q-stance-banner.test.ts` (both phone sizes + 5,000 random layouts: banner box never overlaps the Stance box). Shots: 667x375 + 844x390, reduced motion on/off, Practice/standard/challenge — 164/164 checks (≥6px under the top bars, clear of the hero, off every button, Stance tap registered while the banner is up).

## Q-VIRTUE-BANNER — no Sensei banner covers any action button (2026-10-27)
- Challenge "New move!" lines (and every other Sensei line) used to cover VIRTUE and sometimes STRIKE. Now every placement path goes through `pickBannerSpot` with `buttonKeepOut()` as the keep-out zone: `placeSensei` (New move!, lessons, tutorial tips, twist Sensei lines, KO lines), the Counter tip (`placeCounterTip`) and the twist banner (`showTwist`).
- A line with no room is shrunk to the small-phone size, then narrowed step by step (and into the strip left of the buttons) before it may sit over the arena, never over a button.
- Tests: `packages/sim/test/q-stance-banner.test.ts` extended: New move!, lesson, Counter tip and twist at 667x375 and 844x390 over a sweep of hero positions never overlap any button box. Shots (`docs/shots/q-virtue-banner/`): 876/876 checks at both sizes, reduced motion on/off, Practice/Standard/Challenge (off every button, ≥6px under the bars, off the hero, VIRTUE and STRIKE taps still register with a New move! line up); the #384 shots still pass 164/164.

## Q-TIP-BANNER — the Counter tip and the Sensei banner no longer overlap (2026-10-27)
- The Tester saw the Counter tip and a Sensei banner overlap in 8 of 8 trials (6.2k–9.7k px²). `placeCounterTip` passed `others: []`, so it did not know the banner was there. It now treats the showing banner's box (+6px) as one more keep-out, so the tip sits clear of it in either order (tip first or banner first; the tip re-places itself every frame). The tip still never covers an action button, stays ≥6px under the top bars, and avoids the heroes when there is room.
- If the heroes plus the banner leave no clear spot, the tip may sit over a hero rather than vanish. Buttons, HUD, circles and the banner stay hard keep-outs.
- Code: `bannerKeepOut` and `tipSpot` in `ui/senseiPlace.ts`; one changed call in `GameScene.placeCounterTip`. No new dependency.
- Test: `packages/sim/test/q-tip-banner.test.ts` (both phone sizes, the Tester's two tip/banner size pairs, a sweep of hero positions: 0 overlap, off every button, tip always shown, at or below the floor). Live: 64 trials (667x375 + 844x390, reduced motion on/off, 4 modes, 2 pairs, both orders) — 0 overlapping; the same harness with the fix switched off shows 44/64 overlapping (max 24,656 px²). Shots (`docs/shots/q-tip-banner/`): 876/876 and the #384 shots 164/164 still pass.

## R-INSIGHT-BAL-a — Insight card numbers and rules A/B/C (2026-10-27)
- New numbers and the Content Designer's text in `content/insights/insights.json`; rules A (Wind Step also speeds basic attacks), B (Press the Advantage also on winded/recovering enemies) and C (Shield Breaker: `focusOnBreak` 7 Focus on a shield break) in `packages/sim/src/world.ts` and `effects.ts`. No new dependency.
- Tests: `packages/sim/test/r-insight-bal-a.test.ts` (one behaviour test per rule, the card numbers, the Focus cap); `r-bal-14b-charms.test.ts` Rally now x1.75. Golden fixture `fixtures/golden/p-menu2-d-default-run.json` regenerated (approved).
- Local re-run of the R-INSIGHT-BAL harness (kid, newer, careful, Standard, belts 1-10): the 4b card table and the 4d pairs and routes tables match the spec exactly (every difference 0.0 PE, 0 win points).
- Wind Step tuned to 0.3 / every 5 combo hits / 2 s (Manager, #390 4f); text "Every 5 combo hits gives you a 2-second burst of speed."; test and golden updated.
- `b-t3-tune-2-boss-levers`: only the masher floor check runs at 600 seeds (60-seed luck); 348/437 = 79.6%, floor still 75%.
- `r-challenge-p5` step-out test is paired on landing-circle damage: 477 matched swings, step-out 1933 vs Counter 2278 (-15.1%), lower in 22, higher in 4. Follow-up for the Manager: committing to the step-out once started cuts landing damage about 44% (not adopted).
- Full suite green: 1148 passed, 4 skipped, about 31 s; typecheck and build pass.

## R-INSIGHT-BAL-b — Insight budget tests, layers 1 and 2 (2026-10-27)
- Stacked on R-INSIGHT-BAL-a (#389). Layer 1 (`packages/sim/test/insight-budget.test.ts`) runs in the normal suite: caps table, unique ids, family sizes, stacking limits. Layer 2 (`packages/sim/test/balance/insight-budget.test.ts`, `BALANCE=1`): B1-B7 and B10 (route win-rate spread: held at most 14, lean-picker at most 10), B9 printed.
- Test-only pick seam: `playRoom(..., pickInsight?)` in `balance/bot.ts`. No env flags or HOOKS patch. No new dependency.
- Results: see the PR's Delivery Note (counts, layer-2 run time, and the deliberate-bad-number demo).
- QA fix (layout): Insight picker cards are as tall as the tallest text plus 8 px under it (was a fixed 175 px); body text steps down 16/15/14 only if the row would not fit. New card text from #391 copied into `insights.json` (numbers untouched). Test: `r-insight-bal-a-picker.test.ts`; live check `/workspace/shots/r-insight-bal-a/`: 372 checks, 0 failed (both phone sizes, reduced motion on and off, 9 cards in 5 rows, plus taps).

## A4-DOJO-i — Action Zone, the inside room (2026-10-30)
- Imported pack `dojo-az-inside` (22 sprites at 0.6); `content/dojo/action-zone/inside-room.json` is loaded by `loadInsideRoom` into a sim Room (`packages/sim/src/actionZone.ts`). New `InsideScene` (key `ActionZoneInside`): floor, walls, props, hero and sprites sorted by `sortRow`, seat-back and bag-top pieces that hide the hero only while he is north of them, the front wall on top.
- PLACEHOLDER: an "Action Zone" button in the Home Dojo (play mode) goes straight in; PR 2 (A4-DOJO-ii) routes it through the outside. The exit door returns to the Home Dojo.
- Tests: `packages/sim/test/action-zone.test.ts` (7): grid and room match the file; spawn reaches every approach tile and the exit; blockers cannot be crossed by tap or stick; art and sortRow match; a broken file is refused. Golden fixture unchanged.
- Shots (667x375 and 844x390, reduced motion on and off, setting read back first): 4 runs x 24 checks, 96 pass, 0 fail. They prove the hero is hidden behind the seat panel, both bag tops and the front wall, and fully visible in front of them. Contact sheets: `/workspace/shots/a4-dojo-i/contact-sheet-*.jpg`.
- Suite at this PR: 1172 passed, 11 skipped (none of them mine; this PR adds 7 tests, no skips); typecheck and build exit 0; the golden fixture is unchanged.

## A4-DOJO-ii — Action Zone, outside, town and the way in (2026-10-30)
- Imported packs `dojo-az-outside` (day only) and `dojo-az-town` (a still picture). New `WalkScene` base; `InsideScene` moved onto it with an exit cue; new `OutsideScene` (key `ActionZoneOutside`) and `TownScene` (key `ActionZoneTown`). The PLACEHOLDER Action Zone button is gone; a plain "Town" button in the Home Dojo starts the trip. Rooms load through `loadOutsideRoom` and `loadTown` (`packages/sim/src/actionZone.ts`).
- Tests: `packages/sim/test/action-zone-outside.test.ts` (14): grid matches the file; the artist's blockers are kept (only `tree-3` added, only four cells carved); every walkable tile is reachable by tap from the town spawn; the doorstep is reached by tap and by stick; both exits are reachable; solid blockers cannot be entered; the pack is day only; a broken file throws.
- Suite: 1186 passed, 11 skipped (112 files passed, 3 skipped); typecheck and build exit 0; the golden fixture `p-menu2-d-default-run.json` is unchanged.
- Shots (667x375 and 844x390, reduced motion on and off, setting read back first): 4 runs x 27 checks, 108 pass, 0 fail (button fit, fades, camera clamps, hero hidden behind the shrub and visible in front of shrub and bed by pixels, cues, door tap, exit and return, both town exits). Inside re-run on the new `WalkScene`: 4 x 18 checks, 72 pass, 0 fail. Contact sheets: `/workspace/shots/a4-dojo-ii/contact-sheet-*.jpg`.
- Not in this PR: a layered, walkable town; other town buildings; a designed door from the Home Dojo to the town; dusk art.

## A4-DOJO-hotfix — choppy dojo, stuck Sensei line, fresh load (2026-10-31)
- Bug 1: buttons and exit cues are baked once into textures (`ui/button.ts`, `ui/exitCue.ts`); walking scenes re-sort and re-show only on change. Median frame cost (667x375, motion on) 1.2 -> 0.2 ms Home Dojo, 0.4 -> 0.2 inside, 0.5 -> 0.2 outside, 0.5 -> 0.1 town; same at 844x390 with reduced motion.
- Bug 2: the step-back banner ("Three great counters! ...", B-MASHER-2) now goes away after 2.2 s. Before: still up at 7 s, both motion settings. After: gone by 2.3 s, both settings, two sizes.
- Bug 3: not reproduced; tests pin the routing. Decision notes in `docs/decisions.md`.
- Tests: `packages/sim/test/a4-dojo-hotfix.test.ts` (11); `p-menu-c-buttons.test.ts` pin updated for the baked outline. Suite 1197 passed, 11 skipped; typecheck and build exit 0; golden fixture unchanged.

## A4-DOJO-ii-fix — Action Zone walking fixes (2026-10-31)
- Exits line up with their glows (one source: the room file, checked by the loader), both glows on screen at 667 wide, a press on a glow walks even under the stick, the doorstep opens only on a push up or a tap on the doors, the inside spawn is 2 tiles from the door, collision gaps tighter. Stronger glow kept baked.
- Town button in the Home Dojo is still the PLACEHOLDER way out.
- Tests: `action-zone-outside.test.ts` and `action-zone.test.ts` updated and extended (wantsThrough, cue loader check, spawn distance, source pins). Merged main 35aa0c2f (the hotfix's baked buttons and cues carried forward).
- Next: Jay: play on the preview link and check the glows and the doorstep.

## Q-PREMIUM-2-fix — routine findings from the premium pass (2026-10-31)
- Fixed the 16 routine findings (H2, M3, M6, M7, M9, M10, M12, L2, L3, L4, L5, L7, L8, L9, L10, L11) as far as the rules allow; partials and skips are listed in `docs/decisions.md`. L8 is investigate-only (no change).
- Tests: `packages/sim/test/q-prem2-routine.test.ts` (new) and `q-prem-f6-again.test.ts`, `p-menu-e-buttons.test.ts` updated. Golden fixture unchanged.
- Next: Jay: play the preview on a phone (Board, Create, tutorial, Practice room, a knock-out); the Manager checks the shots in `/workspace/shots/q-premium-2-fix/`.
- QA follow-up on #400: the testing-screen Close works after the list is scrolled (Close on top, off-view rows not tappable, Close label centred), tapping the middle of the inside exit glow leaves the dojo, and the Training Points line no longer overlaps Virtues. Tests are in `packages/sim/test/q-prem2-routine.test.ts`.
- N1 fix: the testing screen reads the pointer in scene units (worldX / worldY), so its buttons, rows and scrolling work at DPR 1.5 and 3. No other client file had the bug.


## PB-01 — Loadout v2, sealSlots(belt), the slot seed (2026-11-01)
- `Loadout` has five slots (`stance`, `virtue`, `strike`, `kata`, `seals`); old two-field and `{ form }` saves load unchanged. New `loadout.ts`: `sealSlots(tier)` (2/2/3, then 3, 3, 4), Seal equip, swap and remove rules, `normalizeSlots`, and the once-only seed (`migrateLoadoutV2`, `seedLoadoutV2`, guarded by `profile.loadoutV2`, with a `showSlotNote` flag). Types for Seal families, Strikes and kata powers are in `abilities.ts`.
- No fight, UI or balance change: golden fixture unchanged; Power and Health are the same before and after the seed (tested on Yellow, Green and Orange).
- Not wired yet: the seed waits for PB-02 (families) and PB-03 (Strikes), see `docs/decisions.md`.
- Tests: `p-prog-a-loadout-save`, `p-prog-b-seal-slots`, `p-prog-f-migration` (34 new). Suite 1276 passed, 11 skipped; typecheck and build exit 0.
- Next: PB-02, PB-03, PB-04.


## PB-02 — Seal families, ranks and the Seal slots (2026-11-01)
- Seals are now families (Escape, Counter, Guard, Throw, Disarm, Lock) in `content/abilities/seal-families.json`; rank = signed-off techniques in the family. `characterSetup` uses only the families in the Seal slots, plus the Strikes and gear. Four new effects: `counterHits`, `counterPush`, `reflectStaggers`, `disarmAttacks`. Throw and Lock are off (`live: false`).
- `seedLoadout()` (client `game/student.ts`) runs `seedLoadoutV2` once at boot and before a fight.
- Golden fixture re-captured on purpose (a null loadout has no Seals); see `docs/decisions.md`.
- Gaps: no UI to equip Seals until PB-05; #16 and #20 are not in a family; Strikes are not seeded yet (PB-03).
- Next: PB-03 (Strikes), PB-04 (kata powers), PB-05 (equip screen).


## PB-03 — The Strike slot (2026-11-01)
- New `content/abilities/strikes.json` and `strikes.ts`: Spin Kick (default, byte-for-byte today's Strike), Jumping Spins (3 hits), Butterfly Flow (one delayed hit). A Strike is earned with the kick combo of the same number. Old ids map by combo: `follow-up-kick` -> `spin-kick`, `quick-combo` -> `jumping-spins` (`legacyIds`).
- The two always-on Strike upgrades are retired. `characterSetup` now returns `strike` (the equipped Strike or Spin Kick). The fight reads it; delayed hits queue and land on the same enemy.
- `strikeSeeded` + `seedStrikeSlot` fill the Strike slot once for saves PB-02 seeded. `seedLoadoutV2` fills it for saves not yet seeded.
- Golden fixture re-captured on purpose (setups only; every run identical).
- Gaps: no equip UI until PB-05; Jumping Spins and Butterfly Flow numbers are placeholders for PB-09; no Trophy Case entry for combo 3.
- Tests: `p-prog-d-strike` (22 new) plus fixes to five older tests.
- Next: PB-04 (kata powers), PB-05 (equip screen), PB-09 (balance).

### PB-03 follow-up: the Tester's 5 low notes (2026-11-02)
- The stale empty text and the "Always with you" heading now read "Your Strike" / "Your Strike shows up here." on the Fighting Style, Gear and Run tab screens. The Run tab row now shows the empty text when there is no Strike.
- Stale "always on" comments in `HomeScene.ts`, `fightingStyle.ts` and `profile.ts` fixed.
- `familyRank` returns 0 for a family that is not live (test added).
- Golden runs never apply effects (pre-existing): noted in `docs/decisions.md`, no code change.
- Tests: `p-prog-d-strike` (+1), `p-prog-c-seal-ranks` (+1 check), `p-menu2-f-gear` (heading).


## MENU-BAG-01 — The Bag screen (2026-11-02)
- New full-screen Bag, opened by a **Bag** button on the Gear tab's filter row: 6 x 4 = 24 slots a page at 667x375, 844x390 and larger, ≥44 px tiles and controls, ◀ Back, slot filters, ◀ ▶ paging when there are more than 24 items, faint outlines for empty slots.
- Tap a tile to pick it, then Wear / Take off / Let go / Details in the same sheet as the Gear tab (rows 0-1 get the sheet at the bottom, rows 2-3 at the top, so it never covers the picked tile). Wear gives a small pop on the tile instead of the flight to the doll.
- One tile drawing (`gearTile`) for both screens. Layout is pure data in `ui/gearBoard.ts` (`bagScreenLayout`, `bagTileBox`, `BAG_SCREEN`).
- The Gear tab's own grid is unchanged. Whether to drop it is Jay's call.
- Tests: `menu-bag-01.test.ts` (layout at 5 sizes, header, sheet never covers the pick, paging, wiring).
- Shots: `/workspace/shots/menu-bag-01` (not committed).
- Tester note folded in: the top Gear sheet is lifted 8 px at 667 wide so it clears "Your Strike" (`gearSheetBox.lift`, tests in `menu-bag-01`).
### G2B12-FIXES: the Green playthrough fixes (2026-11-02)
- Door banner: one fixed pill at the top centre, readable at 667x375, hidden behind the Insight picker and menus.
- Home path card: no "▶ Video soon".
- First visit: the Welcome Week card waits for the second visit, so a first visit is four cards, not five.
- Favicon (svg + ico) so the browser stops asking for a missing icon.
- Fake student seed: Green (24/28) now shows Level 30 and 3 worn Rares on the testing screen.
- Gear sheet no longer covers the "Your Strike" row at 932x430; "Always with you" comments removed (Tester's low notes from #425).
- Tests: `g2b12-fixes` (10). Shots in /workspace/shots/g2b12-fixes with `pass-fail.md`.

### LOOT-B3-01: Ember Kitchens drops are live (2026-11-02)
- Orange belt enemies (Spark Sprite, Doughling, Dough Blob, Ladle Lobber, Rolling Pin) now drop gear at the #431 rates; a run drops about as much as a belt 1 run (1.04x).
- Test: `loot-b3-01` (10).
### MENU-BAG-01 B1 follow-up (2026-11-02)
- Bag paging uses its own `bagPage` field; ▶ and ◀ work at 1024x768 with 30 and 60 items (real taps, Reduced motion on and off).
- 667x320: the sheet for a row-1 tile hides less of it, and a second tap closes it.
- Tests: menu-bag-01.test.ts is now 25 tests. Shots: /workspace/shots/menu-bag-01/*fix1*.
### C430-FIXES: the Content Designer's #430 trio (2026-11-02)
- Thunder Drum's name and bar no longer cover Virtue (or any action button) at 667x375.
- `stationary: true` enemy flag; thunder-drum, sleepy-sentry and thorn-sprout use speed 0.
- The sim models Bellows Puff's no-damage push (Hit slide, Block hold, wall stop, `push` event). A Puff room costs 0 Health.
- Tests: `k31-boss-tag` (+3), `c430-stationary` (4), `c430-push` (5), `puff-push` balance report (gated). Shots in /workspace/shots/c430-fixes with `pass-fail.md`.
## ZAPKITE-ZIGZAG: the Zap Kite's zig-zag lane (2026-11-02)
- Added the baked zig-zag lane (glow, fill, edge) to `incoming-art/dash-telegraph`, from `source/zigzag.json`. After the #444 reviews it shows the true hit capsule, 4.2 long x 1.2 wide (reach 3.0 + 2 x areaRadius 0.6, 2 x areaRadius), with the zig-zag band clamped to stay inside it (stroke 0.5, swing 0.3, 4 corners). `make_zigzag_preview.py` draws it at 667x375 (motion on, motion off, greyscale, GIF). Not imported into the game yet.
- Tests: `zapkite-zigzag.test.ts` (7), including a pixel check that nothing is drawn outside the capsule. Previews in /workspace/shots/zapkite-zigzag with `pass-fail.md`.

### GUARD-SCALE-01: bigger Guardians (2026-11-02)
- Guardians draw, collide and reach 1.5x (Stone Giant and Lost Lightbearer 1.75x, not live yet). Factors and the zoom numbers are in `content/settings/guardian-scale.json`.
- Body and danger circles scale fully; reach and start range take half the extra radius (`reachGrowth` 0.5 in the data), trimmed so B5 belt 4 (46.0 gate) passes as on main.
- A held 0.9x zoom in Guardian rooms (placeholder in data, Jay to pick) keeps the head under the HUD at 667x375; it also applies with Reduced motion on.
- Dodge check at 667x375: farthest escape from a red circle 1.25 to 1.79 tiles, a Dash is 2.5.
- Camera eases out to 0.8x when the Guardian walks into view; no zoom with Reduced motion on.
- Golden fixture re-captured (boss rooms only); one noisy test uses 300 seeds.
- Tests: `guard-scale-01` (15). Shots in /workspace/shots/guard-scale-01 with `pass-fail.md`.
### START-LEVEL-PIN: start-level rule pinned by tests (2026-11-02)
- Test-only: new profile, empty/old save and every belt entry stay Level 1 / 0 XP; a Green entry earns level only through `gainXp`; belt-entry check-offs are signed off; picks come from check-offs, not level.
- Tests: `start-level-pin` (8).
### START-LEVEL-PIN-GAPS: start-level tests tightened (2026-11-02)
- Test-only: added "old save without level or XP loads at Level 1 / 0 XP" and "a feed sign-off shows as signed off"; the belt-entry test now runs the profile through `gainXp` so it can fail. `start-level-pin` is now 10 tests.
### J27-APPLY (2026-11-08)
- 12 live seal/strike renames applied (old names in altName). Tests: training, p-prog-d-strike updated.
- New Advancing seal family; #4 moved there from Escape (shows "Self-Defense #4" until Jay names it, counterPush 1.5). No save migration or heads-up: pre-beta (Dec 4), no real student saves.
### G2B-04: Throw live; Lock caps (2026-11-08)
- Enemy `thrown` state; #11 Outside Reap throws a brute or swarmer down 30 ticks, #12 Reap and Finish +25% while down. Never Guardians or elites. Hold after a Perfect Counter capped at 24 ticks (Arm Wrap 30 -> 24); Seal staggerBonus capped at +20%.
- Tests: `g2b-04-throw` (9); `abilities`, `p-prog-c-seal-ranks`, `r-challenge-p2` updated.
- Knock-down look (tumble, lie, get up; RM snaps) and kid-words Throw card. Tests: `g2b-04-thrown-look` (5). Shots: /workspace/shots/g2b-04-thrown.
### BF-ORANGE-UNLOCK: Butterfly Flow at Orange (2026-11-08)
- Strikes now name their belt in `strikes.json`; Butterfly Flow unlocks with the Orange kick combo, not at Green. Jay's decisions J10, J16, J19, J21 (partial) and J27 recorded in decisions.md.
- Tests: `bf-orange-unlock` (9).
### GUARD-SCALE-01 QA fixes (2026-11-08)
- Boss dip total is 0.80 (was 0.72 stacked on the held 0.9); Reduced motion snaps to the held 0.9 with no dip; a Guardian at the north wall is drawn whole under the HUD, dip included. Tests: `guard-scale-01` +3. decisions.md view size corrected to 13.33 x 7.5.

## PB-05 — Fighting Style slot cards (2026-11-11)
- The Fighting Style screen now has Stance, Virtue, Strike, Kata and the Seal cards. Tap a card, then a pick. A full Seal row asks which card to swap. Lock says "Coming later". A kata says "Power coming soon" and does not change a fight. New dots, one help line per visit, and no pulse when Reduced motion is on.
- Approved slot pictures are in `assets/art/slot-icons/`. Escape, Throw and Advancing still use a plain disc.
- Tests: `p-prog-g-style-screen`, `p-prog-h-no-pressure-words`. Phone check 352 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off, including padding, contrast, occupancy, New-dot frames, and equipping Strike and Virtue (`docs/shots/pb-05/pb05-verify.mjs`).
- QA entry: a Testing button on the Training Board (under Practice room) opens that same fixture screen in one click. Five title taps still work. A beta build does not draw the button (`b-safe` source pin, and `docs/shots/pb-05/beta-entry-check.mjs` on the beta bundle).
- Switch contrast: the selected Fighting Style label is white on the wood frame brown, 6.00:1 from rendered pixels at both phone sizes (it was 4.15:1 on the gold fill). Got it uses that same brown.
- Slot note: it shares the line under the cards, so it stays inside the wood. Focused harness `FOCUS=gaps` is 244 PASS, 0 FAIL. Log: `/opt/cursor/artifacts/pb-05-note/verify-log.txt`. Painted occupancy with the note up is 41.6% (844) and 48.9% (667). Content is 12 px inside the frame.
- Not changed: the green-belt HUD still shows Beginner's Stance until one is equipped. See `docs/decisions.md`.
- Still for Tester: White, Orange, Help, Got it, New dots, geometry, contrast and animation. The Yellow checks from the phone pass stand. Not a merge pass.
- QA fixes (2026-11-14): Testing now sits beside Practice room, so the next-step card is whole at 667x375 (the extra row had cut it off). The Testing screen has an "Old save (show slot note again)" row: it makes the save one from before Seal slots and runs the real one-time seed, so the note, Got it and the waiting help line can be checked on a deployed build. Phone check `docs/shots/pb-05/board-oldsave.mjs` 56 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off. Beta bundle check still PASS.
- Next: PB-10 can run the phone test plan. Kata powers still wait on Jay (PB-11) and PB-04.

## OV-B1 — Sensei's Pick (2026-11-14)
- When a sign-off earns a new Kick or Seal, Sensei puts it in the moves after the sign-off celebration. One line per move: "Sensei added Counter to your moves!", or when the slots are full "Throw is in. Escape is resting." (it names the Seal that came out).
- Sensei's Pick is on by default. An On/Off switch sits on Fighting Style (hidden on Guided). Off means new moves only say "ready", and the player's own choice is kept.
- The first check after this update only records what was already earned, so old saves never move. Each move is picked once.
- A one-time lesson rides in that step the first time Sensei picks something.
- Tests: `ov-b1-sensei-pick` (8) and the lessons test. Phone check `docs/shots/ov-b1/sensei-pick.mjs` 80 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off.

## OV-B7 — Grown-up belt fix (2026-11-14)

- The belt screen behind the grown-up gate now shows the OV-C2 parent note: a grown-up should set the belt, not the student.
- A "Fix a mistake" button opens "Fix the belt". In it every belt can be picked, down to what the dojo's own data shows. It asks "Change the saved belt to {entry}?" with the buttons "Keep {belt}" and "Yes, fix it".
- After a fix lowers the belt, the child sees "Your belt was updated." Gear, items and levels are kept.
- A normal Save still only raises the belt. The old "can't be lowered later" line now says "If it is wrong, a grown-up can fix it here."
- Tests: `ov-b7-belt-fix` (4), plus the B-BELT and start-level tests. Phone check `docs/shots/ov-b7/belt-fix.mjs` 108 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off.
## OV-B5 — Dojo Blessing counted in runs (2026-11-14)

- The Dojo Blessing now counts Tower runs, not hours (review 8.6). Each new class date adds 5 runs, and the Blessing holds at most 10. Each counted run uses one when it starts. Test-link runs and the tutorial floor use none.
- No clock text anywhere. The Training Board shows "Blessing on for {n} more runs.", "…one more run.", or "Blessing ready for ten Tower runs." at 10. Nothing is shown when it runs out.
- A new class plays the Blessing card with "Class time helps your next five runs!", or the full line when the Blessing was already at 10 (OV-L1). The promotion card says "Dojo Blessing for your next five runs!".
- Words: `content/settings/blessing.json` (OV-C2 with the OV-L1 changes). Numbers: `BLESSING.runsPerClass` and `BLESSING.maxRuns`.
- Tests: `ov-b5-blessing` (5) and the training test. Phone check `docs/shots/ov-b5/blessing.mjs` 76 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off.

## OV-B3 — Ages 6–9 start on Guided (2026-11-14)

- A new profile in an age band listed in `content/settings/difficulty.json` `guidedStartAgeBands` (now `["6-9"]`) starts on Guided. Other ages start on Standard ("Steady"), as before.
- Standard is one tap away: Dojo Settings, then Steady. The pick sticks after a reload.
- Saves that already have a difficulty never move.
- Tests: `difficulty` (new start-band and old-save cases). Phone check `docs/shots/ov-b3/guided-start.mjs` 60 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off.

## OV-FX1 — Dojo stuck after Settings during the arrival (2026-11-14)

- Fixed: tapping Settings (or any top-row button) while the bow and arrival played, then leaving Settings after the arrival (for example For grown-ups, then Back), left the Dojo with no top row and no walking until a reload.
- A Dojo button now only acts in the mode it was drawn for, so the top row does nothing during the bow and arrival. It works again as soon as the walk-in ends.
- Music and Sound − and + buttons are at least 44x44 at every size (they were 43x44 at 667x375).
- Phone check `docs/shots/ov-fx1/settings-arrival.mjs` 44 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off. On main it fails 36 checks (stuck in `arriving`).

## OV-B6 — 12 Power-ups, OV-P5 numbers (2026-11-15)

- Four new Power-ups join the pick screen and Wind Step leaves it (OV-P5, #511), so the pool is 12: Quiet Mind (Focus fills faster), Warm Up (start every room with some Focus), Swift Strikes (Strikes use less Focus) and Iron Block (blocks stop more of the hit).
- Each has its own icon from #485 (Iron Block shows the steel arm).
- The Rooted and Flowing families are now called Guard and Speed, which the card's top stripe shows.
- OV-P5 numbers: Press the Advantage 0.4 (card text "40% harder"), Shield Breaker 12 Focus, Double Strike 0.3, Warm Up 60, Swift Strikes 7, Iron Block 0.12.
- Tests: `insight-budget` CAPS rows match OV-P5 (no Wind Step row), every family has at least 2 cards. The golden run is re-captured for the 12-card pool. The two R-CHALLENGE P5 bot-answer checks keep the 9-card pool they were measured on, frozen in `r-challenge-p5-nine-cards.json`. Rule A (the comboSpeed effect) keeps its test with Wind Step's old numbers, since the effect type stays. Phone check `docs/shots/ov-b6/powerups.mjs` 172 PASS / 0 FAIL at 844x390 and 667x375, Reduced motion on and off.
## PB-04 — Kata power slot with placeholder powers (2026-11-15)

- `content/abilities/kata-powers.json` has one power each for Basic Form 1, Basic Form 2 and Keon. All three are placeholders until Jay's list (PB-11), so they change no fight.
- A kata power is earned with its kata's teacher sign-off. The Kata card on Fighting Style shows the earned powers ("Power coming soon"), and one goes into each run.
- A final power is data only: set `status` to `final` and list its effects. The game checks it when the data loads. Only passive types are allowed (`PASSIVE_EFFECTS`), and the biggest Stance plus the power must stay at or under +12% damage.
- Kata picks saved before this (the kata id) switch to that kata's power, without the New dot coming back.
- Tests: `p-prog-e-kata-power` (new, 12), with `p-prog-b`, `p-prog-f` and `p-prog-g` updated for earned kata powers.

## LP-B1 — One Path screen (2026-11-15)

- Home now opens on one Path screen (review L1, mock #495, learning notes #490). It replaces the Gate tab, the Path card and the goals card; the Tower map was never built.
- Left: the Tower, one floor per belt, with your character on your belt's floor (▲ and ▼ scroll it). Top right: the Gate to your next belt (locks, classes sundial, Sensei's Seal). Below: "Your next class step" (the biggest card) and "Next in the game" with Enter the Tower.
- A Board button opens the Training Board (Last run, Gear, Abilities); its ◀ Path button comes back. Straight after a run or a knockout, Home opens on the Board so the run results show first.
- Players who had the old screens see "This is your Path." once over the class step; OK saves it. New players skip it.
- FAITH DOES is not on the Path yet (L5).
- Words: `content/settings/path.json` (placeholders, Content owns them).
- Tests: `lp-b1-path` (new, 13); `goals` removed; `p-menu-*` updated. Phone check `docs/shots/lp-b1/path-verify.mjs` 231 PASS / 0 FAIL at 667x375, 932x430 and 844x390, Reduced motion on and off, White and Green.

## LP-B2 — The faith layer, L5 (2026-11-15)

- The school's approved faith pack is in `content/faith/action-zone.json`, unchanged from LP-C1 (Jay-approved Nov 14), with the wall wording.
- The Path's title is now the FAITH DOES banner: one letter lights at each promotion from Yellow to Black. Tapping it opens the Faith page: the banner (each lit letter with its word and meaning), the Creed Scroll, and each verse scroll found so far with its covenant.
- A promotion ceremony is at most 4 screens: the bow, the Gate, the verse scroll (verse, covenant name large, Sensei's question), then everything new, which now says which letter shines.
- The Creed Scroll shows once, after the first class check-in (`creedSeen` in the profile).
- A freed Guardian with a line in the pack says it (only the Hearth Cook has one today).
- Tests: `lp-b2-faith` (new, 11), including the word-for-word check against the pack and `docs/faith-and-creed.md`. Phone check `docs/shots/lp-b2/faith-verify.mjs` at 667x375, 932x430 and 844x390, Reduced motion on and off.

## LP-B1b — My Path words come from data (2026-11-15)

- The Dojo tour line, the wall label (MY PATH), the Dojo button (My Path), the grown-ups hint, Home's top-level line and the promotion summary's powers lines now read `content/settings/path.json` (LP-C4, #505). The old Gate and Board strings are gone.
- Tests: `lp-b1b-path-words` (new, 3): every pointer key is used where path.json says, the old words are gone, kid lines are 8 words or fewer. Phone check `docs/shots/lp-b1b/words-verify.mjs` at 667x375, 932x430 and 844x390, Reduced motion on and off: 72 pass, 0 fail.

## LP-B3 — Class Chest every class, best-streak aura, L4 (2026-11-15)

- Every real class now opens a Class Chest, with no end: the next class piece for the Home Dojo while any are left, then one piece of Uncommon or better gear for the bag (it fills an empty slot). The old "one piece every 2-3 classes, stops at 13" is gone. No coins yet (L13).
- Arriving at the Dojo shows one card for the new chests ("3 Class Chests!"), with two drawn chests and what was inside.
- A soft gold glow around the hero, in the Dojo and the Tower, grows one ring at each step of the best weekly class streak ever (`bestStreakWeeks` in the profile). It never shrinks and nothing warns.
- The chest words and aura steps are placeholders in `content/settings/class-chest.json` for Content.
- Tests: `lp-b3-class-chest` (new, 6): 30 classes give 30 chests (one at a time or all at once), the aura never goes down, no streak-loss words in content or game code, short kid lines; `earning` updated. Phone check `docs/shots/lp-b3/chest-verify.mjs` at 667x375, 932x430 and 844x390, Reduced motion on and off: 72 pass, 0 fail.

## LP-B3b — Class Chests for classes the feed window dropped (2026-11-15)
- After a long time away, the feed only lists recent check-ins, so 20 new classes with 8 still in the window gave 8 chests (Tester note on #509). `openClassChests` now opens the larger of the new dates and the growth in the feed's `classesTotal`. Test: 10 classes, then 30 with 8 in the window, gives 20 chests, then 0, then 1.

## LP-B4 — coins and the Stage 1 looks shop (2026-11-15)
- Finished runs and Class Chests now give coins (`profile.coins`, old saves start at 0). The Class Chest card says "+150 coins for the shop!".
- A **Shop** button on the Path's top bar opens the looks shop: 12 gi colours and 8 hair colours (200 coins each, belt 1 or 2), each previewed on the hero, with the coins before and after, one tap to get it, then wear it or go back to "My color" any time. Words and colours are placeholders in `content/shop/catalog.json`.
- No real money anywhere: no billing or ads package, no money signs, no timers; coins only go down when a look is bought.
- Tests: `lp-b4-shop` (14) and `balance/coin-rates` (4 quick cells, the whole table with BALANCE=1). Phone check `docs/shots/lp-b4/shop-verify.mjs` at 667x375, 844x390 and 932x430, Reduced motion on and off.

## LP-B4b — effects and wall paint in the looks shop (2026-11-15)
- The Shop now has tabs (Looks, Trails, Pops, Dojo) and sells the rest of the Stage 1 catalog from R-SHOP 3.3: 10 walk trails, 4 dash puffs, 8 hit pops, 6 win bursts and 6 wall paints, each with a free "None" or "Plain wood". Names, prices and belts follow R-SHOP; colours and effect recipes are placeholders in `content/shop/catalog.json`.
- Effects are drawn in code (no art files): a trail behind the hero while walking (runs and Home Dojo), a puff when dashing, a pop when the hero's strike lands, a burst on Home after a cleared floor. Wall paint tints the Home Dojo's back wall.
- Looks only: effects never touch the fight (the sim hash and stats are unchanged). Caps: 24 pieces, short lifetimes, no flashes. Reduced motion shows one still picture under half a second, and no trail.
- Each item is previewed on the hero in the Shop. "Wearing" is now plain text (fixes the Tester's contrast note).
- Tests: `lp-b4b-effects` (6) and `lp-b4-shop` (15). Phone check `docs/shots/lp-b4b/fx-verify.mjs` at 667x375, 844x390 and 932x430, Reduced motion on and off (shop, a real run, the Dojo wall), plus `contact-sheet.png` of every effect and paint next to the hero. `docs/shots/lp-b4/shop-verify.mjs` is kept as history; it predates the tabs.
- Art gate fix: every effect now has a darker edge and holds full strength longer; the faint puffs, hit pops, snow and confetti trails and win fireworks are bolder (`docs/shots/lp-b4b/before-after.png`).

## LP-B5 — L7: fewer buttons in a fight (2026-11-15)
- No STANCE button in a fight; the stance is the one picked before the run. Style screen line is now "Pick your stance before you climb."
- VIRTUE shows only at full Focus, in its usual spot, with a short calm grow (none with Reduced motion). A white belt sees at most 4 buttons (3 until Virtue is ready).
- New first-time line "Your Focus is full. Tap VIRTUE!" (`lesson-virtue-ready`), once ever, counted as the session's new thing, not on the Scroll.
- Tests: `lp-b5-virtue-lesson` (3), `lessons` updated. Phone check `docs/shots/lp-b5/buttons-verify.mjs` at 667x375 and 932x430, Reduced motion on and off, four student profiles.

## FX-GREAT — the GREAT! pop no longer hides the "!" (2026-11-16)
- Jay: the big GREAT was the same yellow as the "!" warning and solid, so it blocked the view.
- Rating words (GREAT!, GREAT xN, a Virtue or Insight name, big hit numbers) are sky blue (`apps/client/src/ui/ratingWord.ts`), never the cue's gold or red, at 75% opacity with a thinner outline. GREAT! is 34 px (was 54).
- The pop picks the nearest clear spot to its usual place, off every enemy, "!" cue, the hero and the action buttons (as well as the doors, chest, Sensei's banner and room name it already avoided). Reduced motion: no grow and no drift, just a fade.
- Tests: `fx-great` (5). Phone check `docs/shots/fx-great/great-verify.mjs` at 667x375 and 932x430, Reduced motion on and off, a White and an Orange profile, with an enemy on the usual spot and a crowd of three winding up (224 pass, 0 fail).
- QA fix (#530, Tester: with the Wave 2 banner up GREAT! could sit on a "!"): placement now lets go of things in order of importance (doors and banners first, then the hero and buttons, then other words, then enemies) and never of the "!" cues. A "!" that turns up under the word later hides the word until it's clear. An older word like "Wave 2" makes way if the two would pile up. Shot check adds Wave-banner and late-"!" cases (329 pass, 0 fail; a NOTE line marks crowded cases where GREAT! touches the hero).
- Manager rule after QA: GREAT! never covers a "!". If no spot clears every cue, the rating word is skipped that time (other words, like "Wave 2", still show).

## TUT-B2 — passive practice dummies (2026-11-17)
- Plan: `drafts/planning/TUT-P1.md` beats 4-5. Rules and enemy files only; the dummies show up in a real room in TUT-B3.
- An enemy file can say `"passive": true`: it never moves, never attacks and needs no attack list, but takes hits and gives the normal Focus per hit. A passive file that lists an attack, a speed, or any fight extra (boss, shield, summon and so on) is refused. The loader also refuses a passive enemy in any room that isn't `"tutorial": true`.
- Two dummies: `practice-dummy` (40 Health, about 9 hits for a new hero) and `big-practice-dummy` (120 Health). A brand-new hero's plain attacks fill Focus to the STRIKE cost with the big dummy still at about 92 of 120, and STRIKE leaves it standing at about 57, so the kid finishes it with a few more hits. Colours are placeholders until art.
- Tests: `tut-b2-dummies` (5), including the Manager's extra test (Focus reaches STRIKE before the big dummy falls).

## TUT-B1 — falling stones in the rules (2026-11-17)
- Plan: `drafts/planning/TUT-P1.md` beat 2, stone rules (a)–(e) from TUT-L1. Rules only; the stones aren't in a real room or on screen until TUT-B3.
- A tutorial room can list stone waves under `"hazards": { "stones": [...] }`, each with its spots and `fillSeconds` (the playtest setting: 1.5 s, then 1.2 s). The loader refuses stones in any room that isn't `"tutorial": true`.
- Each drop: the red circle fills first (`stoneWarn`), then the stones land (`stoneLand`). A hero still inside stumbles for 0.8 s (`stumble`, can't move, no health change) and that wave drops again. After 2 misses the circle fills 1.5x slower and gives a safe spot to stand; the 3rd miss passes the wave anyway. After the last wave, `stonesDone`, and only then does the room count as done. Other numbers live in `STONES` (`packages/sim/src/config.ts`).
- Tests: `tut-b1-stones` (5).

## TUT-B3 — the tutorial floor on screen (2026-11-17)
- New Tower Path room (grass, path, hedges, Tower foot) with the story cards, two stone waves with the red circles, stumble stars and the help arrow, then the bow at the Tower door.
- New Training Hall with three practice dummies and the big dummy; STRIKE glows when focus is full; then swarmers. First Steps Hall keeps the Brute, DASH and Insight; vault and Keep end on the close line.
- Proof: `docs/shots/tut-b3/tut-verify.mjs` plays the whole floor as a new student with real taps, 20/0 at 844x390 and 667x375. Suite 1543, both builds OK.

## TUT-B4 — tutorial fixes from the TUT-B3 playtest (2026-11-17)
- Stones: six waves (1, 1, 2, 2, 3, 3 stones) with a calm 3.2 s pause each, about 30 s when every wave is dodged; still help after 2 misses and a pass on the 3rd. Each wave's pause lives in the room file (`pauseSeconds`).
- The vault chest shows with its tip and counts the moment it opens; the door stays shut until then.
- Success lines show alone for 1.5 s before the next tip, and play waits for that tip. No room word on tutorial doors (the boss door keeps BOSS), no combo count in the Training Hall, the Shadows! tip clears with the room, and the Brute stands still under its tip until Got it.
- Home: a saved run is offered first; on "No" every welcome reward plays as before, on "Yes" they play on the bow home.
- Proof: `docs/shots/tut-b4/tut-verify.mjs`, 58/0 at 667x375 and 844x390. No wave words in tutorial rooms.

## L16-B — staff Power Rating report, 5 rows (2026-11-17)
- The Testing screen's Power Rating has 5 rows (40/10/10/25/15); Training Points fill against 28 per belt. Player power is unchanged (the golden playRun test matches).
- Proof: `docs/shots/l16-b/power-report.mjs`, 6/0 at 844x390 and 667x375.

## TUT-B5 — arrow to the HOME door (2026-11-17)
- After the tutorial close, a small gold arrow at the top edge points at the off-screen HOME door until it comes into view. Tutorial rooms only.
- Proof: `docs/shots/tut-b5/door-arrow.mjs`, the whole floor plus the arrow checks, 68/0 at 844x390 and 667x375.

## L10-B — the Book (2026-11-17)
- A Book button on the Path opens Moves (moves plus lessons and the tutorial replay), Monsters (the Journal), Faith and Trophies (stripes and monster trophies). The Dojo's Journal and Scroll buttons and the Board's Abilities tab are gone; saves are unchanged. "Last run" is now "Last climb". The TUT-B5 door arrow has a dark outline.
- Proof: `docs/shots/l10-b/` at 844x390 and 667x375; `l10b-book.test.ts` (an old save shows the same items).

## L8-B1 — Lock becomes two groups (2026-11-17)
- Lock is now Lock (arm) and Lock (wrist), both "Coming later" on the Style screen until L8-B2. Names are placeholders until Jay picks them. Unlit FAITH DOES letters and unselected wood tabs are easier to read.
- Proof: `l8-b1-lock-groups.test.ts`; shots in `docs/shots/l8-b1/` at 844x390 and 667x375.

## L8-B2 — the Lock hold (2026-11-17)
- Lock (arm) and Lock (wrist) are live: their first rank makes a Perfect Counter hold the enemy for the length of its stagger. Held enemies can't shield; Guardians, bosses and elites are never held; a throw wins. A placeholder bronze ring shows the hold. The Board opens on Last climb after the Book.
- Proof: `l8-b2-hold.test.ts`, `l10b-book.test.ts`; `docs/shots/l8-b2/hold.mjs` 30/0 at 844x390 and 667x375, Reduced motion on and off.

## L8-B3 — Seal stages (2026-11-17)
- Seals now have stages (1 to 4 at ranks 1, 3, 6, 9). A new stage plays one evolution card after the sign-offs; a returning student sees the evolved Seals on the welcome card. The Fighting Style and the Book show each Seal's stage. Words and rings are marked placeholders.
- Proof: `l8-b3-stages.test.ts`; `docs/shots/l8-b3/stages.mjs` 52/0 at 844x390 and 667x375, Reduced motion on and off.

## L11-B1 — the seven belt Guardians (2026-11-17)
- Enemy files for the Stone Giant, River Watcher, Ember Knight, Echo Mask, Root Keeper, Storm Herald and Lost Lightbearer (base 495/17/30, two counter circles, one dash-only lane, two helpers at two-thirds health). No room uses them yet, so play is unchanged until L11-B2. Fight text is a marked placeholder until L11-C2.
- Proof: `r-bal-12-bands.test.ts` (each at its own belt), `l11-b1-guardians.test.ts`, `guard-scale-01.test.ts`.

## L11-B2a — the floor-set switch (2026-11-17)
- New `content/settings/floor-sets.json` turns each own-room floor set on or off. White Dojo and Ember Kitchens are on; the seven tier 4-10 sets are off, so play is unchanged. No rooms moved.
- Proof: `l11-b2a-floor-switch.test.ts` adds the 56 L11-C1 draft rooms in test content only: with every tier off no floor changes; turning one set on gives that tier only its 8 rooms and its Guardian and leaves every other tier alone. The golden run tests are unchanged.

## Hand-over and first-week fixes (2026-11-17, Claude Code)

- Jay handed the whole project to Claude Code. Audit of everything the bot team built: `docs/reviews/claude-overhaul-audit-2026-11-17.md` (good foundation; holes listed with status).
- Fixed: Windows line endings (16 checks failed on Windows only), the type-check error, automatic checks on GitHub, and the Class Chest gear flood (at most 5 gear pieces per visit).
- CLAUDE.md, the work board and decisions updated for the hand-over.
- 1,615 tests pass; type checks and both builds pass.
- Next: CW-3 hands-on playthrough at phone sizes, CW-4 download size. Jay creates the Apple and Google accounts.

## Jay's overnight list (2026-11-18, Claude Code)

- **Dojo hub:** training station in the Home Dojo opens the Training Board (gear, style, last climb, Enter the Tower); back returns to the dojo.
- **Town:** walk out the dojo's south door and come out of your own dojo (the grey house) in a walkable town; walk back in to go home, or into the Action Zone.
- **Equipment screen:** full-screen redesign (hero with three big slots, rarity-framed scrolling bag, item cards, Wear best).
- **Desktop:** keyboard controls with key hints, layout scales up on big screens, right-click menu off, resizing mid-fight fixed.
- **Playtest notes** for Jay: `docs/reviews/playtest-notes-2026-11-18.md` (the yellow-! problem with seven ranked fixes, and 11 other weak spots). Fixed two text overlaps found on the way.
- 1,620 tests pass; type checks and both builds pass. Copied onto `main` (the live link) with Jay's OK ("copy everything to the live link when finished").
- **Next:** talk through the playtest notes with Jay and pick the combat fixes; art clean-up (see below).
- **Art draft (not in the game):** Home Dojo v2 in `incoming-art/claude-dojo-v2/`, made in Blender 5.3 with the Art Director bot's script and style: a tatami training floor and a modelled training station. Waiting on Jay's OK before import. The bot's script needed one small fix for Blender 5 (noted in the copy).

## Training station in the top-right corner (2026-11-18)

- Jay's OK on the station art; tatami turned down. The station art replaces the code drawing and stands in the top-right corner; the dojo shows the whole room while walking.
- Fixed the art import tool deleting other packs' pages. 1,620 tests pass.

## Art review and run draft (2026-11-18)

- Reviewed the character screen, town, Guardians and the hero's run with Jay; his answers are in decisions.md (sharp spikes OK, two-phase Guardians with a big visual change, final boss keeps three forms; order: run, character screen, Hearth Cook, town).
- **New run in the game (Jay's OK):** `incoming-art/claude-run/`, a real run on the same Blender model (lean, arm pump, knee drive, flight), 12 frames at 36 fps, both bodies, swapped into `player-custom` and re-packed. 1,620 tests pass; type checks and both builds pass.
- **Next (Jay's order):** character screen mockup, then the Hearth Cook as the first two-phase Guardian, then the town.
- Character from a photo: possible later; Jay will revisit after everything else is built.

## Jay's tutorial playtest fixes and visual overhaul, part 1 (2026-11-18, branch `claude/tutorial-playtest`)

- **Tutorial:** Sensei explains the stones ("The Shadow feels you coming. It shakes the Tower!"); stones come in 5 waves (1, 3, 3, 4, 5), one always where the hero stands; the bow happens on a glowing mat in front of the Tower door, facing it, and the door only lets you in after the bow.
- **Fights:** the Opening (fix A): after a Great Counter, STRIKE glows gold for 1 s, a free finisher that knocks the enemy back (not through walls) and bumps others. Not after a ground slam. A smaller "!" (fix C); the big floating "!" only on the tutorial floor; enemies warm up in colour as they wind up.
- **Chest v2:** new Blender chest (`incoming-art/claude-chest/`, same kit and camera), coins fly out; in code a charge ring, a flash and a centre reveal card with rays and confetti ("NEW GEAR!" for plain prizes).
- **Glossy buttons** everywhere (menus and fight buttons). **Character creation redesign** (stage, tabs per part, Surprise me!).
- **Design draft:** `docs/tutorial-design.md` (full tutorial, Home Tour, First Week): waits on Jay's OK.
- 1,627 tests pass; type checks pass. Not yet on `main`.
- **Next:** restyle the remaining menus (Book, Board, Shop backgrounds and the wood frame, `woodFrame` and `WOOD` in HomeScene/theme; `p-prog-g-style-screen.test.ts` pins a WOOD contrast) to match Equipment; Jay playtests; then build the Home Tour once the design is approved.
- A stray folder `C:\incoming-art` (temporary render files from one wrong path) can be deleted by Jay.

## Jay's playtest round 2 and the Training Board overhaul (2026-11-18, branch `claude/tutorial-playtest`)

- Faster stone waves; the tutorial boss now leads to the Home Dojo and a short **Home Tour** (dojo, town, back to the Training Station); closer dojo and town cameras; the "!" badge only on Easy; a new sparkly chest sound.
- **Training Board overhaul** to the Equipment screen's violet glass look.
- **Art audit** with scores and a 10-item rework list: `docs/reviews/art-audit-2026-11-18.md`.
- 1,627 tests pass; type checks pass. Not on `main` yet.
- **Next:** Jay plays the tour and the new board on the preview; OK (or new words) for the tour lines; pick the first art rework (recommended: the tier-1 enemies).
- **Art rework item 1 done: the Shades** (new White belt monsters, sharper and 25% bigger), after three drafts Jay turned down (bright, night, Shades v1). Next art: Journal stickers and trophies to match, then the Home Dojo room and mats.

## The town redesign (2026-11-18, branch `claude/tutorial-playtest`)
- New, much bigger martial-arts town (46 x 30 tiles): wide main street, open plaza with the statue and sakura, practice yard, torii gate and garden, My Dojo and the koi pond. Rendered in Blender as separate pieces so the hero walks behind things.
- The town gets nicer with every real belt (10 stages; see decisions.md). Previews: `incoming-art/claude-town/previews/town-stage-1|5|10.png`.
- Test links: `?room=town&townstage=10&crowd=20`.
- 1,631 tests pass; type checks and the build pass. Not on `main`.
- **Next:** Jay walks the town on his phone (stages 1, 5, 10 and a crowd), OKs or changes the art; then drop the old `dojo-az-town` pack and copy to `main`.
- Nov 19: the real Action Zone (CMA Martial Arts) building is in the town at true size, rebuilt with much more detail and rendered twice as sharp. Close-up: `incoming-art/claude-town/previews/action-zone-closeup.png`. Next: Jay's OK; then maybe re-render the entrance scene to match.
- Nov 19 (later): Jay's detail fixes (logo, bench, chair, back trees), the Tower in the background behind a gate at the end of a new path, and the warm night town (7 pm-6 am, `?night=1`). Previews (day and night, stages 1, 5, 10) in `incoming-art/claude-town/previews/`. 1,632 tests pass. Not on `main`. Next: Jay's OK; night for the Home Dojo and the entrance scene if he wants it.
- Nov 19: Jay OK'd the new town ("Yes, copy to live"). Copied onto `main` (the live link) after the checks passed. The old `dojo-az-town` picture pack can now be dropped in a clean-up.

## The Action Zone inside room, v2 (2026-11-19, branch `claude/az-inside`)
- The real dojo's inside room rebuilt with much more detail from Jay's photos, over four rounds of his notes (see decisions.md). In the game as pack `dojo-az-inside` (2 pages, 1.0 MB; was 0.8 MB). Test link: `?room=dojo`.
- Fixed on the way: the see-through floor shadows were rendered as a faint haze into every furniture sprite (no trimming, 10 pages); they are now left out of the sprite renders.
- 1,632 tests pass; type checks and the build pass. Copied onto `main` with Jay's OK ("put it in").
- Jay can delete a stray test folder `C:\samples` (one picture; the safety check would not let Claude remove it).
- **Next:** night for the inside room if Jay wants it; the old `incoming-art/action-zone-dojo` inside sprites are no longer used by the game.

## The Action Zone inside room: things to do (2026-11-20, branch `claude/az-inside`)
- Belt verse board belts redrawn from Jay's photo; red box made one solid red (re-rendered and re-packed).
- New in the room: Read (creed and belt board large, X top right), Bow on and off the mat, the Star Wall throwing star game, and Train at the three bags (unlimited hits). Details in decisions.md.
- 1,641 tests pass; type checks and both builds pass. Copied onto `main` (the live link) with Jay's OK ("Yes, copy to live"), after the checks passed.
- **Next:** Jay's notes from playing it on his phone (he may redesign the Star Wall).

## Kata practice (2026-11-20, branch `claude/kata-practice`)
- Stand in the middle of the logo on the Action Zone mat: "Practice Kata" opens a menu of the katas you've reached, with a Time Trial switch. The hero bows in, takes the Open Leg Stance, and you tap the arrow, then the move, for every beat. Misses are counted with a gentle buzz, right moves get a satisfying sound, and the right button glows after two misses. Small finish card with bests. Details in decisions.md (D1 lifted).
- Beats written for Basic Form 1, Basic Form 2, Keon, and David and Goliath, from the school sheet. 1,649 tests pass; type checks and both builds pass. Not on `main` yet.
- **Next:** Jay checks the beats for the four katas and plays it on his phone; Jay sends Pinon 1–3, Nahanchi and Possi; Blender work for the real kata moves (Open Leg Stance, the blocks, Reverse Punch, Backfist, Palm Down / Spear Hand, Rear Leg Front Kick, Break the Hold).
- Jay's notes (Nov 20): menu polished (belt badge per kata, step count, gold frame, a Time Trial slider, a star for a no-miss run); Jay's terms used everywhere (Open Leg Stance, High Block, Rear Leg Front Kick, Break the Hold); new buttons Reverse Inside Block (now in Keon and David and Goliath, as the sheet says) and Palm Down / Spear Hand (waiting for a kata that uses it).

## Kata moves art draft (2026-11-20 overnight, branch `claude/kata-moves-art`)
- Researched every kata technique and the three stances (`docs/kata-technique-reference.md`, with 7 questions for Jay).
- Animated in Blender on the approved hero: Open Leg Stance, front, horse and cat stances (loops), plus Low Block, Inside Block, Reverse Inside Block, High Block, Punch, Reverse Punch, Backfist, Palm Down / Spear Hand, Rear Leg Front Kick and Break the Hold (two versions: David and Goliath step 2 and step 12). Body A rendered; previews in `incoming-art/claude-kata-moves/preview/`. Not in the game.
- **Next:** Jay reviews the previews and answers the questions; once approved, render body B, import the sheets and swap the stand-ins in `content/dojo/kata-moves.json` (the game holds each move's last frame and flips the sprite for right-side moves).
- Nov 21: Jay's notes applied (inside blocks outside to inside, sloped high block, backfist stops by the cheek, spear hand's palm-down hand tucked closer, open-leg hands further out, wider horse, Knife Hand Blocks relabelled Break the Hold, a new Break the Hold finish for step 12). Body A re-rendered.
- Nov 21 (second round): high block laid along Jay's drawing (forearm across the face, fist above the opposite eyebrow), backfist arm nearly straight, front kick redone with the standing foot planted and the kicking foot landing one step ahead. Body A re-rendered for those three.
- Nov 21 (third round): stacked-hands front kick added, and real left-leg versions of both front kicks (four kick animations in all). Body A rendered.

## Kata moves wired into the game (2026-11-21, branch `claude/kata-moves-art`)
- Kata practice now plays Claude's Blender moves (approved by Jay): Open Leg Stance, every technique, mirrored for right-foot-forward beats, real left-leg kicks, the stacked-hands kick where the sheet says "catch", and the kick's step forward. The art loads when Practice Kata is first tapped. 1,650 tests pass; type checks and both builds pass.
- **Next:** Jay plays it on his phone; body B's kata art is imported once its render finishes (until then body B students saw the hero hold the Open Leg Stance through the moves). Done: body B imported the same day.

## Kata facing fix: Basic Forms 1 and 2 (2026-11-21, branch `claude/kata-moves-art`)
- From Jay's video: steps 3 and 6 of Basic Forms 1 and 2 now go up (F) and down (B) the middle instead of right. Details in decisions.md. 1,650 tests pass; type checks and the build pass.
- **Next:** Jay plays both forms on his phone and checks the turns.

## Special turn (2026-11-21, branch `claude/kata-moves-art`)
- Jay's arrows for Basic Forms 1 and 2 are in (← → ↑ → ← ↓ ← →). The special turn after each kiai is built in Blender (draft 2, after Jay's "leg reaches first" note), rendered for both bodies, and wired into kata practice (it falls back to the plain Low Block until the art is imported). 1,651 tests pass; type checks and the build pass.
- Jay approved it with a deeper reach ("it's complete"); the final turn is rendered for both bodies and imported into the kata packs, so kata practice plays it.
- **On the live link (Nov 22, Jay's OK):** merged into `main` (pull request #548); checks and the live build passed.
- **Next:** Jay plays Basic Forms 1 and 2 on his phone (the turn after each kiai).

## Overnight playthrough and fixes (2026-11-22, branch `claude/playthrough-fixes`)
- CW-3 done: Claude played the game in a real browser on a small (667 × 375) and a large (932 × 430) phone with the new white, yellow and orange profiles: tutorial, dojo, town, board, Tower runs (white and orange floors, Hearth Cook), kata practice and Street Smarts. Notes: `docs/reviews/playtest-2026-11-22.md`.
- Fixed with tests (B-FIX): the tutorial safe spot under STRIKE, quick taps in the stick area, the tutorial bow at the door, the special turn with fast tapping (4 issues), the glowing spot missed on a big phone, the "Open the chest!" nudge, the town pointer over the sign, and the character screen (an Orange Belt, Surprise me!, Hair color).
- **Next:** Jay reads the notes, answers the Shihan/Shinan question and picks which polish items to do; then copy the branch to `main` with his OK.

## Visual overhaul (2026-11-22, branch `claude/visual-overhaul`; Jay away, nothing on `main`)
Jay's list: hero overhaul, skins for coins, shop cosmetics and effects, total-change boss phases, dojo decorations (to buy or earn). Details in decisions.md.
- **Hero v2:** chibi head, big glossy eyes, soft shading with rim light, bolder outline; every animation (base, run, kata, stance idles) re-rendered for both bodies. Before/after: `incoming-art/claude-hero-v2/preview/`.
- **Skins:** 10 outfits, 9 hats and hoods, 5 back pieces, on the same rig (belt always in front). Lineup: `incoming-art/claude-hero-v2/preview/skins_lineup.png`.
- **Shop redesign** with tabs Skins, Colors, Effects, Pets, Dojo; 10 auras (code), 6 pets (Blender), 16 shop decorations; 10 achievement trophies for the dojo.
- **Bosses:** Hearth Cook → Inferno Hearth (phase 2-3), Floor Keeper → Warden Unbound (half health), the final Guardian's three forms (rendered, not in a fight until belt 10 rooms exist). Transformation flash, embers and shake in the game.
- **Late Nov 22:** all hero v2 renders finished and are in the game (base, kata, stance idles, 48 skin packs, shop icons); tests, type checks and build pass; checked in the browser (both bodies, hairstyles, a worn hood + cape + aura + pet, the belt visible on every outfit). Branch pushed for a preview link.
- **Jay's first look (Nov 22):** the shop couldn't be reached from town, and the hero turned all white in town. Fixed: a Shop button at the top right of the town (wearing a new look reloads the town at the same spot); the night light in town (7 pm-6 am) now darkens each layer's own colour instead of replacing it, for the hero and the classmates.
- **Jay's second look (Nov 22, desktop):** the shop's big preview looked pixelated, the pets most. It was the small in-game art stretched up. Now the preview has its own art: the idle facing the camera rendered at twice the game's resolution for the hero (every face and hair), every skin and every pet (`render_stage.sh`; packs `player-{a,b}-stage`, `player-{a,b}-stage-skins`, `pets-big`, about 1.7 MB, loaded only when the shop opens). The town's Shop button is also hidden during Sensei's town tour (his bubble was covering the shop).
- **Nov 23:** Jay OK'd the overhaul ("looks good"); merged onto `main` (the live link).
- **Next (was):** Jay looks at the previews and plays the preview link; OK (or changes) for the art, names and prices; decide whether the Floor Keeper should also pause (can't be hurt) while it transforms.

## Pro shop, Hannah, selling, phrases, parties and coins (2026-11-23, branch `claude/shop-hub`)
- **Pro shop:** walk up to the Action Zone's pro shop counter for the Shop button. **Miss Hannah** stands behind it, waves, says hello and goodbye (draft lines).
- **Staff art:** Jay, Hannah and Michael rebuilt on the hero v2 model from Jay's photos (preview `incoming-art/claude-staff/preview/staff-new.png`). Hannah is in the game; Jay and Michael are ready but not placed.
- **Sell tab:** Hannah buys unwanted gear for fixed coins by rarity; worn gear stays; "Sell all Commons".
- **Town:** Say button with 15 draft phrases in bright bubbles; tap a classmate for their card; party invites both ways, party menu, party list. Tap-to-move kept. Try it with `?room=town&crowd=6`.
- **Coins:** real training pays most, then clean kata and Street Smarts, then the Tower; repeats pay full only the first few times a day; the Wish in the shop. Plan in `docs/economy.md`.
- 1,693 tests pass; type checks pass; checked in the browser at 932 × 430. Not on `main`.
- **Next:** Jay plays the preview; OK (or changes) for the staff art, Hannah's name and lines, the 15 phrases and the coin numbers; where Jay and Michael should stand; then copy to `main` with his OK. The live shared town needs the game server (a later milestone).

## Jay's Nov 23 notes, round 2 (branch `claude/shop-hub`, in progress; the usage limit stopped the session)
- Done and committed: kata coins (250 once for each kata's first clean run, 30 per clean run, 3 with mistakes); drag or tap arrows to turn the hero on the character screen; 6 new straight and wavy hairstyles (13-18) and the chest circle removed from the hero models; Hannah rebuilt on the long straight hair (connected, purple ends); Michael a bit stronger; the opening cutscene in the town (test link `?room=intro`), then the tutorial floor.
- Jay picked: the market becomes the **Street Smarts House** run by Michael; the cutscene storyboard as proposed.
- Street Smarts House: room art built and packed (`incoming-art/claude-street-house`, pack `street-house`, room file `content/dojo/street-house/room.json`). **Not wired yet.**
- **Next:** (1) check the background re-render finished (`render_nov23.sh`: every hero sheet and the staff), then run `python tools/art-import/import_art.py` for the player, kata, stage, turn, big, hair and staff packs; (2) build `StreetHouseScene` (draw the room like InsideScene, Michael from staff.json, walk-ups: lessons = Street Smarts picker, tips = safety tips card (draft words for Jay), badges = one badge per scenario by stars), add `streetDoor` to town-walk.json/town.ts and the town's door loops, let StreetSmartsScene return to the house; (3) tests, both builds, push, preview link.
- **Later Nov 23:** the re-render finished (every hero sheet, both bodies, 18 hairs, no chest patch; the staff) and all 137 hero, hair and staff packs are imported. The Street Smarts House is wired (door in town, Michael, lessons, tips, badges). 1,695 tests pass; type checks and both builds pass; checked in the browser. Pushed for a preview link.
- **Next:** Jay plays the preview; OK (or changes) for the new hairstyles, Michael's name and lines, the safety tips and the cutscene words; then copy to `main` with his OK.
- **On the live link (Nov 23, Jay: "Yes, go live"):** merged into `main`; checks and the live build passed. Jay tested everything ("everything is working good"); the blurry turn-around on desktop was fixed first.

## Grok playtest, batch 1 (2026-11-24, branch `claude/playtest-fixes`)
- Grok played as a 6-year-old, a 12-year-old and a parent; its report is in `docs/reviews/grok-playtest-2026-11-23.md`. Claude checked each claim against the code and fixed batch 1 (details in decisions.md): the live link hides the Testing screen, a harder grown-up check, invites start Off, the tap fixes, bought decorations reaching storage, and the small Home Dojo fixes. 1,695 tests pass; type checks and both builds pass; checked in the browser at 844 x 390.
- Not tested in the browser: the tutorial's door arrow tap and the steady Next button in Sensei's first tour (both need a brand-new profile's tutorial); Jay tries them on his phone.
- **Next:** Jay plays the preview; answers the defeat-screen, Mash guard and town-map questions; then batch 2 (town Home button, map and signs; coins on every run summary) and copying to `main` with his OK.

## Jay's answers built (2026-11-24, branch `claude/playtest-fixes`)
- No automatic blocking (Guided enemies 0.75 -> 0.7 to keep the white-belt target), kata Watch first and Hint, the town mini map and the door signs with pictures. Details in decisions.md. 1,696 tests pass; type checks and both builds pass; checked in the browser at 844 x 390 (Watch to "Your turn!", a hinted run paying 3 coins, the map and all three signs).
- **Next:** Jay plays the preview: a fight in Steady (no auto-blocks), kata Watch and Hint, and the town map and signs; OK (or changes) for the picture icons and the kata words; then copy to `main` with his OK. Still open: re-measure the coin table with BALANCE=1.

## Street Smarts cut scene (2026-11-24, branch `claude/street-cutscene`)
- "Lost in the store" now plays like a cut scene in a Blender store with Blender people (Mom or Dad, a worker and cashier in blue vests with name tags, a shopper, a stranger). About 20 short lines instead of 35, no Next taps: it stops only for 3 questions and 1 tap-a-person moment. Jay's round 2 script. Details in decisions.md.
- 1,699 tests pass; type checks and both builds pass; checked in the browser at 844 x 390 and 667 x 375 (the whole lesson, a wrong answer and its retry, the stranger and cashier taps, Skip on a replay, the end screen).
- Jay played it: add 3-4 aisles, "everything else is good to go". Four numbered aisles added (checked in the browser).
- **On the live link (Nov 24, Jay: "Yes, go live"):** merged into `main` after bringing in Tool Belt stage 1; 1,739 tests, type checks and both builds pass.
- **Next:** Jay's OK of the Street Smarts art stands; the next Street Smarts lessons can use the same cut-scene format (each script still needs Jay's approval).

## Tool Belt, stage 1 (2026-11-24, branch `claude/tool-belt`)

**Done**
- Jay's damage shift: auto attack 0.6x Power (was 1x), Great Counter 3.5x (was 2x). Guided counter window 14 ticks (was 10) to keep the white-belt Guided target.
- Design and plan: `docs/superpowers/specs/2026-11-24-tool-belt-design.md`, `docs/superpowers/plans/2026-11-24-tool-belt-stage-1.md`. Jay approved the stage 1 words (`drafts/content/tool-belt-stage-1.md`).
- Tools for self-defense #1–15 (`content/abilities/tools.json`): each fires from a player action, waits its cooldown, and shows "#n Name!". Pockets: 3 + 1 per kata, at most 10. Sensei's Pick fills them; old saves turn their Seals into tools once.
- KATA button with Kiai! (Basic Form 1), Four Corners (Basic Form 2), Iron Wall (Keon) (`content/abilities/kata-signatures.json`).
- Tool Belt section on the Fighting Style screen, New tool card, Sensei's two lessons, no Seal words left for players.
- All tests, type checks and both builds pass. Checked in the browser: KATA button and Iron Wall, tool callouts after a Great Counter, the Tool Belt screen.

**Next**
- Jay plays the preview: OK (or changes) for the feel, the numbers, and the words Claude wrote (listed in decisions).
- Stage 2 (green to brown): tools #16–40 with the Injured status, kicks 4–7 and the second kick button, kata moves for David and Goliath, Pinon 1–3, Nahanchi, Possi. Content draft first.
- New Blender art for the kata moves and kicks (stand-in motions for now).
- Cleanup later: remove `kata-powers.json` and the Seal evolution words once old saves no longer need them.
- **Copied to `main` with Jay's OK (Nov 24):** the live link now has the Tool Belt, the KATA button and the damage shift.

## Story Chapters, stage 1 (2026-11-24, branch `claude/tutorial-overhaul`)
- Jay asked for a full tutorial overhaul: every system explained, a story with a hook, cut scenes, digestible pacing. He approved six play-paced chapters (details in decisions.md).
- **Built:** the chapter rules and saving (tested); the opening cut scene now has the hook (a light piece falls to the hero); Chapter 1's new ending (the Masked Shade takes the light piece in the Keep, Skip works); the home stop goes straight to the Training Station; the chapter card; **Chapter 2** (the Shades' mess cut scene, sweeping, decorating, Look, then Gear, Wear best and the Book on the Training Board).
- 1,774 tests pass; type checks and both builds pass. Checked in the browser at 844 x 390: the chapter card, the whole of Chapter 2 including resuming after a reload, Chapter 1's ending cut scene and Skip. Not played end to end in the browser: a brand-new player's full tutorial floor into the new ending (the pane was hidden, which slows the game's clock).
- Note: another session shared this folder for a while; commit 4eadffec (Street Smarts lessons 2-5) is that session's work and it will bring it to `main` itself.
- **Next:** Jay plays the preview: OK (or changes) for the story, the Masked Shade stand-in and the chapter words. Then stage 2: Chapters 3 (Tool Belt) and 4 (the town and the Action Zone).
## Street Smarts lessons 2-5 (2026-11-24, branch `claude/street-lessons`)
- Four new lessons, each a cut scene in its own Blender place, with Jay's approved scripts:
  - Candy at the park;
  - A ride from the bus stop;
  - Picked on at recess;
  - A new friend online.
- New people (crossing guard, teacher, three kids), a car that drives in and away, new pop-ups (a "NO!" bubble, chat messages, a ball, candy), and a two-column lesson board in the Street Smarts House.
- 1,765 tests pass; type checks and both builds pass.
- Checked in the browser at 844 x 390:
  - all four places;
  - wrong answers and retries;
  - every tap moment;
  - the end screen;
  - the "Who's home with you?" question, and its skip on the playground.
- Not checked in the browser: the new lesson board (the preview pane ran too slowly to walk to it). Jay looks at it on his phone.
- This folder was shared with the tutorial session, and one commit landed on its branch by accident. The work moved to its own folder (`../Dojo-game-street`), and the tutorial session was told.
- **On the live link (Nov 24, Jay: "add it to the live game").**
- **Next:** Jay plays the five lessons on his phone. He can change any words or art, and answer the three check questions in decisions.md.

## Nov 25: the Bible and the prayer menu (branch `claude/prayer-bible`)

- A Bible lies in the middle of the red box in the Action Zone. Standing by it on the mat (or tapping it) shows a Pray button.
- The prayer menu: the note about what prayer is and is not on top, seven prayers to pick under it, each shown large with Back and Read to me. Jay approved the words (details in decisions.md).
- 1,770 tests pass; type checks and both builds pass. Checked in the browser at 844 x 390 and 667 x 375: the Bible on the box, the Pray button, the menu, a prayer, Back, the X. A tap on the Bible started the hero walking to it; the walk was not watched to the end (the preview pane was hidden, which slows the game's clock).
- **Next:** Jay tries it on his phone: OK (or changes) for the Bible picture and the menu; then copy to `main` with his OK.
- **On the live link (Nov 25, Jay: "add it to the live game"):** merged into `main` with GitHub's checks green. Going live is also his OK for the Bible picture; he can still change it.
- **Lord's Prayer (Nov 25):** added on the branch as the eighth prayer (King James wording). 1,770 tests, type checks and both builds pass; checked in the browser at 667 x 375 (the eight buttons, the full prayer on one screen). **Next:** Jay confirms the wording, then it goes on `main`.
- **Lord's Prayer on the live link (Nov 25):** Jay chose the "trespasses" wording; merged into `main` with the checks green. The prayer menu now has eight prayers.

## Nov 25: coin table re-measured (GP-6, branch `claude/coin-table`)

- Ran the whole coin table (`BALANCE=1`) after Jay's Nov 24 changes (no automatic blocking, the damage shift, the Tool Belt) and wrote the new numbers into `packages/sim/test/balance/coin-rates.test.ts`. The test now also prints the table, which makes the next re-measure easy.
- Players who win (the "newer" and "careful" bots) still earn about 101 coins a run everywhere. The rules still hold: every cell is at least 60, and the highest is at most 2x the lowest (about 1.7x).
- **Finding for Jay:** the "masher" bot (taps attack nonstop, never counters) now loses almost every climb, **even on Guided** (about 61 coins, which is nearly just the 60 for playing). On Nov 24 it earned 91–99 on Guided. The "kid" bot (a new player who sometimes counters) still does fine on Guided (85–94) but loses most Standard climbs (about 62). No numbers were changed: whether Guided should forgive a little kid who only mashes is Jay's call. One option, if he wants it, is to bring back a small automatic block on Guided only.
- **Follow-up (Jay, Nov 25: "Yes, add it"):** the automatic block is back on Guided only (until 3 Great Counters in a room), and Guided monsters are back at 0.75 Power. Guided coins re-measured: kid 96–100, masher 82–89. Standard and Challenge are unchanged. Also fixed a type-check error in the first commit on this branch (the table printout). All tests, type checks and both builds pass. Jay can feel it on his phone on Guided: tapping attack nonstop now blocks some hits again.
## Nov 25: download size (CW-4, branch `claude/download-size`)

- Measured a fresh build: 235 MB in all (art 225 MB, sound 7.5 MB, code about 2 MB). Report and ideas to shrink the phone app: `docs/reviews/download-size-2026-11-25.md`.
- **Fixed:** every Tower climb loaded every belt's monster art (about 30 MB). Each room now loads only its own monsters, what they call in or split into, and a boss's later forms (`apps/client/src/art/enemyPacks.ts`). A white belt now skips about 21 MB of Orange art. A new test checks that every room has the art for every monster it can show, at every health.
- All tests, type checks and the build pass. **Not checked in the browser:** the app window was minimized, so the preview couldn't draw. Jay climbs once on his phone to make sure every monster still shows.
- **Next (Jay decides):** the phone app would be about 235 MB. The report suggests packing the art a little smaller first (Jay compares on his phone), then downloading extra looks on first use once the server exists.
## Nov 25: tutorial branch caught up with main

Street Smarts lessons 2-5 were built on this branch, then moved to `main` and fixed there, so the two copies clashed. Merged `main` into `claude/tutorial-overhaul`, keeping `main`'s newer copy of every clashing lesson file (10 files). The tutorial chapters are untouched. All tests, type checks and both builds pass, and the branch now merges into `main` with no clashes. **For the tutorial session:** the main project folder still has unsaved edits to 7 Street Smarts files; they are an older copy of what is now on the branch, and git will refuse to update that folder until they are thrown away (`git checkout -- <files>`, then `git pull`).

## Nov 25: The Story of the Light, version 2 (draft)

- Reviewed Jay's story for holes and thin spots; wrote `docs/story-of-the-light-v2.md` with every change marked and a table of 16 patches.
- Jay answered six questions (see decisions.md). Added Mara's forgiveness in the town square, Eli's folding-chair joke, and the 30 notebook pages.
- **Story approved in full (Nov 25).** **Next:** the game's story words are updated to match (Shade becomes Shadow, the masked figure becomes Eli).

## Nov 25: Basic Form 1 polish (kata practice)

- Basic Form 1 now counts its 20 moves as 20 steps ("Step 5 of 20"), one move per step (Jay).
- Moves 5 (right to up) and 13 (left to down): tapping the arrow turns the hero into a Cat Stance facing the new way; the Low Block then steps out into the front stance (new `pivot` field on a kata beat, using the existing `stance_cat` art).
- Tests, type checks pass. Not seen in the browser (the preview pane stayed black); Jay checks on his phone.
- Fixed: after the special turn (moves 9 and 17), tapping the next arrow showed the hero facing down for a moment. The held end of the turn was drawn from the old direction; it now holds the Low Block's own end pose and turns from there.

## Nov 25 (afternoon, Jay away): Story v2 words and Yellow Guardian ideas (branch `claude/tutorial-overhaul`)

- **Story v2 words in the game:** the opening cut scene, the Chapter 1 ending (Eli instead of the Masked Shade) and Chapter 2's opening now use Jay's approved lines (details in decisions.md). All 1,775 tests, the type checks and the build pass. Not seen in the browser (the app window was minimized, so the preview couldn't draw).
- **Yellow Guardian:** Yellow has no floors or boss of its own (Yellow belts meet the Floor Keeper again). Three ideas for Jay in `docs/yellow-guardian-ideas.md`: the Sun Gardener (the old draft, cheapest), the Loom Keeper (Claude's pick: it leads into the blanket scene), the Lamplighter (fight beside Sensei's light; the most work). Nothing built.
- **Other branches today:** `claude/download-size` (CW-4) and `claude/coin-table` (GP-6). Each has its own progress note.
- **Not done:** the beta-readiness playthrough. It needs the preview to draw, which needs the app window open. Placeholders still in launch content: the stance sign-off ids (wait on Nic's real ids), Jumping Spins and Butterfly Flow numbers, the Class Chest card, the shop's look names, the Seal evolution card, the home tour words and the Guardian room zoom.
- **Next:** Jay plays the preview (SC-1 plus today's words), picks a Yellow Guardian, and decides about the button-masher on Guided (see the coin-table note).
## Nov 25: Yellow Guardian picked (branch `claude/yellow-guardian`)

- Jay picked the Loom Keeper. Wrote its full version for his OK: `docs/yellow-guardian-loom-keeper.md` (look, fight, numbers, every line, build order). The tailor's name ("Miss Ada" draft) and faith tie-ins are his call.
- **Next:** on Jay's OK, build the two new attacks, the boss with a code stand-in, the Yellow floors' 7 rooms, then balance; the Blender model after that.
- **Built (same day, Jay: "Yes, build it"):** the thread and cloth attacks in the game rules (with tests that they always warn and can always be escaped), the Loom Keeper, the 8 Sunrise Garden rooms (switched on for Yellow), the warnings drawn in the game, a grey-lilac stand-in body, and bots that dodge the new attacks. Typical Yellow bots beat it 60 out of 60 times on Guided and on Standard, taking little damage. The fight takes about 12 seconds, between the Floor Keeper (12–13 s) and the Hearth Cook (about 14 s). Changes from the plan are listed in decisions.md (health 490, cloth 1.8 tiles past the hero, two Swarmer waves). 1,786 tests, type checks and both builds pass.
- **Not checked in the browser:** the app window was off screen, so the preview couldn't draw. Jay plays it on the branch's preview link.
- **Next:** Jay plays a Yellow climb (pick the Yellow belt test student, then climb, or use `?room=y-weaving-loft` to start in the loft). Then the Blender model for his OK, the Journal trophy, and the tailor in town with the story chapters.
- **Merge note:** `claude/download-size` moves the monster art lists out of `apps/client/src/art/tiers.ts` into `enemyPacks.ts`. When both branches meet, the Loom Keeper's art lines move with them, and that branch's test checks every room has its art.
- **Blender art built (Jay: "Yes, start it"):** both forms rendered (every animation, 8 directions), imported and in the game on this branch, replacing the stand-in. Review sheet: `incoming-art/claude-guardians/loom-keeper/review-sheet.png`. All tests, type checks and both builds pass. Not seen moving in the game yet (the preview pane couldn't draw). **Next:** Jay's OK on the art (or changes), then the Monster Journal trophy (YG-3).
- **Torn form v2 (Jay, Nov 25: "the 2nd phase isn't enough of a shift"):** the coat is much shorter and ends in a long fringe of two-part ragged strips (plus strips hanging from the sleeves); seven big holes with dark torn edges and light glowing through (front, sides, back) and a tear in the hood; the stitches split into thick lines of light with cracks; three rings of gold sparkles, ten big star sparkles and a ring of gold on the floor. The torn pack is now 14.3 MB (was 9.5) because the sparkles make every frame bigger; it loads only in the Weaving Loft. Waits on Jay's OK.
- **Redesign built (Jay, Nov 25: "this definitely should not feel like the same fight"):** see decisions.md. New engine rules, the new Loom Keeper and Spool Peg files, a loft with no Swarmers, the flying spool, sticky threads on the floor and a spool symbol on the boss bar in the game, bots that go for the pegs, and new Blender animations (drift, throw, weave, cloth fling, loom, dizzy tumble) for both forms. All tests, type checks and both builds pass. The two art packs are now 10 MB and 17.6 MB (more animations); they load only in the Weaving Loft but add to the phone app (see the download-size report). Not seen moving in the game (the preview pane could not draw).
- **Spool Peg art (Jay: "create the real art"):** built in Blender, rendered, imported (0.3 MB) and in the game, replacing the gold dummy. All tests, type checks and both builds pass. Waits on Jay's OK.

## Nov 25: everything to the live link (Jay: "push everything through to live; anything we don't like we will tweak")

- Merged into `main`: `claude/coin-table` (Guided automatic block, coin table), `claude/download-size` (rooms load only their own monster art), `claude/tutorial-overhaul` (Story Chapters stage 1, Story v2 words, kata polish), `claude/yellow-guardian` (the Loom Keeper, Sunrise Garden floors, Spool Pegs).
- One overlap fixed: the Loom Keeper and Spool Peg art entries moved into `art/enemyPacks.ts`. The Yellow coin cells were re-measured on the new floors. 1,808 tests, the full coin table, type checks and both builds pass on the merged code.
- **Next:** a Grok bot plays the whole game through to Orange on the live link and sends its report; then tweaks from it and from Jay's phone play.

## Nov 25 (evening): round 3 playtest, first fix (branch `claude/loss-reward`)

- Read Grok's round 3 report (Mia, Jordan, Sarah). Same top quit risk as round 2: dying in the first real Tower room for "+0 XP." Found the causes of two new bugs: the tidy-up counter also counts scuffed mats and crooked racks (not only dust), and nothing marks them, so Chapter 2 stalls at "3 left." The town Tower gate is scenery, not a door; you enter the Tower from the Training Board.
- **Built (Jay: "Small reward on loss"):** a lost run pays +6 XP (+12 for new players), and the Last climb scroll shows a gold Coins tile (+60 for a loss). Details in decisions.md. All tests, type checks and the build pass. Seen in the preview: a Room 1 loss shows +60 Coins and +12 XP.
- **Next:** Grok's Orange belt report, then one batch: tidy-up fix, a Tower gate that works, ghost text on reward cards, ask for a name, Next button that stays put, the faith heads-up line on the grown-up screen (and Jay's call on play-time defaulting On).
- **Live (Jay, Nov 26: "Push live now"):** `claude/loss-reward` merged into `main` after its checks and preview build passed.

## Nov 26: Grok's Orange belt report, fixes (branch `claude/playtest-r3`)

- Read the report (`docs/reviews/` copy to come; original sent by Jay). The bot never reached a boss (best run: 2 of 8 rooms on floor 2), mostly because a belt set in Settings leaves the character at Level 1 and it mashed keys. Jay approved fixes 1-10, except KATA (5), which he wants to talk through first, with what each kata's signature move gives.
- **Built here:** E, Space or Enter bow at the Tower door; a new belt starts a fresh Last climb scroll ("New belt! Your Yellow Belt climb starts here."); promotion coins show inside the ceremony at the Board too (they used to wait for the dojo, which looked like a reload); the dojo loads the Board's pictures in the background, so the Board opens without a black pause (and a "Loading..." line if anything is still coming). Seen in the preview with a Yellow promotion. All tests, type checks and both builds pass.
- **In two other sessions, each on its own branch (Jay asked for parallel sessions):** VIRTUE clarity, one-tap doors after a room and the floor name on the fight screen (`tower-hud-fixes`); town signposting to the Training Board and a wave-3 balance check (`town-wave3`).
- **Next:** check both sessions' work, then Jay's preview test and OK for `main`. Jay's calls still open: the Orange card's heading over Romans 3:10, and whether a Settings belt switch should bring typical levels with it. KATA talk.
- **Live (Jay, Nov 26: "Yes, put them live"):** `claude/playtest-r3`, `claude/town-wave3-ec3960` (town map labels and tap-to-walk, Sensei's call home, wave-3 check: no spike, rooms unchanged) and `claude/tower-hud-fixes-f2706f` (VIRTUE always in its spot with a "Fill Focus" hint, one-tap doors, "Floor 2 · Sunrise Garden" on the HUD) merged into `main`. 1,825 tests, type checks and both builds pass on the merge; town map and fight buttons checked in the browser.
- **Three big task lists running (Jay, Nov 26):** this session: round 3 leftover bugs and a full beta check; session `town-wave3`: phone-app readiness (beta web link built but unpublished, phone check, download-size options, Kids/Families rules check); session `tower-hud-fixes`: the Green belt Tower floors (switched off) and three Green Guardian ideas.

## Nov 26: Motion test (branch `claude/motion-test`, throwaway)

- **Why:** Jay feels the movement, mostly the enemies' movement and attacks, isn't "premium" yet. Mixamo was looked at and ruled out for enemies (it only animates human-shaped characters; our Shades aren't). Jay's four reference videos (all side-view pixel art) showed that the feeling comes from a world that's always moving, big readable wind-ups and impact.
- **Built (visual only, on only with `?motion=new`):** every enemy leans back and crouches through its wind-up, shivers in the Counter window, snaps forward with a stretch when the attack lands (dust puff and a white motion arc), then springs back; when hit it is knocked back and squashed, then wobbles back (dust on heavy hits); it bounces as it walks and breathes when standing. Tower rooms get slow light shafts, faint floor mist and drifting specks of light. Nothing in the rules package changed: warnings, hit areas and timings are exactly as before. Reduced motion turns it all off. `apps/client/src/fx/motionTest.ts`, `fx/roomLife.ts`.
- All tests, type checks and both builds pass; checked in the browser (wind-up, lunge, hit and walk poses measured frame by frame).
- **Next:** Jay compares the preview link with and without `?motion=new` on his phone. If he likes it: tune the amounts, decide which parts become the real game, and consider re-posing the enemy wind-up/attack animations in Blender with more frames.
- **Round 2 (Jay, Nov 27: "getting better"; a small dust effect at the end of the Brute's swing; every attack a "reach for the sky and slam down", each shadow with its own wind-up):** wind-ups are now a quick crouch, then a lift with a tall stretch (held and trembling in the Counter window), then a hard slam that squashes flat and throws a small dust ring along the floor. Four styles: heavy (Brute, Stone Giant, Floor Keeper, Root Keeper, Shield, Big Dummy: big slow lift, leans back), hopper (Bopper, doughs, Swarmer, Spool Peg, Ladle Lobber, Rolling Pin: bounces up in hops), spinner (Spark Sprite, Storm Herald, River Watcher, Lost Lightbearer, Echo Mask: floats up with a twirl), reacher (everyone else: stretches tall, leans far back, chops down). Still visual only. Also fixed: the squash no longer cancels an enemy's left/right mirroring. Tests and type checks pass; the Brute's lift and slam were measured in the browser.

## Nov 27: Hero motion and a sharper hero sample (branch `claude/motion-test`)

- **Jay:** the Brute is "about good"; the hero looks pixelated next to it, wants a smoother look, more detail on the uniform, and a run (and the other animations) with more life.
- **Why he looks blockier:** the White belt monsters were redrawn with twice the pixels on Nov 18 ("sharper and bigger"); the hero never was, so the phone stretches half the detail. **Why the run is stiff:** arms locked in a guard across the chest, an upright body, almost no bounce.
- **Built in code (only with `?motion=new`):** the hero leans into the run, squashes softly on each step with a little dust, crouches on setting off, skids on stopping (leans back, dust forward), breathes when standing, stretches on the dash (with a dust burst), pulls back then snaps forward on STRIKE and the Perfect Counter punch, flinches back when hit, and pops bigger on a Perfect Counter. Also fixed for enemies: the squash keeps their left/right mirroring. Tests and the build pass; run, skid, breathing and dash measured in the browser.
- **Blender sample (not in the game):** `incoming-art/claude-hero-v3/` (scripts `source/hero_v3.py`, `source/run_sample.sh`, `source/make_compare.py`). A copy of the v2 hero with a livelier run (more lean, bigger bounce, arms pumping at the sides, stronger shoulder twist, head bob a beat behind), belt tails driven to flap with the steps, darker cuffs and trouser hems, a clearer crossed collar, rendered at twice the pixels (256x320 frames). A smoothing pass (subdivision) was tried and made the limbs puffy, so it's off. Side-by-side: `sample/hero_run_compare.gif`.
- **Coordination:** session "Opening cutscene and hero light polish" is adding a 'tuck' animation to the v2 hero blends and will rebuild the player atlases via approved.json. If Jay approves v3, the full re-render must start from their committed blends (so 'tuck' is kept); message that session first.
- **Next:** Jay's verdict on the code motion (phone) and on the sample. If yes: apply v3 to both bodies and every layer (hair, outfits, hats, faces, kata, stances, stage), re-render at 2x, re-import, and weigh the download size.
## Nov 27: opening cutscene polish and the tutorial freeze (branch `claude/intro-polish`)

- **Built (Jay: the Shades look awkward, the light is jumpy and should be held, the hero runs on during tutorial text):** the Shades hop out of the treeline, walk at an even pace and go into the real Tower door with a dark puff; the light piece floats down into the hero's hands and moves smoothly with him; while a tip or menu pauses the Tower, the hero and monsters stand idle. Type checks and 1,825 tests pass; checked in the browser (Shades reach the doorway, the shard sits at the chest, the hero switches from walk to idle when paused).
- **Then (Jay: the shard on his stomach looked strange; chose "A, tuck into gi"):** a new Blender animation, `tuck` (36 frames, 12 a second): he looks up, catches the shard, looks at it at chest height, tucks it into his gi at the lower chest, pats it, and walks off with empty hands. Lowered once after Jay said it looked like eating it, then approved. `add_tuck.py` adds the shard bone, the `prop-shard` layer and the animation to both hero blends; `render_intro.sh` renders it facing the camera only, every face and hair, into `sprites-intro/`. The import keeps a one-direction animation as one row (the game already uses one row for every direction). The code-drawn shard is gone from the cutscene; the town plays the tuck through a new `heroAct` hook, then walks him to the Tower.
- **Next:** Jay plays the preview link; OK for `main`. The Mixamo session (hero v3) starts from these blends if Jay picks v3.

## Nov 27 (later): Hero v3 is in the game (motion test branch)
- **Jay approved hero v3** after a second take on the run: upright like a real jogger, calmer arms, keeping the sway and head bob. See docs/decisions.md "Hero v3".
- **Every hero sheet was re-rendered** (`incoming-art/claude-hero-v3/source/render_v3.sh`, about 7 hours): both bodies, 18 hairs, 6 faces, all skins, kata, stances, the intro tuck and the shop stage. Built on the intro session's blends (tuck and shard kept).
- **1.5x sharper, same size on screen:** the hero packs carry `"res": 1.5` and the game draws them at 1/1.5. Hero art went from 157 MB to 287 MB (all art: 382 MB). One player's own hero load went from about 5 MB to about 10 MB. The download size needs watching before the app milestone; outfits and hairs could later be downloaded only when worn.
- Checked: tests, type checks and build pass. In the browser the hero is the same size, sharper, and jogs upright.
- **Next:** Jay tries it on the test link. If he likes it, merge `claude/motion-test` into `main` (with his OK). That also brings in `claude/intro-polish`, which was merged into this branch.
- **Then (Jay: the light should light up everything around the hero and restore colour):** at the catch a warm bloom spreads around the hero with a ring of light, the town's colour washes back and the petals fall again; as the shard is tucked the bloom draws in to his chest with a small flash, and a soft glow stays on him as he walks to the Tower. Code only, no new art.
- **Next:** Jay plays the preview link; OK for `main`. The Mixamo session (hero v3, approved) is redrawing the hero from these blends, including the tuck.

## Dec 2: full playtest (branch `claude/motion-test`)

- Played a brand-new White belt from the first screen through the tutorial, the home welcome, the first real climb, Chapter 2, the town and one Street Smarts lesson. Report: `docs/reviews/playtest-2026-12-02.md`.
- **Six must-fix holes before the beta:** the boss's treasure cards play on top of the Chapter 1 ending; Chapter 2's tidy-up stalls (racks and mats count, Sensei only mentions dust); the tutorial stops after Chapter 2 (Chapters 3-6 not built); every kid is "Sam T." (no name screen); the COUNTER button slides off its spot when tapped very fast; the vault's two treasure cards overlap.
- Also: Street Smarts' right answer is always the first button; nine upgrade ideas inside the launch scope.
- Nothing in the game changed. **Next:** Jay picks which holes and upgrades to fix first.

## Dec 3: smooth stones and tutorial loot (branch `claude/motion-test`)

- Falling stones on the Tower Path now drop smoothly with a growing shadow and a dust landing. Tutorial chests give 3 set items (Everyday, Special, Special; no Rares). Everyday reveals are warm white, not gold. All tests pass.
- **Drop check on real climbs (400 simulated White belt climbs, Standard):** a strong player finds about 14 items a climb (about 4.5 from enemies, 4 from S grades, 1 from bells, 4.5 from chests) and a Rare or Epic in 9 climbs of 10. A struggling kid finds about 1.4 items and a Rare about every 5 climbs. Rares feel common for good players; waiting on Jay's call before changing anything.
- Jay is re-planning the tutorial's flow in another session.

## Dec 10: smooth motion sample from Jay's videos (branch `claude/drill-anim-fixes-4b598a`)

- **Jay:** the hero's kicks, punches and blocks are boxy and jerky; they must be smooth and accurate because students copy them. He filmed self-defense #1-15 slowly (three videos, kept on his PC only) as the reference to map and correct the drill moves.
- **Why they were boxy:** each move was 2 or 3 typed-in poses joined by straight lines, the whole body starting and stopping together, about 10 pictures at 20 a second.
- **Built (sample only, not in the game):** Self-Defense #1 made from Jay's video: a free joint-tracking tool (MediaPipe, on his PC, outside the repository) follows his body, then a Blender script cleans it, removes the pauses, scales it to the hero and keys every frame at 30 a second. Review page: `incoming-art/claude-smooth-motion/preview/defense-1-compare.html` (now beside new, slow motion buttons). Notes in that folder's README.
- **Next:** Jay's verdict on the sample (look, speed). If yes: map #1-15 from the videos, list every difference from the drill art for Jay to confirm, then make all 15 (split into tap steps, both bodies, all facings) and decide the download size. Kick combos, kata and the Tower moves need their own videos or a hand pass with the same rules.

## Dec 10 (later): all 15 self-defense techniques mapped from Jay's videos (branch `claude/drill-anim-fixes-4b598a`)

- **Jay on the #1 sample:** "so much smoother"; map all 15. Two notes: too much head movement and hunch in the double punch, and the strikes look weak (he did not hit hard in his kitchen). He asked whether he must re-record at full force: **no**, power is tuned in the script.
- **Fixed:** the head stays level and on target while hips and shoulders turn; leans are capped; marked strikes start slow, land fast, stop dead for 3 pictures at full reach, and punches start from the hip.
- **Built (test pictures only, not in the game):** #1-15 from the three videos, body A, two views. Review pages: `incoming-art/claude-smooth-motion/preview/index.html` (and `build/index.html` with Jay's video beside each, on his PC only). Strike times and open hands are in `source/techniques.json`.
- **What the videos show that the drill art does differently (Jay to confirm on the pages):** #1, #2 and #15 turn to the side for the double punch and use one hand to parry and the other to block; #5 is #3's mirror of the drill art (right-arm block, turn to the left, left back fist); #6's three strikes are all the right arm; #13's side kick and #14's spin kick are the left leg.
- **Weak spots:** the kicks in #13 and #14 look low on the short-legged hero; strikes straight at the camera move less than they should; #6's strike up under the chin cannot go above the big head.
- **Next:** Jay reviews the 15 pages. Then: tune from his notes, split each into tap steps, both bodies, all facings, real renders, partner timing, and decide the download size. Kick combos, kata and Tower moves still need videos or a hand pass.

## Dec 11: weak spots fixed, one viewer for self-defense 1-15 and kick combos 1-3 (branch `claude/drill-anim-fixes-4b598a`)

- **Jay:** fix the weak areas, then send a way to view self-defense #1-15 and kick combos 1-3. He will record the first three kata next so they can be mapped the same way.
- **Fixed:** arms aimed at the camera are made whole in depth (the tracker flattens depth), so those strikes reach fully; a kicking leg is driven right out and never leaves the hip; #13's side kick peaks at chest height and #14's spin kick as high as the hero's leg allows; a hand over the head comes out in front of the face (#6's strike under the chin).
- **Viewer:** `incoming-art/claude-smooth-motion/preview/all-moves.html` (one file, no video in it): each technique's drill art beside the new version; kick combos 1-3 show the drill art only, because there is no video of them yet.
- **Not fixed:** open and closed hands are still marked by eye (the tracker cannot tell them apart). Kicks aimed at the camera look short in the two test views.
- **Next:** Jay's notes on the 15. Map the first three kata when his videos arrive; kick combos need a video too. Then tap steps, both bodies, all facings, real renders, partner timing, download size.

## Dec 11 (later): Jay's notes on all 15 worked through (branch `claude/drill-anim-fixes-4b598a`)

- **Jay's notes (Dec 11):** #1 good to go. #2 cross-leg footwork broken. #3 and #5 messy at the start (the hand should be by the ear with the elbow out); #5's left arm broken at the end. #4 left arm broken in the double punch. #6 left elbow wild after the wrap, right fist lost going up and across. #7 keep the left arm still after the wrap. #8 and #9: the LEFT foot steps forward (the art showed the right foot stepping back). #10 look at the back fist. #11 and #12 look at the person on the ground after the sweep. #13 the second kick is a side kick: chamber, then straight out the way the inside kick went. #14 leg motion a bit messy. #15 feet land apart. Kick combo 1 good; 2 and 3 boxy, he will send a video.
- **Fixed (details in `incoming-art/claude-smooth-motion/README.md`):** planted feet are now found from the picture, which fixed #2, #8 and #9; #15's last stance is set apart; straight punches at the camera get their depth from the arm's length (#4); pins hold the fist by the ear (#3, #5) and keep the left arm still after the wrap (#6, #7); #6's hook stays in front of the chest and its elbow finishes at the chest; #5 ends before Jay relaxed his arm; the head looks at the back fist (#10), the person on the ground (#11, #12) and the side kick's target (#13); #13's side kick chambers and shoots straight out; #14's inside kick had a moment where the tracker lost the blurred foot, now bridged smoothly.
- **Checked** by still pictures and numbers at each noted moment, not by watching playback: Jay judges the motion. Viewer rebuilt: `incoming-art/claude-smooth-motion/preview/all-moves.html`.
- **Next:** Jay's second look. His videos of kick combos 2 and 3 and the first three kata, mapped the same way.

## Dec 11 (night): kicking legs in #13 and #14 (branch `claude/drill-anim-fixes-4b598a`)

- **Jay:** everything is much better; only #13 and #14 need another look: the leg looks awkward and strange as it moves, not smooth like the arms.
- **Found:** the video is blurred where a kick is fastest, so the tracker read a bent, wobbling knee (46 to 90 degrees of bend at the top of #14's inside kick, where Jay's leg is straight), and the knee flopped round when the leg pointed forwards. #13's side kick never fully straightened and unfolded in two pictures.
- **Fixed:** the three swinging kicks (#13 inside kick, #14 inside kick and spin kick) hold the leg straight through the fast part and move more evenly; the side kick ends with a straight leg, chambers less tightly and thrusts over more pictures. Details in the smooth-motion README.
- **Checked** by knee-bend numbers and still pictures of every frame of each kick; playback is Jay's to judge.
- **Next:** Jay's look at #13 and #14. Then his videos of kick combos 2 and 3 and the first three kata.

## Dec 12: kick combos 1-3 from Jay's videos (branch `claude/drill-anim-fixes-4b598a`)

- **Jay:** sent three videos for kick combos 1-3; for combo 3 he filmed only the new part (round kick and butterfly kick): make 1 and 2, then copy 2 and add those to make 3. He also asked for directions for filming the rest of the system so it tracks cleanly first time.
- **Found:** the combo 1 file (`IMG_1108.mov`) arrived empty (0 KB). Combo 1 is the first five kicks of combo 2, so it was made from the combo 2 video.
- **Built (test pictures only, not in the game):** combos 1, 2 and 3 on the hero, body A, two views, in `incoming-art/claude-smooth-motion/preview/all-moves.html` beside the practice art as it is today. Settings in `source/kick_combos.json`.
- **Drawn by rule, not traced:** the two front kicks (chamber, straight out, back), because a kick at the camera reads as a knee lift; the jumps in the three jumping spin kicks and the butterfly kick, because Jay only hops a few centimetres in his kitchen; the guard is drawn in toward the chest.
- **Weak spots:** combo 3 has a small jump in place where combo 2's clip ends and the extra kicks begin (two separate videos); combo 2 ends with the hands dropping (Jay was walking to the phone); kick heights are set by hand.
- **Filming directions** for the rest of the system are at the end of the smooth-motion README.
- **Next:** Jay's notes on the three combos; his videos of the first three kata.

## Dec 14: a real spin kick for the Tower hero (branch `claude/drill-anim-fixes-4b598a`, look OK'd by Jay Dec 14; reaches `main` with the beta branch that wires it)

- **Jay's OK of the look (Dec 14):** "Yes, looks good", after seeing the frame-by-frame picture. The art may go into the game; the `claude/beta-tutorial` branch already holds it and the button switch.
- **Asked by the `claude/beta-tutorial` session for Jay:** the Tower's SPIN KICK button plays `strike` (a reverse punch); Jay wants a real spin kick. That session wires it in `GameScene`; this one made the art only.
- **Animation `spinkick`** on the fight hero: 12 frames at 24 a second (0.5 s, as long as `strike`), 8 directions, **the hit is frame 7** (counting from 0, tag `impact`), starts and ends on the guard. Cut from Jay's filmed kick combo 1 (frames 213-262 of `smooth_kick_1`): the turn is played fast, the kick slower, the filmed drift is taken out. Script: `incoming-art/claude-hero-v2/source/add_spinkick.py` (body B uses body A's filmed motion on its own skeleton; the built blends stay in the uncommitted `claude-smooth-motion/build/`).
- **Every layer, both bodies** (63 layers: bodies, belt parts, 6 faces, 18 hairs, 10 outfits, 9 hats, 5 back items), sheets in `incoming-art/claude-hero-v2/sprites-spinkick/`, merged into the 88 existing hero packs (`mergeAnimations`), so no new loading code. The three sharp-test copies (`assets/art/sharp/player-a*`) were repacked too.
- **Checked:** type checks, tests and build pass; in the game every frame of every direction tested (E, S, N) has all its layers; seen as still pictures (`incoming-art/claude-hero-v2/preview/spinkick-sheet.png`). **Not checked:** playing at speed in a Tower fight (not wired yet), outfits and hats in the game, a real phone.

## Dec 14: self-defense #1-30 all play Jay's filmed motion in Action Zone practice (on `main` Dec 14, Jay's OK)

- **Jay, Dec 14:** "excellent! the hair is smooth now. lets do the rest of 1-30"; later: the beta releases Dec 15, finish what is unfinished; icons go to another session.
- **What plays:** every technique #1-30 is a tap-the-steps drill playing Jay's own motion, facing the camera as filmed: 104 steps in all. White belt sees #1-5, and so on up to red (#26-30). Sensei Calls uses them too and now starts toward the camera.
- **How it was made:** each technique built at 20 pictures a second for both bodies (`build/hero_smooth20_a/b.blend`, matches the approved 30-a-second motion), drawn whole once with no hair (58 renders, none failed), then cut into steps by `source/slice_steps.py` from `source/game_steps.json`. **A cut can be moved by editing that file and re-running the slice and import; nothing is drawn again.** Hair is the pinned set (`player-hairpin-*`), blended between pictures. The whole renders stay in the uncommitted `build/full20/`.
- **Packs:** one per belt and body (`player-a/b-defense-<belt>` and `-faces`), 42 MB for all 30 on both bodies; a student loads only the belts they have reached (`drillPacks(look, belts)`). The old `player-*-defense`, `-defense-faces` and baked `-defense-hair-*` packs and the `?hair=baked` test flag are gone.
- **Step names:** #1-15 keep their steps (#10's side step is now part of its block, like #16). #17-30 are Claude's drafts from `docs/self-defense.md`, shown to Jay as a list; he changed two: #18 ends with Ridge Hand to Throat, #30 ends with Thumbs to Eyes. 32 new step buttons in `content/dojo/drill-moves.json`.
- **Make it real is off for filmed techniques** (the partner art stands side on and has no knife, choke or hands-on-hips attack) until the partner's side is filmed.
- **Icons:** drawn by another session (branch `claude/step-button-icons-6a92c0`, 34 icons drawn in code). **Jay, Dec 14: "yes, merge the icons. and i also like how all the self defense look. can we merge everything into main?"** Merged here, then the whole branch (with the latest `main` merged in first; `tools/art-import/approved.json` keeps main's layout plus this branch's packs) went to `main`.
- **Checked:** type checks, all tests and the build pass. In the browser as the green-belt test student: all 104 steps show body, gi, face and pinned hair on their first, middle and last picture; #2, #10, #18, #22 and #30 tapped through to "Technique complete! No misses. Clean!"; no console errors. **Not checked:** where each step cuts was marked from small test pictures and the movement's still points, not watched at full speed, so some cuts will be early or late; nothing was seen on a real phone; kick combos still wait.

## Dec 13: kick combos 1-4 remade from Jay's dojo videos (branch `claude/drill-anim-fixes-4b598a`)

- **Jay re-filmed combos 1-4 in the dojo, side-on, following the filming directions** (`combo 1.mov` to `combo 4.mov`; two takes in each, the first, slower take is used). The kitchen versions of Dec 12 are replaced.
- **Much more is traced now:** kicks go across the picture, so the front kicks, crescents, spin kicks and round kicks are Jay's own motion. Still drawn by rule: the jumps (three jumping spin kicks, butterfly kick), the guard, and combo 4's two side kicks (they go toward and away from the phone).
- **Two new tools in `make_from_track.py`:** `--face 90` turns a side-on take so the hero kicks forward; `--unswap 1` puts right the moments the tracker names the left leg the right one (it did this in almost every kick seen from the side). Both off by default, so the 15 self-defense builds are unchanged.
- **Viewer** (`preview/all-moves.html`): Kicks 1-4, each with a third view from the side, the way Jay filmed it.
- **Checked** in still pictures kick by kick (not in playback). The hero travels forward about half his height over a combo, as Jay does. Weak spots: the round kick in combo 3 holds its knee up a long time (Jay showed it slowly); combo 2's last jumping spin kick was blurred in the video; kick heights are set by hand.
- **Next:** self-defense #16-30 (below).

## Dec 13 (latest): self-defense #16 is in the game as a test (branch `claude/drill-anim-fixes-4b598a`, not pushed, not on `main`)

- **What plays:** in Action Zone practice, a green belt sees Self-Defense #16. Watch first and tapping both play Jay's own motion, facing the camera as he filmed it. Four tap steps: Double Knifehand Block (the side step is part of it), Grab the Arm, Strike Low, Strike High. Each step holds its last picture; the next starts from it.
- **How:** a drill step can now carry its own animation (`art` on a beat in `content/drills/self-defense.json`; `packages/sim/src/drills.ts`: `drillReady` counts it, `drillFilmed`). The whole clip is cut into steps by `incoming-art/claude-smooth-motion/source/make_game_clips.py` (frames 1-43, 43-72, 72-86, 86-98 of 129), rendered one way only (toward the camera), all layers, both bodies (body B built from `hero_drill_b.blend`). Packs `player-a/b-defense`, `-defense-faces`, `-defense-hair-NN` (40 packs, 7.7 MB in all); `drillPacks` in `apps/client/src/game/look.ts` loads them.
- **Still drafts for Jay:** the step names "Strike Low" and "Strike High" (two new buttons, borrowed icons), the step split, and the renders themselves. #1-15 stay hidden as before.
- **Not done in this test:** the training partner (Make it real) has not been looked at with the new motion; 30 pictures a second was kept (the other art is 20); the other 29 techniques.
- **Checked:** tests (1907), type checks and the build pass. Played in the browser at 844 x 390 as the green-belt test student: Watch first, then the four taps, clean run counted. Not yet on a phone.
- **Branch pushed (Jay: "Yes, put it up"); checks green; preview link built. Jay played #16 on it: "Looks good".**
- **Size trim (Jay: "show me what 16 will look like after the size trimming"):** #16 rebuilt at 20 pictures a second like the rest of the art (`--fps 20`, blends `build/hero_smooth20_a/b.blend`; steps are frames 1-29, 29-48, 48-60, 60-69 of 92). Packs went from 7.9 MB to 5.7 MB for both bodies and every hair and face (one player loads about 0.8 MB). The two strikes snap in 0.2 s, not 0.13 s, because a strike is never shorter than 4 pictures. A lighter picture format (lossy WebP) was tried and saved only 5-20%, so it was dropped. Hair is 70% of the size (18 styles x 2 bodies). All 30 at this size would be about 170 MB; the next lever is sharpness (packs are stored at 1.5x) or the hair layers. On the preview link for Jay to compare.
- **Pinned hair test (Jay: "do the draw shared parts once"; "Yes, start step 1"):** every hairstyle is fixed rigidly to the head bone and the camera has no perspective, so hair can be drawn once per head angle and put on the head by the game. `incoming-art/claude-smooth-motion/source/hair_pin.py`: `atlas` draws each of the 18 hairstyles at 60 turns x 6 tips (144 x 192 frame, body as holdout) into `sprites-pin/`; `track` writes each picture's head pivot, roll and hair-picture indexes into the move's sprite JSON (`headTrack`). Importer passes the track through in pack pixels; `LayeredSprite` draws the pinned hair when a move has a track and no hair pictures of its own. Packs `player-a/b-hairpin-hair-NN` (36 packs, 24 MB once, for every move that uses them). #16 without its own hair is 1.5 MB for both bodies (was 5.7 MB), and a new move needs half the rendering (18 of its 36 layers were hair).
  - Checked picture by picture against the old hair (3 hairstyles, 6 pictures each): the same apart from edge pixels and the tips of long braids by the shoulders (the body that hides them is in a standing pose in the hair pictures). Played in the game with hairstyle 02: hair sits on the head and turns with it. Hands passing in front of hair are not handled (hair draws on top, as before, but no longer cut out by a hand).
  - Side by side: the link plays pinned hair; add `?hair=baked` for the old hair drawn into every picture (packs `-defense-hair-NN`, to be removed once Jay decides).
  - **Jay on the first pinned version: "a little jumpy ... ok but not super smooth like everything else".** Cause: the hair snapped between pictures 6 degrees of turn and 8 degrees of tip apart. Re-drawn at 3 x 4 degrees (120 turns x 11 tips), as one set shared by both bodies (their hair differs by under 1% of pixels): packs `player-hairpin-hair-NN` (18 packs, 44 MB once; one player loads about 2.4 MB). Measured on #16, the largest picture-to-picture jump of the hair against the true hair went from 3.7 to 2.8 source pixels (about 1.5 to 1.1 on screen), the average from 0.42 to 0.32. Not watched at full speed by Claude; Jay to judge.
  - **Jay on the finer version (Dec 14): "smoother but its still jumping ... visibly twitch during movements".** Measured frame by frame against the true hair: the hair popped about 1.4 source pixels each time the head's tip crossed from one drawn picture to the next (five times in #16); the turn steps gave 0.2-0.4. Finer steps only shrink the pops, so the fix is different: the head track now carries the turn and tip with fractions (`hair_pin.py` track), and the game cross-fades the four hair pictures around that angle into one small picture (`LayeredSprite`, an add-together blend into a render texture). Same measurement after: largest jump 0.07 source pixels, average 0.02. No new art, no size change. Type checks, 1,907 tests and the build pass; in the browser the blended picture sits in the hair's place in the stack, fully solid, at the tracked spot. Not watched at full speed by Claude; Jay to judge on the phone link.
  - Faces are fixed to the head the same way and could be pinned next; the old moves (walk, katas, Tower) could be converted later to win back most of their 137 MB of hair.
- **Next:** with Jay's OK, the other 29 techniques the same way (trim the download size first: about 8 MB each as built), and #16 onto `main` when he says.

## Dec 13 (late): Jay approved self-defense #16-30 motion. Kick combos 1-3 to be re-recorded by Jay (even pace, no pauses); front view is the open problem. Next: his new combo videos, katas, partner takes.

Dec 13 (night): Jay's second notes. Side view of combos 1-3 good; front view had got worse since the dojo (side-on) videos: fixed by working out each leg's left/right from its bone length (`--leg-depth`), so the hero stands upright and the feet no longer cross. Self-defense: #16, 19, 21-23, 29, 30 good; #26, 27 ok for now. Fixed this pass: #17 and #20 elbows (pinned elbow pose), #18 fist drawn back first, #24 toes up on crescent/spin kicks, #25 left hand held while the right strikes, #28 high block (new `high` pin; the hero's arms are too short to go over his big head, so the hands sit beside the top of it). Awaiting Jay's look.

Dec 13 (evening): Jay's notes on the first pass: the kick combos' arms "doing crazy things" hid the legs, and #16-30 were not crisp. Fixed: combos 1-4 now hold a steady guard (new `--guard` option; side-on video cannot show the arms reliably), and every strike mark in #16-30 was re-checked against close-up video frames and `docs/self-defense.md` (several first-pass marks sat on a held grab or a reach, not the strike). Review page regenerated. Still weak: moves done with his back to the phone (#25-27), and locks/throws are solo motion. Written descriptions Jay asked about: kick combos in `docs/curriculum.md`, self-defense in `docs/self-defense.md`, kata steps in `docs/kata-technique-reference.md` and `content/katas/`.

Dec 13 (later): self-defense #16-30, first pass from Jay's video

- **All 15 are mapped onto the hero** from one dojo video (`16-30 SD.mov`, Jay alone, facing the phone) and are in the viewer as #16 to #30 ("New" only: they have no earlier drill art).
- **First pass:** Claude split the video by the ready stance between techniques and marked only the plain strikes and kicks (#16, 17, 18, 20, 21, 22, 23, 24, 27). Locks, holds, throws and takedowns (#19, 25, 26, 28, 29, 30 and parts of others) are Jay's own motion with nothing sharpened. Times are in `source/techniques.json`.
- **Checked** only as small still pictures for the overall shape (side-steps, kicks, the kneel in #22, the turns in #25-27). Not checked strike by strike the way #1-15 were, and not in playback.
- **Not done:** the attacker's side. Jay plans partner takes (together, defender alone, attacker alone) so falls and lock reactions can be mapped.
- **Next:** Jay's notes on combos 1-4 and on #16-30; then a strike-by-strike pass on #16-30; the kata when filmed.
## Dec 3: Three Powers replace the Tool Belt (branch `claude/three-powers-5f961e`)

- **Built (Jay's approved design, `docs/superpowers/specs/2026-12-03-three-powers-design.md`; plan `docs/superpowers/plans/2026-12-03-three-powers.md`, 12 tasks):** a third power button in the Tower for self-defense (Lightning Slip, Iron Grip, Thunder Throw; levels 1 to 5 from sign-offs), Kick Rush and Breaker Punch as kata powers, power names on all three buttons (never "Kata" or "Strike"), six code-drawn effects in belt colours, practice looks (Polished, Mastered) from clean kata runs, new sign-off cards, one Self-Defense card on the Fighting Style screen, and the new lesson. The Tool Belt is removed; old saves load with tools dropped.
- **Checked:** all tests, both type checks and the build pass. In the browser at 667x375 and 844x390: the five buttons fit with room between them and answer taps; a student with no powers sees only the three base buttons; each effect plays under a winding-up enemy's warning and cleans itself up; the Fighting Style screen for a new white belt (locked card), a yellow belt and an orange belt; the three power cards. Screenshots: `docs/superpowers/screens/2026-12-03-three-powers/`.
- The golden fight record was re-recorded (the yellow student uses Kick Rush, the bots press the new button; every run still wins).
- **Next:** Jay looks at the screenshots and the draft words and looks (list in `docs/decisions.md`, Dec 3 Three Powers), then says whether to push the branch for a phone preview link. Not merged to `main`.

## Dec 9: branch review and the combined beta branch (branch `claude/beta-combined`)

- Looked at every branch not on `main` (live is still Nov 27). Made Jay a review page with a play link and pictures per branch. Jay accepted hero v3/motion, visual polish, art alive and Three Powers; the practice setup is right but the drill animations need fixes (notes in decisions.md, worked on in a separate session).
- Backed up `claude/motion-test` (6 unpushed saves) and `claude/az-practice-art-df04af` (never pushed) to GitHub.
- Built `claude/beta-combined`: everything accepted plus the practice drills (hidden) and the beta web link. 1,907 tests, type checks and both builds pass.
- **Next:** Jay plays the combined preview link; with his OK it goes to `main`. Then the beta must-fixes from the Dec 2 playtest (stacked treasure cards, the tidy-up stall, a first-name screen, the sliding COUNTER button, Street Smarts answer order, a gentler first climb, a short tutorial ending in place of Chapters 3-6).

## Dec 12: art audit, first Blender batch (branch `claude/beta-combined`, art only)

- **Jay:** every picture that is drawn in code (or looks drawn) should be made in Blender, look good and move where it makes sense.
- **Audit:** every code drawing was sorted into pictures (to replace), menu frames and game-feel effects (both stay code). The list, in 14 batches with file and line for each picture: `docs/art-audit-2026-12-12.md`. Biggest gaps: the Path Tower, Town map icons, practice move icons, the Star Wall, the Masked Shade, Street Smarts props, creator emoji tabs.
- **Made in Blender (not in the game yet):** B1 shared icons (padlock with an unlock animation, spinning coin, gold and grey stars, ticking stopwatch, door that swings open, gear bag, house, dice) and B2 the shared hero pedestal. `incoming-art/claude-icons-b1/` (previews in `preview/`).
- **Title screen:** the rendered Blender title (approved Dec 9) was still hidden behind `?art=alive`; it is now the title for everyone (Jay, Dec 12). Tests and type checks pass.
- **B1 + B2 in the game (Jay: "icons look good, put them in"):** new packs `ui-icons` and `stage` (`tools/art-import/approved.json`), helper `apps/client/src/art/uiIcons.ts` (`addUiIcon`, `playUiIcon`, `addStage`). Swapped in: Path padlocks (open when signed off), empty bag, dojo-piece house, shop coins (the top one spins), shop padlocks and stage, Create stage and Surprise dice, Board and Equipment stage, Time Trial stopwatch (ticks while on), practice padlock and best star, Mastered star on power buttons, Head home door (swings open). Each keeps its old drawing as a fallback if the art hasn't loaded. Checked in the browser; tests pass. The small Class Chest picture is still code (needs the Blender chest loaded on Home).
- **Jay, Dec 12: the Action Zone entrance "looks very drawn still. it will need to be animated."** Cause: the town's small building is blown up to fill the screen on flat ground. Being rebuilt in Blender at entrance detail (shadows, planks, shingles, raised letters, textured grass), with a swaying palm, bobbing flower beds and doors that open: `incoming-art/claude-az-outside/` (before picture in `preview/`). Waiting for Jay's OK before it goes in.
- **B3 Path Tower and the new Action Zone entrance in the game (Jay: "Yes, put both in"):**
  - Path: packs `path-tower` (`apps/client/src/art/pathTower.ts`): one Blender tier per belt, roof and sash in the belt colour, lit windows that breathe on cleared tiers, your tier glowing with you on its steps, the next tier in drifting mist, higher tiers grey, the spire light on top; the small Tower on the "Next in the game" card. The drawn Tower stays as a fallback.
  - Entrance: pack `dojo-az-outside-v2` (`OutsideScene.drawV2`): same frame and tiles; palm and flower beds loop, lamps pulse, trees sway, the doors swing open onto the lit lobby before the fade inside (straight in with reduce motion). Old entrance only with `?art=old`.
  - Checked in the browser at 844 x 390 (walked in through the doors); tests and build pass. Not yet checked on a phone.
- **On the live link (Jay: "Yes, put it on main"):** `claude/beta-combined` fast-forwarded onto `main` with GitHub's checks green. That also brings everything from the Dec 9 combined branch (art alive, Three Powers, Action Zone practice with drills hidden, phone-ready).
- **Next:** B4 (Town icons), then the rest of the art list together with `docs/art-alive/plan.md`.

## Dec 13 (later): auras v2, pets v2 and the Home Dojo list (branch `claude/pets-auras`, from `claude/art-in-world`; nothing in the game yet)

- **Jay:** a visual pass; pets and auras need to be more special, above all the lightning and the dark smoke; plus a big list of Home Dojo trophies and decorations.
- **Auras v2 previews** (`incoming-art/claude-auras-v2/`): Thunder Spark (branching bolts at uneven moments, floor flashes, arcs across the body, crackling ring) and Shadow Smoke (dark curling plumes with a violet lit rim, rolling floor fog, embers). Painted frame by frame by `source/fxkit.py` in the game's camera, 320 x 352 frames, 32 frames at 16 fps, four strips per aura (back, back-glow, front, front-glow; the glow strips are meant for ADD blending). Rebuild: `python source/build.py`.
- **Pets v2 preview** (`incoming-art/claude-pets-v2/`): shared kit `source/petkit.py` and the rebuilt Spirit Fox (three tails with foxfire, glow, eyelids; idle, walk, sit, happy, trick; 8 directions at 180 px per tile, 288 px frames).
- **List:** `docs/dojo-trophies-decor-ideas.md` (about 150 ideas, 5 questions for Jay).
- **Still to do from the plan Jay approved:** the other 8 auras; rebuild the other 5 pets and add 6 (panda cub, tiger cub, shiba pup, crane, moon rabbit, phoenix chick); wire both into the game (auras need the two glow layers and the new frame size; pets need the new animations played: sit when idle a while, happy on a room win, trick now and then); then the blurry list (Guardians first) and the last code-drawn pictures.
- **Next:** Jay's verdict on the three previews.

### Dec 13 (night): auras v2 and power effects v2 in the game (branch `claude/pets-auras`, not on main)

- Done: all ten shop auras repainted and in the game; the six power effects repainted and in the game (`incoming-art/claude-auras-v2/source/power_fx.py`, pack `power-fx`). Type checks, 1,907 tests and the build pass. Checked in the running game (practice room).
- Jay's answers on the Home Dojo list are written into the list and `docs/decisions.md`.
- Next: Jay looks at the Spirit Fox and the power effects; then the other five pets and the six new ones; then trophies and decorations; then the blurry list (Guardians first) and the last code-drawn pictures.
- Not done yet: no phone preview link for this branch; the shop preview screen was not opened with the new auras (the world view was).

### Dec 13 (late night): pets v2, all twelve, in the game (branch `claude/pets-auras`, not on main)

- Done: the six first pets rebuilt and six new ones made (`incoming-art/claude-pets-v2`: `petkit.py`, `quad.py`, `quad_pets.py`, `quad_pets2.py`, `other_pets.py`, `spirit_fox.py`; build one with `bash source/build_pet.sh <pet> <script>`). All imported; the pet sits, cheers on a room win and does its trick when tapped. The shop shows all twelve. Type checks, 1,907 tests and the build pass. Checked in the running game: Red Panda in the practice room (size, trick, sitting) and the shop's Pets tab.
- Also done: labelled power-effects picture and one picture of all ten auras for Jay.
- Waiting on Jay: the new pets' names, prices and belts (see `docs/decisions.md`); a look at the pets on his phone.
- Not checked yet: the other eleven pets in the running game (only their rendered pictures), the tap itself on a touch screen, and the happy jump on a real room win.
- Next: trophies and decorations for the Home Dojo, then the blurry list (Guardians first) and the last code-drawn pictures.

### Dec 13 (late night, part 2): Jay's trick changes

- Done: seven tricks reworked as Jay asked (dragon's longer, bigger fire; koi's winding river; panda eats bamboo; tiger cub and the yarn; crane's jumping front kick; rabbit over the full moon; phoenix burns up and bursts from its ashes). Re-rendered, re-imported; checks pass. The new pets' prices and belts are approved.
- Not checked: the new tricks were seen as rendered pictures only. In the running game the koi's trick ran and ended with no errors, but I did not capture it on screen.
- Open: the crane's kick is small on screen (thin legs); Jay may want the crane reworked.
### Dec 13 (late night, part 3): dragon fire, and the first new decorations

- Done: the Baby Dragon's fire is one clean glowing jet (Jay: it looked messy). Home Dojo decorations v3, batch 1: 24 modelled pieces (three Tower find sets, six pieces of training gear), in the game on the branch with their drop rules; tests added and passing (1910), build passes.
- Checked in the running game: 13 of the new pieces were placed in the Home Dojo and drew at the right sizes with no errors. I could not take a picture of the room (the preview window was hidden), so how they look in the room is not yet seen. Preview sheet: incoming-art/claude-decor-v3/preview/decor-v3-batch1.png.
- Jay OK'd the 24 pieces, names and lines included (Dec 13).
- Next: more batches from docs/dojo-trophies-decor-ideas.md (furniture, wall art and windows, garden pieces, Tower trophies), then the blurry list (Guardians first, then the Home Dojo room and older decorations).
- A stray folder C:\sprites-2x was made by mistake by a render and can be deleted by hand.
### Dec 13 (late night, part 4): decorations batch 2

- Done: 24 more modelled decorations, sold in the shop (furniture, walls and windows, garden and friends). Tests (1910) and build pass. Preview sheet: incoming-art/claude-decor-v3/preview/decor-v3-batch2.png.
- Not checked: the new shop cards and the pieces in the room were not looked at in the running game (the preview window was hidden).
- Jay OK'd batch 2 (Dec 13).
- Next: Tower trophies (section 2 of the ideas list), then the certified trophies (they need the school's records), then the blurry list.

### Dec 13 (overnight, part 5): combat hit light and the dojo weapons

- Jay's brief before bed: make the game look better, combat and the Tower first; then more Home Dojo objects, starting with the full set of the school's weapons. He also asked for the computer to be put to sleep when the usage reaches about 95%.
- Done: painted light on ordinary hits, heavy hits and the Perfect Counter, a ring and burst of light when an enemy is beaten, and a sweep of light when a room is cleared (all seen in the practice room in the running game, fired by hand). Seven weapon displays modelled and added to the shop. Tests and build pass. Preview: incoming-art/claude-decor-v3/preview/decor-v3-weapons.png.
- Checked in the running game: the weapon displays and the training pieces were placed in the Home Dojo room on a test save (restored afterwards); they hang on the wall and stand on the floor at the right sizes. Not checked: their shop cards, and how they look on a real phone. The hit light was only seen in the practice room, fired by hand, not in a real fight on a phone.
- Waiting on Jay: his look at the hit light; OK on the seven weapons (look, names, prices).
- Next: more combat and Tower visuals (enemy knockouts, room clear, chest and door moments), then the Tower trophies, the certified trophies, and the blurry list (Guardians first).
- Also done (part 5): six more training pieces modelled and in the shop (batch 4). Preview: incoming-art/claude-decor-v3/preview/decor-v3-training.png. Waiting on Jay's OK with the weapons.
- The computer was put to sleep at about 95% of the usage limit, as Jay asked. Everything is saved on the branch claude/pets-auras; nothing is on the live link.
- Added last: painted light on the doors when they open. The checks pass, but this one was not seen in the running game.
- Also done (part 5): five kung fu hall pieces modelled and in the shop (batch 5). Preview: incoming-art/claude-decor-v3/preview/decor-v3-kungfu.png. Not looked at in the running game. Waiting on Jay's OK.
- Also done (part 5): four class gear pieces modelled and in the shop (batch 6). Preview: incoming-art/claude-decor-v3/preview/decor-v3-classgear.png. Not looked at in the running game. Waiting on Jay's OK. The shop now sells 62 decorations; 70 new models were made on Dec 13 in all.

### Dec 14: Jay's notes on the preview link

- Preview link made (branch pushed): https://claude-pets-auras-dojo-ascent.jay-lindemuth.workers.dev/
- Done from Jay's notes: Shinan Lowery; no question under the Creed; blunt "pow" for basic hits; calmer Perfect Counter; end steps beside the seats removed (inside room re-rendered); the school inside, outside and staff stored about 1.5 to 1.7 times sharper.
- Seen in the running game: the pow and the calmer counter (practice room, fired by hand); the outside; the seats without end steps. Not seen: the pro shop wall, shirts, Hannah and the handprint wall at the new sharpness (the test camera could not be moved there).
- Still open: if the school is still soft on Jay's computer, re-render it larger (160 pixels per tile) and cut the room into tiles. Jay's OK on the 22 new dojo pieces.
- **Later on Dec 14:** Jay accepted all 22 new dojo pieces and the new basic hit. Beaten-enemy effect turned down about a fifth. School re-render put off (Jay). Still only on the branch preview; `main` waits on Jay's OK. Next in the visual pass: Tower trophies and certified trophies, then the blurry list (Guardians first).
- **Dec 14, evening: everything on `claude/pets-auras` went onto `main` (Jay's OK) for the beta on Dec 15.** Art polish is paused. Left for later: Tower trophies, certified trophies from real training, the blurry list (Guardians first), the bigger re-render of the school, the last code-drawn pictures. Next: the area Jay names.

## Dec 14 (night): beta list started (branch `claude/beta-tutorial`, not on main)

- Jay's order: 1 one complete tutorial (10-15 minutes, Chapter 2 story only), 2 name and beta setup, 3 game fixes, 4 tracking (option C: our own collector plus a feedback button), 5 mix up Street Smarts.
- **Done and saved:** the setup screen (first name, last initial, real belt and stripes; a Name button in Settings); Street Smarts answers in a fixed mixed order; the tutorial's first fight room uses real Shadows, no practice dummies, plus one line that explains an Opening. All 1,920 tests and type checks pass. The setup screen was seen working in the browser; the new first fight was **not** yet played.
- **Jay's picks:** opening words "A light once shone over our town." / "It was a gift, meant to be shared." / "Last winter, it broke."; a new opening on the night the light broke, with a one-second glimpse of a hooded figure at the top of the Tower; the spin kick comes from the "Self defense animation smoothness" session (asked, no answer yet). Testers are 13 and older, so setup has no grown-up question.
- **Not done:** the rest of the tutorial rebuild (dojo, town and Board walk; Chapter 2 story only; graduation), the new opening scene and words, the game fixes (treasure cards, COUNTER button, gentler first room), tracking (a background helper was building it on `claude/beta-tracking`; unchecked), wiring in the spin kick, the parent note, and the "Saved on this phone" card, which still says "no tracking tools".
- **Later that night:** the tracking work (`claude/beta-tracking`) was joined to `claude/beta-tutorial`: anonymous play notes to our own small server, a report page for Jay, and a Send feedback box in Settings. All tests (1,920 rules, 19 game, 19 server) and type checks pass after joining. Details and Jay's Cloudflare steps: `docs/beta-tracking.md`. **Not checked:** a real Cloudflare deploy (the database is meant to be made automatically on the first live deploy), a real phone, and the builds after joining. Tutorial step notes (`trackTutorial`) are not called yet. The feedback words and parent-note wording wait on Jay's OK.

## Dec 14 (late night): the tutorial is one guide (branch `claude/beta-tutorial`, not on main)

- **Done and saved:** the whole after-the-boss walk (dojo, town, Training Board, "Tutorial complete!"); Chapter 2 story only; stones cut to 3 waves; tutorial enemies hit at half strength; the new opening (words, flare, hooded figure, flash, falling pieces); treasure cards one at a time; COUNTER button fix; each tutorial step sends a tracking note; the saved-on-this-phone card reworded; a draft tester note; the Spin Kick switch for the new animation. Testers' jump link for us: `?tutroom=1` to `4` starts the tutorial in a later room (not in beta builds).
- **Played through in a test browser (phone size 844x390, as a brand-new player):** setup, the opening, the first Shadows room and the kick lesson, the boss and the Eli scene, the dojo steps, the town stops, the Training Board lines and banner, and Chapter 2. No errors. All tests (1,920 rules, 19 game, 19 server), type checks and both builds pass.
- **Not checked:** a real phone; the Brute room, the treasure room cards and the dash lesson after tonight's changes (they were not replayed); the tracking server on the real link (it only starts working after it is on Cloudflare and Jay adds the report code); the spin kick itself (its art is on another branch).
- **Waiting on Jay:** OK on the draft words listed in decisions; OK on the spin kick look; his Cloudflare steps for the report page (`docs/beta-tracking.md`); the go-ahead to put this on `main`.
- **Next:** Jay's phone test of the branch preview, fixes from it, then `main`.
- **Spin kick joined (later, Dec 14):** today's `main` and the two spin kick commits from `claude/drill-anim-fixes-4b598a` were joined into `claude/beta-tutorial`. The Spin Kick button now plays the filmed `spinkick` animation (seen in the test browser: the game reports `spinkick` playing in the kick lesson; the hit glow covers the body in still pictures, so the look itself is for Jay to judge on his phone). All tests, type checks and the beta build pass after joining. The look still waits on Jay's OK; picture: `incoming-art/claude-hero-v2/preview/spinkick-sheet.png`.

## Dec 14 (afternoon): the beta list is on `main` (Jay: "yes everything is approved")

- **On the live link now:** the one-guide tutorial, the new opening, the setup screen, Chapter 2 story only, the game fixes, the spin kick, mixed Street Smarts answers and the tracking server. `main` = `claude/beta-tutorial` at `8f7af0c9`.
- **Jay approved:** all draft words (guide lines, Chapter 2 lines, setup screen, feedback box, saved-on-this-phone card, tester note) and the spin kick's look. The placeholder marks were taken off those files.
- **Checked before going live:** the COUNTER room, the dash lesson and the treasure room (two cards, one at a time) were replayed in the test browser; all tests, type checks and both builds pass; GitHub's checks and Cloudflare's build were green.
- **Checked on the live link:** it serves the new build. The tracking server answers and has its database (an empty note is refused as badly formed, not as "no database"). The report page says "not set up yet" until Jay adds the report code.
- **Not checked:** anything on a real phone; a real play note arriving in the report (needs Jay's report code first).
- **Waiting on Jay:** add `REPORT_CODE` in Cloudflare (steps in `docs/beta-tracking.md`), then open the report page; send the tester note (`drafts/planning/BETA-tester-note.md`).
- **Left for later:** a gentler first real Tower room (2 waves for the first climbs) was not built.

## Dec 15: more tracking for the play test (on `main`, Jay's OK Dec 15: "yes put it on the live link")

- Jay set the report code himself in Cloudflare; the report works and his own play was tracked. Claude reads the notes from the database's Console page in the Cloudflare dashboard, so the code never passes through the chat.
- **Seen in Jay's first tracked play (computer, white belt, Standard):** knocked out in the first room (`w-lantern-room`) after 14 seconds with 5 Perfect Counters; then a full win in about 2 minutes, losing 76 health in `w-shield-wall` and 58 at the boss. The gentler first room is still not built.
- **Added (Jay: "add what you need"):** fight counts on every room and knock-out (what landed the last hit, wave, COUNTER taps against Perfect Counters, hits, kicks, dashes, lowest health), level/gear/Fighting Style/coins at the start of each climb, where play stopped, frames a second and opening time, touch/mouse/keyboard counts (some testers use a computer), Insight picks, Street Smarts answers, and which parts of the game get opened. Eleven new report tables. List: `docs/beta-tracking.md`.
- **Checked:** all tests (1,920 rules, 21 game, 24 server, including each new report question run against a sample database) and type checks pass. In the test browser a tutorial fight produced the new notes (room with its fight counts and frames a second, climb start, opening time, where play stopped). **Not checked:** the new report tables on the real report page, a knock-out note in real play, Insight and Street Smarts notes in real play, a real phone.
- **Live (Dec 15):** GitHub's checks and Cloudflare's build were green; the live link serves the new build, the tracking server answers, and the new room table's question ran against the real database (old notes show blank fight counts, as expected). No notes from the new build had come in yet, so the new fields are still unseen in real play.

## Dec 15 (later): gentler first room built; smoother-combat study (branch `claude/beta-tutorial`, not on main)

- **Gentle first room (Jay's OK):** in a player's first 3 climbs after the tutorial, room 1 has at most 2 waves and enemies attack one at a time. Numbers: `FIRST_CLIMBS` in `packages/sim/src/config.ts`. Test: `gentle-first-room.test.ts`. Not yet played by hand; an old save (many climbs) never sees it.
- **Study (Jay asked: enemies stack, many red circles at once):** measured with 40 computer-played white-belt climbs (`packages/sim/test/balance/crowd-probe.test.ts`, run with `CROWD=1`). Enemies already push each other apart, and never more than 2 wind up at once. But when 2 red circles are up they sit on the same spot about 90% of the time (two enemies side by side aim at the same place), a red circle is on screen about two-thirds of every fight, and Shadows' bodies are small (0.3 tile) next to their picture, so they look stacked. Plan put to Jay; nothing of it built yet.
- **Smooth combat built (Jay's OK):** the four rules in `docs/decisions.md` (Dec 15). All tests pass with a new `smooth-combat.test.ts`. On the branch, not on main.
- **Tutorial notes built (Jay, Dec 15):** see `docs/decisions.md`. Checked in the test browser at phone size: the town stop, the walk into Action Zone, Miss Hannah and the Heavy Bag, the Street Smarts house and Grandmaster Michael, the walk home, every board stop (Gear, My Path, Fighting Style, Book), the missing Shop button, the new swept line and the one-second pause. **Not checked:** on a real phone; the whole tutorial in one unbroken run from a brand-new player (each part was started from a saved state); closing the game in the middle of the town walk.
- **Live (Dec 15, Jay: "go together"):** the gentle first room, smooth combat and the tutorial notes are on `main`; GitHub's checks and Cloudflare's build were green and the live link serves the new build.

## Dec 15 (night): katas from video, Basic Form 1 first (branch `claude/kata-motion`, not in the game)

- **Jay sent six kata videos** from his phone (filmed on the mat at Action Zone): Basic Form 1, Basic Form 2, Keon, David and Goliath, Pinon 1 and Pinon 2 (`IMG_1121` to `IMG_1126`). The videos stay on his PC and are not in the repository. All six were tracked; one or two pictures in each were missed.
- **Built:** Basic Form 1 on the hero, the whole kata in one piece (33 seconds, 999 pictures at 30 a second), test pictures only: `incoming-art/claude-smooth-motion/preview/kata-basic-form-1.html`. All 20 moves were marked by eye and given their snap.
- **New in the motion tool** (`make_from_track.py`, both off unless asked for): `--floor 1` reads where the hero walks from where the feet stand in the picture, so walking toward and away from the phone comes out the right length; `--hikite 1` pulls the other fist back to the hip on every block and punch. Details in the smooth-motion README; settings in `source/katas.json`.
- **Checked:** the walking path from above (an I shape that ends where it starts), the turns (quarter and half turns in the kata's order), and the hero beside the video at each of the 20 moves. **Not checked:** the page playing in a browser (the test browser would not open a file this big); the motion itself is Jay's to judge.
- **Waiting on Jay:** his notes on Basic Form 1. **Next:** fix from his notes, then Basic Form 2, Keon, David and Goliath, Pinon 1 and Pinon 2 the same way.
- **Later the same night (Jay's notes on the first video: "not bad"; the working hand is tracked well, the free hand is not; clean up the lower body too, using the kata's description):** the review page showed blank on his phone, so previews are now plain videos (`preview/kata-basic-form-1-normal.mp4`, `-half-speed.mp4`), with the camera following the hero over a floor grid. New `--kata` rule in the motion tool: every move lands in the stance art's front stance, facing the way `content/katas/basic-form-1.json` says, the free fist at the hip, held still until the next move; the video keeps the timing, turns, steps and the working hand. The written kata and the video agree on the facing and front foot of all 20 moves. **Checked:** the hero beside the video at each move, the floor path from above (a clean I shape), one turn picture by picture, and frames read back from the finished video. **Waiting on Jay:** his notes on this second pass.
- **Dec 16, third pass (Jay: "looking a lot better"; low block the same place every time, all punches to the solar plexus, fix the "broken arms at times"):** the working fist now lands on a set stopping place from the stance art (measured on the hero: every low block stops 0.45 up, every punch 0.69 up on the middle line, the free fist 0.59 up at the hip), and elbows are kept to a natural range and eased so they cannot jump. Videos rebuilt. **Checked:** hand heights at the holds by number, all 20 landed poses in pictures. **Not sure:** which moments Jay saw as broken arms; the elbow rule is general, so he needs to say if any remain. **Waiting on Jay.**

### Dec 16 (overnight): the rest of the katas from video (branch `claude/kata-motion`, not in the game)

- **The kata rules now know the other techniques and the kicks**: inside block, reverse inside block, high block, backfist and reverse punch each stop at the place the stance art draws them; through a kick the fists wait at the hip (stacked where the sheet says so) and the legs are the video's. Basic Form 1 comes out exactly as before.
- **One-step builder**: `source/build_katas.py` reads `source/katas.json` and makes each kata's motion, test pictures and both videos.
- **Cleaned up against the written kata**: Basic Form 2 (26 hand moves, 12 kicks), Keon (18 and 2), David and Goliath (22 and 2). The break-hold at the start and end of David and Goliath is left as filmed.
- **As filmed only** (no written steps in the repo, so no stance or hand clean-up): Pinon 1, Pinon 2, Pinon 3 (IMG_1127) and Nihanchi (IMG_1128; Jay named both on Dec 16). IMG_1125 and IMG_1127 each hold two runs; the first run is used.
- **Not checked closely**: the three cleaned-up katas were checked from one still per move, not watched through. Known doubts: in Keon and David and Goliath the tool's reading of the floor looks off (it reads the lens as much longer than in Basic Form 1 and 2), so the distance travelled may be too big; step 9 of David and Goliath is filmed from behind and its four move times are estimates; the tool flagged Keon move 9 (facing) and David and Goliath move 19 (front foot) as not matching the video.
- **Waiting on Jay**: notes on all the videos; the written steps for Pinon 1 and 2; the written steps for Pinon 3 and Nihanchi.

## Dec 16 (night): kata clean-up rules (Jay's notes on the overnight videos)

- Jay: most is good; broken arms, legs too wide in places, no arm behind the back (except Pinon 3), uniform front stances.
- Measured every frame of all eight katas, then added rules to the kata builder: feet capped at front-stance length,
  long stances made one length in the as-filmed katas, no hand behind the back (Pinon 3 exempt), arms cannot fold flat,
  elbow rules on every kata. Details in `incoming-art/claude-smooth-motion/README.md`.
- All eight preview videos remade. Still preview only: nothing is in the game.
- Next: Jay's notes on the new videos; written steps for Pinon 1, 2, 3 and Nihanchi so they get the full clean-up.

## Dec 16 (night): mapped Basic Form 1 in kata practice, as a test (branch `claude/kata-motion`, not on main)

- **Why (Jay):** before deciding between filming whole katas and filming single movements, see the mapped Basic Form 1 in the game and run a practice session with it. "With all the pausing between movement, mapping this level of fluidity might not be needed."
- **What plays:** kata practice, Basic Form 1: Watch first and tapping both play the motion mapped from Jay's video, one clip per move (20). The turn and the step are inside each clip; the arrow tap does not move the hero. Each clip holds its last picture. The link flag `?kata=posed` plays the posed moves as before, to compare.
- **How:** the kata rebuilt at 20 pictures a second (`build/kata/game_bf1_a/b.blend`), cut by `make_kata_clips.py` (from each move's last held picture to 3 pictures after the next lands), drawn one way (the kata's front) with the hero kept over the feet point (`kata_follow.py`); each clip's `rootTrack` (tiles, per picture) tells the game where the hero is on the floor (`InsideScene.kataTick`). Hair is the pinned set. Packs `player-a/b-kata-mapped` and `-faces`: 4.4 MB per body, loaded with the kata moves.
- **Left out of the test:** the training partner (Make it real) is off for the mapped kata; the 0.8 m sideways drift of the filmed floor pattern is still there (the hero ends right of where it began).
- **Checked:** type checks, 1970 tests and the build pass. Watch first played all 20 moves in the browser at 844 x 390, hero on the logo throughout, no errors. Not yet on a phone.
- **Preview link (branch pushed, Jay: "send me the preview link"; GitHub checks and Cloudflare build green):** https://claude-kata-motion-dojo-ascent.jay-lindemuth.workers.dev/ (add `?kata=posed` for the posed moves).
- **Next:** Jay plays it on the preview link and decides: whole katas, single movements, or the posed moves as they are.

## Dec 16 (late night): Jay on the mapped Basic Form 1: "it increased quality of kata tremendously"; drift fixed

- **Jay's call:** mapping the moves is worth it ("definitely worth mapping the moves"). He noticed the sideways drift and asked for it fixed.
- **Cause:** the tracker picked the left foot as the one that stays put on move 1, so the whole floor pattern sat half a stance (0.51 m) to the hero's right: the middle line ran 0.43-0.63 m off the start and move 20 ended 0.84 m off.
- **Fix (`make_from_track.py --center`, on by default with `--kata`):** the line the kata walks up and down is put through the starting spot; every move shifts together, so stances and steps are unchanged. Now the middle line is within 0.1 m of the start and move 20 ends 0.33 m to the side (half a stance, as a front stance does), then the return to ready brings the hero back.
- All 20 moves redrawn for both bodies and repacked; same preview link. The preview videos of Basic Form 2, Keon and David and Goliath were not remade with the centring yet.

## Dec 16 (afternoon): Basic Form 2, Keon and David and Goliath mapped into kata practice

- **Jay asked:** "import basic form 2, keon and david and goliath too." Done on the branch `claude/kata-motion` (same preview link; `?kata=posed` still plays the posed moves).
- **One clip per tap:** Basic Form 2 has 38, Keon 20, David and Goliath 26. Kicks are their own taps now (the curves file lists every marked move in "beats"). The two Break the Hold taps in David and Goliath have no mark in the video: the first is the opening motion up to the first backfist, the last is the rest of the take.
- **Art loads per kata:** each kata has its own pack (`player-<body>-mapped-<kata id>` plus `-faces`, 4-7 MB), fetched the first time that kata is played, not with the dojo. The old single test pack (`player-*-kata-mapped`) is gone.
- **Centring rule changed for David and Goliath:** a kata whose first move faces the front keeps that move over the starting spot (the midpoint rule made the hero slide half a step sideways during the opening). Katas that open with a turn (Basic Form 1 and 2, Keon) are unchanged.
- **One command:** `source/build_kata_game.py --only <ids>` builds, cuts and draws both bodies; then `merge_kata_game.py`, the hair tracks and the importer. The raw frames for the three new katas (about 150 MB) are NOT in git; only their json and the packed art are. Rebuild them with that command.
- **Tested in the browser (Watch first):** Keon all 20, David and Goliath all 26, no errors, hero stays on the logo. Basic Form 2 was built the same way but not watched through.
- **Known:** Keon's pattern is lopsided (1.05 tiles to one side, 0.49 to the other) and David and Goliath's return line sits 0.9 tile to one side: the written floor patterns do not close on themselves. Keon move 9 and David and Goliath move 19 still read differently in the video than written.
- **Pinon 1, 2, 3 and Nahanchi (Jay: "do another pass on refinement matching up kata description to mapping"):** there are no written steps for these four anywhere in the repo (`drafts/content/katas/pinon-*.json` and `nahanchi.json` hold only the name and belt). The videos tracked as well as or better than Basic Form 1 (no lost frames, never out of the picture, steadier hands and feet), so **nothing needs re-recording**. Working the moves out from the video alone was tried against Basic Form 1 and got too many wrong to trust. **Waiting on Jay:** the school sheets (a photo is enough) for these four.
- Spelling: the curriculum says Nahanchi; the pipeline's title now matches (its id is still `nihanchi`).

## Dec 17: Pinon 1, 2, 3 and Nahanchi matched to Toni's written steps (branch `claude/kata-motion`, not in the game)
Jay: "do another pass on refinement matching up kata description to mapping for penon 1, 2, 3 and nahanchi", and pointed to Toni Kennerson's emails (Gmail, read-only): "Pinans 1-3 for Site" (Nov 7) and "Final Descriptions for Kata & Self Defense" (Nov 25).
- **Steps written as files** in `incoming-art/claude-smooth-motion/source/steps/` (`pinon-1`, `pinon-2`, `pinon-3`, `nihanchi`). They are for the motion clean-up only: **not game content, not yet checked by Jay.** Each landed position has its facing, front foot, stance, technique and the second of Jay's video where it lands.
- **The clean-up learned new things:** cat, horse, feet-together and shoulder-width stances (before: front stance only), the 45-degree facings, where the head looks, open hands, and a set place for both hands (double blocks, knife hands, spear hands, fists on hips, chamber, Nahanchi's elbow and double punch).
- **Rebuilt all four** with previews in `incoming-art/claude-smooth-motion/preview/`. Positions set: Pinon 1 21, Pinon 2 21, Pinon 3 21, Nahanchi 20. Each ends within about half a step of where it began (0.45 to 0.66 m).
- **Nothing needs re-recording for tracking:** all four videos track with no lost frames and the body never leaves the picture.
- **Left as filmed (no set pose):** the ready/bow and salutations, the moving parts between positions, Pinon 1's rear kick with backfist (#7) and crossed-leg steps, Pinon 3's crescent kicks, Nahanchi's foot sweeps.
- **For Jay to confirm (video and sheet differ):** Pinon 1 #14 (sheet "facing R", video L); Pinon 2 #4/#5 (sheet rear-left then rear-right, video the other way round); Pinon 3 #8 (sheet "facing front", video side-on); Nahanchi's second double punch (sheet "straight forward", video to the side). Each is drawn as filmed.
- **Next:** Jay watches the four previews; then his call on bringing them into kata practice (the game has no written steps for these four yet, so that also needs the steps approved as content).

### Dec 17 (later): Pinon 1 second pass (Jay: free hand broken or not visible, high blocks broken, the turn into the crossed-leg stance "needs a LOT of work")
- **The two runs are joined.** Jay filmed Pinon 1 twice, the second time facing the other way, so the part done with his back to the phone (steps 16-20) can be read from the front. New `source/splice_track.py` joins parts of one video into a single take (a part from the other run is turned half a circle); `"splice"` in `katas.json` says which parts. The joins sit at the end of the held positions of steps 15 and 20.
- **New in the clean-up:** a crossed-leg stance; steps 16 and 18 (crossed legs, outside block, other fist on the hip) are now set positions; both hands have a set place on every position (free fist on the hip for punches and single blocks); elbows can be aimed; a step can name the foot that stays put (`"anchor"`).
- **The big head hides a fist held over it,** so the high block in steps 2 and 4 stops in front of the forehead, where it shows.
- **Step 20 for Jay to confirm:** the sheet has the left arm blocking with the right fist at its elbow; the video shows the right arm blocking with the left fist at its elbow, toward the rear-left. Drawn as filmed.
- **Known:** the floor pattern ends about 1 m from where it began (was 0.66 m). Not looked into yet. Checked on still pictures only; Jay watches the video.

### Dec 17 (third pass on Pinon 1; Jay: "MUCH better", five things left)
- **High blocks** stop further out in front of the forehead, clear of the head (steps 2, 4, 22, 24).
- **Knife hands:** the free hand sits palm up at the ribs.
- **The trap** is in before both punches (steps 3 and 5): fists stacked on the hip, then the punch across the body.
- **Move 5 (steps 6-7)** is read from the second run too: feet together, then a right front kick with a right outside block at the same time, left fist on the hip (Jay's words and the video; Toni's sheet says backfist and LF).
- **Front kicks snap:** the knee comes up bent, the foot shoots out, comes back to the bent knee, then goes down (any kata step whose move name has `front-kick`). A standing foot that the video puts out of the leg's reach is brought in under the hip.
- The floor pattern now ends 0.35 m from where it began. Checked on still pictures; Jay watches the video.

### Dec 17 (fourth pass on Pinon 1; Jay: sliding "like crazy", the first three counts wrong, the kick's block should be a backfist)
- **Sliding:** measured as floor travel of a foot that is down: about 9-11 m per foot over the kata before, about 1.3 m now. Three causes fixed in `make_from_track.py`: (1) between positions that share one stance (block, trap, punch) the feet and hips now stay put instead of following the video's legs; (2) where the hips end up out of the short leg's reach of a standing foot (kicks), the hips come over the foot, the foot is not dragged; (3) a foot that travels is lifted into a low step; and the last position's place is kept to the end instead of drifting back.
- **First three counts** (block, trap, punch to the left): the video's legs are misread there (side-on, legs named the wrong way round), so the holds were cut to a few frames and the filmed arms showed through. The steps now say how long each is held (`"hold"`, seconds), the same for the right-hand set.
- **Move 5:** the hand with the kick is a backfist to the bridge of the nose (arm out at face height as the kick lands), not an outside block.
- Checked on still pictures and by the slide measure; Jay watches the video.

### Dec 17 (fifth pass on Pinon 1; Jay: "almost there, 90%") and three more sessions
- **Knife-hand line (steps 8-11) travels forward now.** Facing the phone, the video cannot tell which foot moved, and the builder had picked the stepping foot as the one that stayed, so step 9 went backwards. The steps now name the foot that stays (`anchor`).
- **Spear hand (step 11):** the palm-down parry hand is in place before the strike and stays under the spear hand (`"early"`).
- **Kicks after the crossed-leg blocks (steps 17, 19):** both hands stay where the block left them until the foot is down, then the punch fires (`"hands": "keep"` on the kick; a move after a kick never starts before the foot is down).
- The floor pattern now ends 0.77 m from its start (0.35 m before the knife-hand line was put right). Not looked into.
- The checking scripts are in `incoming-art/claude-smooth-motion/source/check/`.
- **Jay asked for three more sessions** (Pinon 2, Pinon 3, Nahanchi), each on its own branch cut from `claude/kata-motion` at f47b4a6c, with the Pinon 1 standards as their brief. They are told to keep changes to `make_from_track.py` small and additive and not to edit this file; their branches need merging back into `claude/kata-motion` afterwards.

### Dec 17 (sixth pass on Pinon 1; Jay: the opening feet and the reinforced block)
- **Opening (step 1):** the feet-together start and the inward posture are now two set positions, so both feet go straight out to the sides and stay planted until the pivot into the first block (before, the filmed feet showed through and wandered forward and back). New `"anchor": "mid"` = neither foot stays, both move out evenly.
- **Reinforced block (step 20):** the blocking fist finishes further out in front (0.32 m ahead instead of 0.25), with the supporting fist moved with it.
- Foot slide about 1.0 m per foot over the kata. Checked on stills only.

### Dec 17 (seventh pass on Pinon 1; Jay: knees wobble on every kata, opening hands, high-block slant)
- **Knees (all katas):** in kata mode a foot on the floor has its knee over its toes instead of following the tracked knee, which shook about 1 degree every picture even in a held stance (now 0.3-0.5); a lifted leg follows the video's knee, smoothed harder. Commit b326332f touches only `make_from_track.py`; the Pinon 2, Pinon 3 and Nahanchi sessions were told to cherry-pick it.
- **Opening:** both fists come down together, crossed in front of the belt, in the inward posture (one was parked on the hip).
- **Last two high blocks, NOT done:** Jay wants the elbow raised so the forearm slants. In a front stance the hero's shoulder is about 0.70 m up and the arm 0.36 m long, so a fist in front of the forehead is at full stretch and the elbow cannot rise; bringing the fist in to bend the arm drops it to the chin (tried, worse, taken back out). Needs a longer arm for high blocks (an art change, Jay's call) or a lower block.

### Dec 17 (eighth pass on Pinon 1; Jay: opening hands in unison, knife-hand free hand and reach-back)
- **Opening:** a new position between feet-together and the inward posture: both fists draw up to the chest together, then go down together.
- **Knife hands (steps 8-15):** new beat field `"reach": 1`. Both hands stay where the last knife hand left them (free hand at the ribs, no drop to the hip), then reach back over the other side for about a quarter second, then snap into the block.
- Still open: the slant on the last two high blocks (needs a longer arm; waiting on Jay).

### Dec 17 (evening): all four katas approved and joined; high blocks; the game import handed to its own session
- **Jay approved the motion of Pinon 1, Pinon 2, Pinon 3 and Nahanchi** (Dec 17; each steps file carries the note). Pinon 1 starts in the open-leg stance (Jay: the step into it was still wrong and is left out for now).
- The three kata branches (`claude/kata-pinon-2-2aa597`, `claude/kata-pinon-3-0ddaf1`, `claude/kata-nahanchi-ab7a49`) are merged into `claude/kata-motion`. New optional beat fields from them: `sweep` (Nahanchi's foot sweeps), `wind` (hands glide in), `crescent-kick` with `lift`/`arc`, `step`; from Pinon 1: `hold`, `anchor` (`L`, `R`, `mid`), `early`, `reach`, `"hands": "keep"` on a kick.
- **High blocks (Jay: "fix it ... uniform across all katas"):** the hero's arm is too short to bend with the fist in front of the forehead, so for a high block the upper arm and forearm are drawn 1.8 times as long (`ARM_HIGH`), which puts the elbow out and up and the forearm on a slant. One shared shape (`POSE["high-block"]`); Pinon 2's own hand places were removed. Checked on stills of Pinon 1 and Pinon 2. **Open:** Keon and David and Goliath, already in the game, still have the old high block (needs a re-render; asked Jay).
- **Game import** (Jay approved the plan): the game has no Pinon 1-3 or Nahanchi kata yet. An Opus session on its own branch (cut from `claude/kata-motion`) writes the four game step lists at their belts, builds clips for both bodies, wires Practice Kata and deploys a branch preview. Jay asked that work an Opus session can do be handed to one.

### Dec 17 (night): Pinon 1-3 and Nahanchi in the live game; Keon and David and Goliath re-rendered
- **In Practice Kata now:** Pinon 1 (Blue Belt, 24 taps), Pinon 2 (Red, 21), Pinon 3 (Red/Black, 19), Nahanchi (Brown, 20), each with the motion mapped from Jay's videos on both hero bodies, one clip per tap. Files: `content/katas/pinon-1.json`, `pinon-2.json`, `pinon-3.json`, `nahanchi.json`; 14 new buttons in `content/dojo/kata-moves.json` (no posed art: `standIn`).
- **How the taps are cut:** a tap's `"motion"` lists the steps of `incoming-art/claude-smooth-motion/source/steps/<kata>.json` it plays; `make_kata_clips.py --game` cuts one clip per tap from it (`"gamekata"` in `katas.json`). Test: `packages/sim/test/kata-pinon-nahanchi.test.ts` (counts, belts, every motion step played once in order, kiai, play-through).
- **Keon and David and Goliath re-rendered** with today's builder: their high blocks slant like the rest; everything else matches the old clips on side-by-side sheets (feet a little steadier). David and Goliath's last punch no longer slides the hero 0.77 tiles sideways.
- **Checked locally on both bodies:** all six katas play every tap on its own clip, the hero follows each clip's floor track exactly, the clips join with no jump, the high blocks show the slanted arm on both bodies, and no kata art loads until that kata starts. The katas end 0.02-0.67 tiles from where they began (the bow-out walks back to the middle).
- **Download:** 41 MB of new kata art in the app (both bodies). A player loads only their own body's pack for the kata they start: Pinon 1 6.0 MB, Pinon 2 5.1, Pinon 3 4.4-4.5, Nahanchi 3.8-3.9. Keon and David and Goliath stay about the same size.
- **Waiting on Jay:** the tap lists and arrows (45-degree lines shown as front/back), the 14 new button names, Nahanchi count 3 (the motion has no position for it), and kiai: only where the sheets say (Pinon 1 count 11, Pinon 3 count 6; none in Pinon 2 or Nahanchi). Nahanchi's first tap is long (the salutation plays in it, about 7 s).
- **Not checked:** on a real phone; the pictures only as still frames and sheets, not watched as video.
- **Next:** Jay looks at the previews and plays the preview link; OK (or changes) for the art, names and prices; decide whether the Floor Keeper should also pause (can't be hurt) while it transforms.

## One menu look: U-KIT (2026-11-23, branch `claude/unified-ui`, from `claude/visual-overhaul`)
- Jay's playthrough note: the menus looked like three different games. Jay approved the unified mockup (Archero 2 / Survivor.io style), the two fonts, and all menus. Details in decisions.md (U-KIT).
- New `ui/kit.ts` (the one look), Lilita One + Nunito bundled, every button restyled through `button()`, and every menu moved onto the kit (list in decisions.md).
- Checked in a real browser on a small (667 × 375) and a large (932 × 430) phone: Training Board, My Path, the Book, Equipment, Practice Kata, the Shop, the Look screen, Street Smarts, the title.
- 1,685 tests pass (16 new); type checks and both builds pass. Not on `main`.
- **Next:** Jay plays the menus on his phone and says what to change; then copy to `main` with his OK.

## Dec 16: menu look merged and upgraded (branch `claude/menu-look`)
- Jay asked for the unmerged Nov 23 menu work, then for it to be upgraded before the beta link goes out. Details in decisions.md (Dec 16).
- Merged `claude/unified-ui` onto `main` (17 files clashed; settled by hand), then the upgrades in `ui/kit.ts`, `ui/button.ts`, `ui/shop.ts`, `HomeScene`, `SetupScene`, `StreetSmartsScene`.
- All tests pass (1,941 rules, 21 game, 24 server); type checks and the beta build pass. Checked in the test browser at phone size (844 x 390) with no errors: title, name, belt, Look, Training Board (three tabs), My Path, the Book (four tabs), Equipment, Shop, Settings, Practice Kata, Street Smarts, and a Tower room starting.
- Not checked: a real phone; speed on a slow phone (the drifting lights and extra shading are new drawing work); celebrations and the Insight picker were not opened.
- Pictures: `drafts/menu-look-dec16/`.
- **Next:** Jay looks at the pictures; with his OK and green checks, copy to `main`.
- **Live (Dec 16, Jay: "Put it live"):** the menu look is on `main`; GitHub's checks and Cloudflare's build were green on the branch first. Still to do: Jay plays it on his phone before the beta link goes out.
- **Practice menus restyled (later Dec 16):** `ui/kataPractice.ts` (`menuCard`, `practiceRow`) and `ui/drillPractice.ts`. Seen at phone size: Practice Kata and the Practice chooser. Not seen: the self-defense and kick lists (same card and rows; my new white-belt test player had none to list). All tests pass. On the branch; waits on Jay's OK for `main`.
- **Dojo markers and the practice step in the guide (Dec 17):** gold "stand here" rings at every spot with a button in Action Zone (`addStandMarker` in `ui/exitCue.ts`, placed by `InsideScene.standMarkers`), and two new guide lines in `content/tutorial/chapters.json` (`practice`, `rings`; words wait on Jay's OK). Seen at phone size with no errors: the rings at the logo, Bible, bags, boards, star wall and Pro Shop, and the whole guide stop. All tests pass. Not checked: a real phone. On the branch; waits on Jay's OK for `main`.

## Dec 17: name screen keyboard fix (branch `claude/name-keyboard-fix`)
- Jay's phone (Chrome app on iPhone): on the name screen the keyboard opened and closed again at once.
- Cause: the keyboard opening changes the screen size; the name screen redrew and replaced its two typing boxes with new ones, so the tapped box was gone. Fix in `SetupScene.showFields`: the boxes are kept while they are on screen.
- Checked: all tests (1,941 rules, 21 game, 24 server), type checks and both builds pass. In the test browser the selected box now survives a size change (before the fix it was deleted). No automatic test was added: a test of page typing boxes needs a new tool (a pretend browser page), which needs Jay's OK.
- Not checked: a real iPhone.
- Preview: https://claude-name-keyboard-fix-dojo-ascent.jay-lindemuth.workers.dev/
- **Next:** Jay tries the name screen on his phone; with his OK and green checks, copy to `main`.
- **Live (Dec 17, Jay: "Put it live"):** the fix is on `main`; GitHub's checks and Cloudflare's build were green on the branch first, and the live link serves the fixed build. Still to do: Jay tries the name screen on his iPhone.
- **Live (Dec 17, Jay: "Words OK, go live"):** the dojo markers, the two new guide lines (approved by Jay) and the Practice Kata restyle are on `main`, merged with the name screen keyboard fix that was already there. GitHub's checks and Cloudflare's build were green; the live build contains the new lines and the marker. Still to do: Jay plays it on his phone.

## Dec 17 (later): Pinon 1 buttons in Jay's terms and 45-degree arrows (branch `claude/pinon1-terms`)
- Jay played Pinon 1 live: the buttons didn't use his terms, and 45-degree lines need their own arrows. Done for **Pinon 1 only**; details in decisions.md.
- **Arrows:** four corner arrows (front-left, front-right, back-left, back-right; keys Q, E, Z, C) in `ui/kataPractice.ts`, slightly smaller than the cross. Only a kata that uses one shows them (`kataUsesDiagonals`); every other kata keeps the four-arrow cross. The direction words for Watch and Hint are in `content/dojo/kata-voice.json`.
- **Pinon 1:** 27 taps (the request said 28; Jay's list has 27), 13 buttons. New: High Block / Outside Block, Trap, Punch Across, Step Up; renamed: Front Kick / Outside Block (was Kick and Backfist), Push Block (was Reinforced Block). Trap and Step Up bring no training partner attack.
- **Clips:** re-cut for both bodies, one per tap. The motion is unchanged: the 21 unchanged taps match the old clips picture for picture, and each split tap starts and ends on the same picture as before. Every join between taps is smooth. Size about the same (6.0 / 6.1 MB per body).
- **Checked locally at phone size (844 x 390), both bodies:** tapping through all 27 taps (each plays its own clip, no misses, the hero stays on each clip's floor track) and Watch (all 27 clips in order). Keon still shows the plain cross. All tests (1,948 rules, 21 game, 24 server), type checks and both builds pass.
- **Not checked:** a real phone; the new clips watched as video (checked as stills and by comparing pictures).
- **Next:** Jay plays Pinon 1 on the preview link; with his OK, copy to `main`, then redo Pinon 2, Pinon 3 and Nahanchi the same way.
- **Dec 19 (Jay played the preview):** Step Up's arrow changed from back to back-right; everything else approved ("right and good to go"). Only the arrow changed; the clips are the same.

## Dec 19: Pinon 2, Pinon 3 and Nahanchi in Jay's terms (branch `claude/kata-terms-p2-p3-nahanchi`)
- Jay: "do pinon 2, pinon 3 and nahanchi the same way" (as Pinon 1). Three choices asked and answered first; details in decisions.md.
- **Pinon 2:** the 45-degree lines use the corner arrows (counts 4-5 back-right / back-left, spear hands front-left then front-right). Taps and clips unchanged.
- **Pinon 3:** 21 taps (was 19): the two turns to the rear are taps, Hand to Back and Fists on Hips. Clips re-cut for both bodies; the motion is unchanged (17 unchanged taps match picture for picture; each split tap starts and ends on the same picture as before; every join smooth).
- **Buttons:** Outside Block / Low Block (was Double Block), Punch Across in Nahanchi (Cross Punch removed), Elbow / Punch Across (was Elbow and Cross Punch).
- **Checked locally:** tapping through all three katas (21, 21, 20 taps; each plays its own clip, no misses), Pinon 3 on both bodies; at phone size (844 x 390) Pinon 2 shows the eight arrows and Pinon 3's longer button names fit. All tests (1,949 rules, 21 game, 24 server), type checks and both builds pass.
- **Not checked:** a real phone; Watch mode for these three.
- **Next:** Jay plays the three on the preview link; with his OK, copy to `main`.

## Dec 20: Jay's black belt playthrough notes (branch `claude/tutorial-notes-dec20`, not on main)
- **Done:** the yard kid out of the wooden stack; hair styles 13-18 keep their hair when the hero catches the light; the tutorial is the same for every belt (white belt numbers, only COUNTER, DASH and Spin Kick); the new keep-moving step at the first Shadows; Nahanchi re-cut to Jay's 20 taps with his button names and arrows. Details in decisions.md (Dec 20).
- **Why a black belt hit and was hit so much harder:** monsters grow with each belt (a black belt's have about 14 times the health and 12 times the hitting power of a white belt's) and the hero's strength comes from real training; the tutorial used those real-belt numbers.
- **Played in the test browser (phone size 844 x 390) as a brand-new black belt:** name, belt and look screens, the opening with hair style 14 (hair stays on during the catch), the yard (all four kids on grass), the first Shadows room: only Spin Kick, DASH and COUNTER show, hits read 6 (the white belt number), the three misses count up, "They missed!" shows and "Now walk close" follows.
- **A second session** was started for Jay's other request (self-defense practice as full sets of 5, with a way to practise one alone): branch `claude/self-defense-sets-...`.
- **Found, not fixed:** the test link `?room=intro` starts a normal climb after the opening, not the tutorial (use `?tutorial=1` as a new player instead). Shop hats, outfits and back items have no catch-the-light pictures either, so they would vanish for that moment if the tutorial is replayed from the Book while wearing one (a new player never wears one).
- **Nahanchi clips:** only clips 1 and 2 were re-drawn in Blender for both bodies (tap 1 is now 54 pictures, about 3 seconds, instead of 6; tap 2 is 104); clips 3 to 20 are the same pictures as before. Played in the test browser: the pad shows the new buttons, and the first five taps (Check the Kick, Ridge Hand / Trap, Low Block, Punch Across, Outside Block) each play their clip with no miss and the hair on. The step counter starts at "Step 2 of 14" because Check the Kick sits on the sheet's count 2.
- **Note for the next kata re-cut:** the kata picture list (`sprites-kata/body-*/player-*.json`) on main had lost the hair tracks of Pinon 1-3 and Nahanchi (the packed game files still have them). Nahanchi's were re-made today for all 20 clips; Pinon 1-3 need `hair_pin.py track` run again before their packs are next re-imported, or their hair will not follow the head.
- **Checked:** all tests (1,952 rules, 21 game, 24 server), type checks and both builds pass.
- **Not checked:** a real phone; the whole tutorial in one unbroken run (the Shadows room was reached with the test jump); Nahanchi's taps 6 to 20 by hand (the automatic test taps all 20); Nahanchi on the girl's body; Watch mode.
- **Waiting on Jay:** play the preview link; OK on two draft lines ("Oops! Keep moving. Try again." and "Now walk close. You strike by yourself!"); confirm Claude's readings of the Nahanchi list (decisions.md, Dec 20); then the go-ahead for `main`.
## Dec 20: full self-defense sets (branch `claude/self-defense-sets-d1fc70`)
- Jay: self-defense should play as the belt's full set of five, with a way to practise just one. Plan and words OK'd by Jay; a mistake keeps going. Details in decisions.md.
- **Built:** the rules (`packages/sim/src/drillSets.ts`, 12 tests), the Full Set row on each belt's tab, the set pad (`SetPad` in `apps/client/src/ui/drillPractice.ts`) and the hook-up in the Action Zone room. Single techniques, kick combos, Sensei Calls and kata are unchanged.
- **Checked locally at phone size (844 x 390):** the Full Set row on the White, Yellow and Orange tabs; White's set played through (#1 to #5, each with its own buttons, a miss counted and the set carried on, finish card "Set complete! Every one clean! +300 coins"); the stars and clean counts on the set and on each technique afterwards; Watch stepping through all five. All tests (1,961 rules, 21 game, 24 server) and type checks pass.
- **Not checked:** a real phone; the Yellow to Red sets played to the end (same code, different data); the spoken number ("Number 2!") by ear.
- **On `main` (Jay, Dec 20: "Copy to main"):** GitHub checks and the Cloudflare build were green; `main` had not moved, so it was a straight copy.

## Dec 20: beta tracking gaps (branch `claude/beta-tracking-gaps`, cut from `main`; not on main)
- **Checked first:** tracking on the live link works end to end (the database answers, the report code is set).
- **Built:** the tester number in Settings; Send feedback on the Home Dojo screen and on the knocked-out / rest card; notes for cut scenes (watched or skipped), settings changes, full self-defense sets and where the feedback box is opened; four new report tables. Details in decisions.md and docs/beta-tracking.md.
- **Checked in the test browser at phone size (844 x 390):** the Home Dojo button opens the box and Cancel comes back; Settings shows "Tester T-..."; changing music, reduced motion and difficulty each write a note; the knocked-out card's button opens the box, Cancel returns to the card and does not go home (the card was put up by hand in a practice room, not by a real knock-out).
- **Not checked:** a real phone; the cut scene note and the full set note in play (type-checked only; the report tables for them are tested with sample notes); the Home Dojo button at a smaller phone size.
- **Next:** Jay's OK, then copy to `main` so the notes are being gathered before testers start. Notes only reach the database from the live link.
- **Keep-the-save request added (later Dec 20):** the game asks the browser not to clear the save by itself, and notes the answer (`storage`, `kept` yes/no). Checked in the test browser: the request runs with no error and the note is written. Not checked: an iPhone, where it matters most.
- **Nahanchi's opening corrected (Jay, later on Dec 20):** the salutation plays by itself as the ready position (clip 0, 30 pictures); then Check the Kick with the step right (32 pictures), Ridge Hand (46), Elbow / Trap (35). 21 taps. Clips 0 to 3 were re-drawn for both bodies; the old clips 3 to 20 were renumbered 4 to 21 (same pictures); hair tracks re-made for all 22. The clip cutter (`make_kata_clips.py`) now knows `ready` and `into`. Played in the test browser: the salutation, then the first four taps with no miss. Tests, type checks and both builds pass. Not checked: how long the pad waits after the bow on a real phone (it should be about a second and a half), the girl's body, taps 5 to 21 by hand. The earlier "Step 2 of 14" and clip-count notes above are replaced by this.
- **On `main` (Jay's OK, Dec 20):** the tutorial notes and Nahanchi's corrected opening. Still not tried on a real phone by Claude; the forward arrows on Outside Block / Low Block and Backfist / Trap and the Double Strike rename are Claude's readings Jay has not commented on.

## Dec 20 (evening): self-defense #27, #29, #30 (branch `claude/self-defense-27-29-30`)

- **Done:** Hands Up removed as a step from #29 and #30 (2 steps each; the hands-up motion opens the first step); #27's Leg Sweep and Slam joined into Leg Sweep / Slam (5 steps). Step pictures joined for both bodies and the red-belt packs re-imported.
- **Checked:** all tests, type checks and both builds pass. In the test browser the Red Belt list shows the new step counts, #29 shows no Hands Up button and was tapped through twice with no misses. The joined pictures were looked at as contact sheets (#29 step 1, #27 step 5): one continuous motion.
- **Not checked:** the hero on screen during these techniques (the test jump leaves the hero behind the bleachers), #27 and #30 tapped by hand, the Red Belt Full Set, the girl's body, a real phone.
- **Waiting on Jay:** play the preview; OK on the name "Leg Sweep / Slam"; then the go-ahead for `main`.
- **On `main` (Jay's OK, Dec 20):** the #27, #29 and #30 changes. Still not tried on a real phone by Claude.
- **On `main` (Jay, Dec 20: "Copy to main"):** `main` had moved (today's tutorial notes and Nahanchi's opening), so it was joined in first with no clashes; all tests (1,964 rules, 21 game, 25 server), type checks and the beta build passed on the joined version, and GitHub's checks and the Cloudflare build were green. The live link serves the new build, its database still answers and the report code is still set. Still to do: Jay sees his own tester number in Settings on his phone and sends the Home Screen instruction to parents.
