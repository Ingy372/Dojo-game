# Decisions

A record of choices already made, newest at the bottom, so settled questions aren't re-debated. Read this every session.

## Open questions for Jay

Anything waiting on Jay's answer goes here. When he answers, the answer moves into the log below and the question is removed.

(None right now.)

## Milestone 0 — Setup (2026-10-05)

- **Docs live in `docs/`.** framework.md, core-design.md and MILESTONE_PROMPTS.md were uploaded to the main folder and moved into `docs/` to match CLAUDE.md.
- **Repository name.** The GitHub repository is `Dojo-game`; the project is Dojo Ascent. No rename needed.
- **Phaser 3, pinned.** npm now installs Phaser 4 by default; we pin Phaser 3 (3.90) as CLAUDE.md specifies.
- **One project, three parts (npm workspaces).** `apps/client` (the game) and `packages/sim` (the rules) are installed and built together from the main folder. Commands: `npm run dev`, `npm run build`, `npm test`.
- **Landscape in the browser.** A phone browser can't force sideways mode, so in portrait the game shows "Turn your phone sideways to play." The phone apps (milestone 8) will lock landscape properly.
- **Safe areas.** The page background fills the whole screen, while the game itself sits inside the phone's safe area, so nothing is hidden under a notch or home bar.
- **Ready for Capacitor, not installed.** The build uses relative paths and outputs to `apps/client/dist`, which is what Capacitor expects. Capacitor itself is installed in milestone 8, keeping the project small until then.
- **Pause in the background.** The game loop sleeps when the page or app is hidden and wakes when it returns.
- **Hosting.** Jay created the Cloudflare project as a **Worker** named `dojo-ascent` (Cloudflare's newer option) instead of a Pages project. It serves the built game as static files, set up in `wrangler.jsonc` (assets folder `apps/client/dist`). Cloudflare runs `npm run build` and then deploys on every push. The `main` branch becomes the live link, and other branches get preview links.
- **`main` is the live game.** Cloudflare builds and publishes the `main` branch, and its "Visit" link is the one Jay bookmarks on his phone. Claude works on a separate branch and copies the work onto `main` only with Jay's OK (approved for milestone 0 on 2026-10-05; ask again each milestone).

## Milestone 1 — Movement (2026-10-06)

- **No milestone 0 fix needed.** The updated CLAUDE.md and design docs (phone apps, landscape, multiplayer-ready, Power Rating, gradual unlocks, launch scope) didn't change anything milestone 0 had built.
- **Rooms are data files** in `content/rooms/`, drawn as rows of text (`#` wall, `.` floor, `P` player start). The rules package checks each room when it loads (same row widths, walls all around the edge, exactly one start) and gives a clear error if something is wrong. The checks are hand-written, so no new library was needed.
- **Distances are measured in tiles.** Walking speed is 4.5 tiles per second and the character is a circle 0.84 tiles wide. Both live in `packages/sim/src/config.ts`.
- **Stick appears where the thumb lands** in the bottom-left area of the screen (Jay approved). Pushing further goes faster, and a small dead zone stops a resting thumb from drifting. Anywhere else on screen is tap-to-move, and holding and dragging keeps steering. The bottom-right is kept free for the ability buttons.
- **Tap-to-move walks around walls.** It uses a route-finder over the tiles and then takes straight lines wherever possible. Tapping a wall walks to the nearest open spot. Using the stick cancels a tap.
- **Smooth drawing.** The rules move 20 times a second, and the Phaser game blends between those steps so motion looks like 60 frames a second.
- **Ready for multiplayer and the server.** The world is plain saveable data with a player ID for each player. Players are updated in a fixed order, and the rules only use basic math, so every phone and the server get exactly the same result.
- **The view shows 8 tiles top to bottom** on every phone, and the camera follows the character.
- **Bigger character (Jay's feedback).** After testing, Jay asked for a slightly bigger character so gear and cosmetics will be easier to see later. The body went from 0.7 to 0.84 tiles wide and the view zoomed in from 9 to 8 tiles tall, making the character about 35% bigger on screen. The body stays under 1 tile wide so it still fits through one-tile gaps.
- **Testing on the live link.** Branch previews are hard to find on Cloudflare (they're under Deployments → View build history → Preview), so for milestone 1 Jay chose to test on the live `main` link instead (approved 2026-10-06). Still ask before copying onto `main` each milestone.

## Milestone 2 — Combat core (2026-10-06)

- **All combat numbers in one place:** `packages/sim/src/config.ts` (`DIFFICULTY` and `COMBAT`). The starting values from CLAUDE.md are used as written: counter window 10 / 6 / 4 ticks (Guided / Standard / Challenge), Rooted Form +2 ticks, Focus +5 per hit and +25 per Perfect Counter, combo bonus +5% / +10% / +15% at 10 / 20 / 30 hits, two attackers at once, and the damage formula.
- **Enemies are data files** in `content/enemies/` (first one: `brute.json`), checked when loaded. Every enemy attack must have at least half a second of warning, or the file is refused. Rooms list where enemies start (`"enemies"` in the room file, counting columns and rows from 1).
- **Starting player stats** (until milestone 4 links real profiles): Health 100, Power 10, Guard 0.
- **The brute:** Health 120 (about 15 basic hits), Power 25 (a Hit takes a quarter of your health), Guard 25, slow walker, 0.8-second wind-up on Standard. Only a Perfect Counter staggers it; normal hits don't interrupt its wind-up.
- **Telegraph:** when the brute winds up, a red circle appears on the floor where the hit will land and fills from the middle; when it reaches the edge, the attack lands. The brute also swells and turns red, a "!" pops up, and a rising sound plays. The danger area is fixed when the wind-up starts, so stepping out of it always avoids the hit.
- **Counter timing:** pressing Counter starts a short guard pose (0.5 s, no walking). If the attack lands within the window after the press, it's a Perfect Counter; if it lands later in the guard pose, it's a Block. If the guard pose ends with nothing to counter, the button rests for 0.5 s, so tapping it nonstop doesn't work.
- **Strike (for now):** costs 30 Focus; one heavy hit (2.5× a basic hit) with a short lunge. The "tap in rhythm for a 3–5 hit chain" version comes with more abilities later.
- **Automatic basic attacks** hit the nearest enemy in reach every 0.6 s, even while walking.
- **Defeat in the practice room:** a soft fade and Sensei helping the hero up ("Sensei helps you up." / "Every fall is part of training.", B-MASHER-d1; was "Ouch! Back to the start."), then the player is back at the room start with full health. Focus and combo reset, and the room's enemies reset too. Nothing is lost and nothing ends. A Tower run's knock-out is the B-MASHER-d1 flow below.
- **Beaten enemies come back after 4 seconds**, so there's always something to practice on.
- **Game feel lives in the game, not the rules:** the short freeze on impact, screen shake, flashes, sparks, damage numbers and sounds are in `apps/client`. The freeze pauses the game for a split second on this phone only; in co-op later it will become a visual-only freeze so players stay in sync.
- **Sounds (narrowed by R-PREMIUM-b3, 2026-10-26):** the events listed in `content/settings/sfx.json` play free CC0 sound files from `assets/audio/sfx/` (Kenney packs and one OpenGameArt 8-bit pack, licences copied alongside). Every other sound is still made in code, and each file event falls back to its code sound if the file can't load. No new libraries. Sound switches on at the first tap, as phones require.
- **Jay's first playtest (2026-10-06):** Standard feels right for about ages 10 and up. The brute's pace is perfect, and its damage (4 Hits to defeat with no boosts) is right. Enemy attacks may need raising later once gear, stances and perks make players stronger.
- **Guided (easy) timing, second version (Jay, 2026-10-06).** The first try (a 14-tick window inside a 1.5× slower wind-up) made the timing feel loose: pressing half a second into the wind-up still worked. Now the danger circle **fills at the same speed on every difficulty** to "nearly full" (85%), then **holds nearly full while the Perfect Counter window is open**, creeping to the edge with a thicker, brighter ring. Easier difficulties hold longer instead of slowing the whole wind-up: Guided 10 ticks (0.5 s), Standard 6 (0.3 s), Challenge 4 (0.2 s, with a 20% faster fill). This replaces the "1.5× / 0.8× telegraph" rule from core-design section 4. Standard's total wind-up is unchanged.
- **Block zone on every difficulty:** the guard pose lasts at least 4 ticks past the window, so a slightly early press is a Block, and anything earlier is a Hit.
- **Testing difficulty by link:** until the difficulty choice arrives (milestone 7), adding `?difficulty=guided` or `?difficulty=challenge` to the game's link picks it. Without it, the game uses Standard.
- **For milestone 3 (Jay's design note):** grunts should move faster than brutes. That supports two play styles: running to separate fast grunts from slow brutes and dealing with them one group at a time, or standing ground with Block and Counter.
- **Overlapping attacks stay as they are (Jay, 2026-10-06).** One Counter press covers only one attack. If two enemies' hits land at the same moment, the second is a Hit. This is realistic (you can handle two attackers whose timing is offset, but not two swinging at once from different sides) and forces judgement calls.
- **A successful Counter or Block resets the Counter button right away** (confirmed by Jay). The button only rests after a press that countered nothing.
- **Dash button (to build in milestone 3).** The answer to two attacks landing at once is to get out: a Dash button that moves the player quickly out of danger before the attack hits. Details (distance, cooldown, button placement next to Strike and Counter, and how it relates to the "escape" Technique Seal in core-design section 4) are to be planned with Jay at the start of milestone 3.

## Milestone 3 — A full floor (2026-10-06)

- **Dash (Jay, 2026-10-06):** a button above Counter. A quick burst of 2.5 tiles over 0.25 s in the stick's direction (or the way the player faces), with a 1.5 s recharge shown as a ring. **No protection while dashing:** the player must react in time. If testing shows it's too hard, a short "can't be hit mid-dash" moment can be added. You can't Dash while holding the Counter guard pose. Numbers are in `COMBAT.dash`.
- **Defeat during a run (Jay):** the run ends and the player goes home with **everything found so far**. Jay would prefer something more punishing later (like losing the run's items); revisit if runs feel too easy.
- **Wearable gear now (Jay):** gear can be worn from the Home Dojo, with green up / red down arrows comparing it to what's worn. The arrows use a hidden gear score (never shown, like Power Rating).
- **Swarmers and grunts are the same enemy (Jay).**
- **Three enemy types plus a boss**, all data files in `content/enemies/`:
  - *Swarmer:* small and fast (3.2 tiles/s, faster than the brute's 1.8), Health 30, a quick jab with a 0.6 s warning. Comes in groups.
  - *Shield Guard:* basic attacks bounce off with a "CLANK" (no damage, no Focus). A Strike or a Perfect Counter breaks the shield; it grows back after 6 s.
  - *Floor Keeper (boss):* Health 520, takes turns between a ground slam and a wide sweep all around itself (Dash out or Counter it), and calls in two swarmers at half health.
- **Enemy files can now list several attacks** (`"attacks"`), a `"shield"`, `"boss": true` (allowed to be bigger than a tile; only for open rooms), `"summon"`, and a placeholder `"color"`. Every attack still needs at least 0.5 s of warning or the file is refused.
- **Kung fu circle:** still at most two enemies winding up at once. Enemies waiting their turn now circle the player a little outside their reach instead of crowding in, and enemies no longer stand inside each other.
- **A floor is 7 rooms:** 6 rooms chosen through doors, then the boss. The first room is always a battle. After each room, 2 or 3 doors appear (battle, challenge, treasure, rest), always including at least one fight, never two rest shrines in a row; before the boss there's only the boss door. Door chances are in `FLOOR` in the settings file.
- **Room library:** 10 hand-made rooms in `content/rooms/` (5 battle, 2 challenge, 1 treasure, 1 rest, 1 boss). Room files now have a `"kind"`, door slots `D` in the outer wall, a chest spot `C`, a shrine spot `S`, a `"parSeconds"` (good clear time for grades), and for challenge rooms a time limit. The training room is unchanged and is now the "Practice room" on the Home Dojo screen.
- **Doors** are drawn in the top wall and open (glowing, with a label) once the room is done: all enemies beaten and any chest opened. Walk into a door to go through.
- **Challenge rooms:** a harder fight with a countdown. Clearing in time makes the chest give 3 items, Uncommon or better (otherwise 2 normal items).
- **Rest shrine:** walk to it to restore 60% of max health. Health carries over between rooms.
- **Room grades:** one point each for at least 2 Perfect Counters, taking no more than 15% of max health in damage, and clearing within the room's par time. 3 points = S, 2 = A, otherwise B. An S adds one bonus item. Numbers in `GRADES`.
- **Insights:** 9 to start (`content/insights/insights.json`): Ripple Counter, Iron Skin (Rooted); Wind Step, Double Strike, Quick Hands (Flowing); Press the Advantage, Shield Breaker, Heavy Hands (Power); Second Wind (Virtue). Pick 1 of 3 after each battle or challenge room, never the same one twice in a run. The fight is paused while choosing. Insights and charms share one list of effect types (`packages/sim/src/effects.ts`).
- **Loot:** gear only for now: hand wraps (Power), gi (Health and Guard) and charms (small effects: +Power %, starting Focus, healing on Perfect Counters). Item types are in `content/loot/gear.json`; who drops what (enemy drop chances, chest sizes) is in `content/loot/drops.json`. Rarity shares and bad-luck numbers are in the settings file (`LOOT`), as CLAUDE.md asks for starting numbers.
- **Rarity:** Common 70%, Uncommon 22%, Rare 7%, Epic 1%. No Legendaries yet (Guardians only, later). Each rarity has its own color and chime.
- **Bad-luck protection:** each run in a row without a Rare moves 3% of the chance from Common to Rare, and the 5th run in a row without a Rare is guaranteed one in its first chest.
- **Gear limit:** gear stats are capped by a placeholder white-belt limit (`GEAR_CAPS`) until real profiles arrive in milestone 4.
- **Empty slots fill themselves:** the first item found for an empty slot is worn automatically.
- **"Let go":** unwanted gear can be removed from the bag (two taps to confirm). When crafting arrives (after launch), this becomes "break down into materials".
- **No materials, teas, decorations or experience drops yet:** crafting is post-launch, decorations come with milestone 5, and levels with milestone 4.
- **Run summary and personal bests:** the Home Dojo shows the last run (rooms reached, a grade chip per room, Perfect Counters, best combo, time, items found) and personal bests (fastest floor, most Perfect Counters, longest combo, most S grades), with "NEW!" next to bests just beaten. Clearing the floor gets a modest "Floor cleared!" so real promotions can always be celebrated more.
- **Saving:** the player's profile (gear, bests, bad-luck counter) is stored on the phone (browser storage) until the game server arrives. A run in progress isn't saved: closing the app mid-run loses that run.
- **Seeded runs:** each run has a seed, so the same seed always gives the same doors, Insights and loot (needed for the server and co-op later).
- **Test links:** `?room=<room id>` starts a run in that room (for example `?room=keepers-hall` for the boss, `?room=gauntlet` for a challenge); these runs don't count toward personal bests. `?seed=<number>` repeats a run. `?room=training` goes straight to the practice room. `?difficulty=` still works.
- **Developer-only hook:** the developer build exposes the game for automated screen checks. It is left out of the published game.

### Milestone 3 — changes after Jay's first playtest (2026-10-06)

- **Jay's playtest:** 3 runs, lost the first two and won the third. One run had 1 battle room, then 5 treasure rooms in a row, then the boss. The doors are a hit. Fights felt **messy and crowded** (the frame rate itself was smooth). Swarmer and brute speeds were too close to separate them, and running to pick off swarmers had no advantage over standing and countering everything.
- **Balance simulation** (two computer players fighting the real rooms 40 times each with human-like timing mistakes): even when running, swarmers stayed about 1.3 tiles from the brute. Faster swarmers and a slower brute alone only widened that to about 2 tiles, because the brute catches up while you fight. Adding "winded" brutes made running and picking off swarmers take 60–90% less damage than standing and countering, at about twice the clear time. Standing and countering is still possible, just riskier. The simulation script was temporary and isn't kept.
- **Treasure rooms:** never two in a row, at most 2 per floor (`FLOOR.maxTreasureRooms`), and offered less often (door weight 1.2 → 0.7).
- **Speeds:** swarmer 3.2 → 4.0 tiles/s (just under the player's 4.5), brute 1.8 → 1.2.
- **Winded brutes:** a brute that chases for 4 s without swinging gets winded. It stops for 2.5 s, goes pale with sweat drops and a "huff" sound, and takes 50% more damage. Set per enemy with `"winded"` in its data file; the boss and swarmers don't get winded.
- **Less crowding:** enemies waiting their turn circle farther out (1.2 → 1.8 tiles outside their reach), and small hits freeze the action for less time (45 → 20 ms) with a lighter shake.
- **Street Smarts doors (Jay's idea, saved for milestone 6):** a door can lead to a Street Smarts room. A short story window ("A stranger tries to talk to you. What do you do?"), then the scene in the room (for example, two strangers saying "Want some candy?") with 2–3 big choice buttons, while the player keeps the stick. The right answer is a safe action, such as moving or dashing to a clearly marked exit. Agreed: a wrong choice gets no in-game penalty (no extra monsters, no lost health). Sensei shows what could have gone differently and the player tries again; the safest choice earns the reward. Jay also considered a 2–3 question quiz with penalties for wrong answers; the choice buttons cover the quiz part. Built in milestone 6, and only after Jay approves each script.

### Milestone 3 — Claude's own playtest (2026-10-06)

Jay asked Claude to test and tune the game before his next playtest.

- **Balance-testing computer player** (`packages/sim/test/balance/`, run with `npm run balance` in `packages/sim`). It plays complete runs like a student would: it reacts a moment after a telegraph starts and presses Counter with some timing error. Three skill levels: sharp (fast and accurate), typical (about a 10–12 year old) and novice. Two styles: "smart" (runs from brutes, picks off swarmers, punishes winded brutes, Dashes out of overlapping hits) and "stand" (walks up and counters everything). It prints win rate, run time, grades, where players die, and per room: time, damage, Perfect Counters / Blocks / Hits, crowding (enemies within 2.5 tiles), and how often brutes got winded. It isn't part of the normal tests.
- **What the first report showed:** the computer player cleared rooms in 5–10 s and a whole floor in about 1 min (enemies died too fast for the player's damage). All of a room's enemies rushed in at once (up to 5–6 around the player), and grades were almost all S.
- **Waves:** fight rooms now send enemies in 3 waves (the Gauntlet 4). The next wave arrives when 1 enemy or none is left, with a "Wave 2" / "Final wave!" banner, a sound, and "Wave 2 of 3" next to the room number. Practice rooms still put everyone in at once. Room files give each enemy a `"wave"`.
- **Tougher enemies:** swarmer health 30 → 40, shield 70 → 90, brute 120 → 180, Floor Keeper 520 → 700. The Training Yard has 2 brutes (3 was the deadliest room). The boss room sends 2 swarmers with the boss, then 2 more waves of helpers.
- **Catch your breath:** clearing a fight room restores 15% of max health (`COMBAT.roomClearHeal`). Without it, damage built up across the longer fights and most deaths came from being worn down.
- **Fairer grades:** the Perfect Counter point now needs one Perfect Counter for every two enemies in the room. The par time adds up each enemy's `"parSeconds"` (swarmer 2.5, shield 5, brute 8, boss 25) unless a room sets its own.
- **Less loot from enemies:** swarmer 3.5%, shield 10%, brute 15% (about 11 items per run instead of 16, so Rares stay special).
- **Challenge time limits:** Gauntlet 2 minutes, Shield Wall 100 seconds (they have more enemies now).
- **Results after tuning** (80 runs per row):

| Player | Smart play wins | Stand-and-counter wins |
| --- | --- | --- |
| Sharp, Standard | 100% | 100% |
| Typical, Standard | 93% | 78% |
| Novice, Standard | 41% | 29% |
| Novice, Guided | 99% | 96% |

  Smart play is clearly rewarded. Most deaths are at the boss. Average crowding is about 1.5–2 enemies near the player, and the worst moments are about 3–5 (up to 6 in the Gauntlet).
- **Run length is still the open question.** The computer player takes about 2–2.5 minutes of fighting per floor. People are slower (moving, reading cards, picking doors), but by how much is unknown. Jay will report his run time (shown in the run summary), and we'll tune toward 10–15 minutes with more waves or more rooms if needed.

### Milestone 3 — run length (Jay, 2026-10-06)

- **Jay's second playtest:** waves made fights much cleaner. Leading swarmers away works, and winded brutes are worth chasing (the +50% damage is "perfect"). His run took about 5–6 minutes in real time (2:43 of room time on the summary, plus reading the Insight cards).
- **Runs are 5–7 minutes, not 10–15 (Jay's choice).** Phone sessions are short: 15–30 minutes means a few runs, not one long one. Updated in `core-design.md` (the five loops table) and `framework.md` (session length, milestone 3's "done when").
- **Floors are now 8 rooms:** 7 chosen through doors, then the boss (`FLOOR.roomsBeforeBoss` 6 → 7). The balance report barely changed (typical player still wins 93% playing smart), and fight time grew by about 10%.

### Milestone 3 — final changes (Jay, 2026-10-06)

- **No skipping fights:** Jay found that picking rest, treasure, rest, treasure... avoided fighting all the way to the boss. Now, **after a treasure room or a rest shrine, every door leads to a fight** (battle or challenge), and rest shrines are capped at 2 per floor (`FLOOR.maxRestRooms`), like treasure rooms. A floor now always has at least 4 fight rooms plus the boss, and at most 3 calm rooms.
- **Run length (5–7 minutes) is OK for now** (Jay).
- **Dodge-only attacks (Jay's idea, for milestone 10):** an enemy attack that can't be Countered or Blocked, only dodged by moving or Dashing out of the way. It's revealed as players climb to higher Tower tiers, as one of the "new enemy mechanic per tier" additions in milestone 10. It must look clearly different from normal telegraphs (for example a striped purple danger zone with a double "!!"), still give the usual warning time (it's still telegraphed, so never unavoidable), and come with a Sensei's Lesson the first time it appears. Not built yet.

## Milestone 4 — Training link with fake data (2026-10-07)

- **Action Zone's curriculum (Jay, 2026-10-07):** White Belt Basic Form 1, Yellow Basic Form 2, Orange Keon, Green David and Goliath, Blue Penon 1, Red Penon 2, Red/Black Penon 3, Brown Nihanchi, Brown/Black Possi, then Black Belt. Self-defense techniques have no names, just numbers, and keep counting (white #1–5, yellow #6–10, …). Kick combos are numbered too: Kick Combo 1 at white up to Kick Combo 7 at red/black. Brown and brown/black have no new kick combo. Black belt has Kick Combos 8–12 (12 in all for now).
- **The curriculum is data, not code.** It lives in the fake profiles (`fixtures/`), shaped like Nic's feed, so another school only needs its own curriculum.
- **Three fake profiles = one student ("Sam T.") at three points in time:** (1) brand-new white belt, (2) six weeks later with 3 sign-offs (Basic Form 1, Self-Defense #1, #3), the Respect stripe and class today, (3) yellow belt with all 7 yellow requirements signed off, Respect earned again (rank II), Great Effort earned at white, approved to test with a test date, and white belt's Self-Defense #4 still a catch-up item. Switching forward plays the reward moments, and white → yellow plays the promotion ceremony.
- **Fake profiles always look fresh:** their dates are moved so the profile's "last update" is now (testing only; real feeds are never moved). That keeps "class today" and the Blessing working whenever Jay tests.
- **Feed shape (for Nic, framework section 14).** These are the extras the game needs beyond the section 14 list:
  - the school's full curriculum per belt (requirement ids, types and names), so the legacy grant can unlock earlier belts' abilities
  - per belt: color, second color for striped belts, black belt degree, typical months in rank, and classes before testing
  - `attendance.classesInRank` for the sundial
  - `testing.approved` and `testing.testDate` for Sensei's Seal
  - which belt each catch-up item belongs to

  The game checks every profile when it loads and gives a clear message if something is wrong.
- **Abilities map in curriculum order** (`content/abilities/abilities.json`): the n-th kata unlocks the n-th Form, the n-th kick combo the n-th Strike upgrade, and the n-th self-defense technique the n-th Technique Seal. Powers exist for white and yellow belt so far. Later belts still unlock their ability, with the power "arriving in a later update" (milestone 10). Each ability card shows the real technique name, who signed it off and when.
- **Every power has a real reason (Jay, 2026-10-07: "make it make sense, but don't sacrifice the fun").** Jay asked Claude to choose the powers and give each a reason he could explain to a student. Rule of thumb: the game power does what the real technique teaches. Everything is in `content/abilities/abilities.json`.
- **Forms (from kata).** Kata teach stance, balance and movement, so each Form changes how you stand and move. A **Form button** appears once a kata is signed off and switches between up to 3 earned Forms plus the Beginner's Stance; the current Form's name shows under the button.

  | Kata | Form | What it does | Why |
  | --- | --- | --- | --- |
  | (everyone) | Beginner's Stance | Nothing changes | The starting point before any kata |
  | Basic Form 1 | Rooted Form | +2 ticks of Perfect Counter window, +30% Guard, 15% slower | The first form builds a strong, balanced stance and blocks. A rooted stance makes you harder to move and steadier to counter from, but slower on your feet. |
  | Basic Form 2 | Flowing Form | 15% faster movement, 20% faster attacks | The second form adds stepping and turning. Moving well between techniques makes you quicker. |

  Idea for later belts (milestone 10): David and Goliath (green) could become a Form that does extra damage to big enemies and bosses. The small one beats the giant.
- **Strike upgrades (from kick combos).** A kick combo is several kicks chained together, so each combo upgrades the Strike button. They stack; there's no loadout screen yet.

  | Kick combo | Upgrade | What it does | Why |
  | --- | --- | --- | --- |
  | Kick Combo 1 | Follow-up Kick | Strike adds a second kick | Your first combo teaches you to follow one kick with another. |
  | Kick Combo 2 | Quick Combo | Strikes cost 8 less Focus | With more combos practiced, they flow without wasted effort, so each one costs less energy. |
- **Technique Seals (from self-defense).** Real self-defense teaches seeing the attack coming, blocking, getting the attacker off-balance, creating distance and getting away safely. Each Seal upgrades the Counter (Counter is the game's self-defense move), and all earned Seals are always on.

  | Self-defense | Seal | What it does | Why |
  | --- | --- | --- | --- |
  | #1 | Off-Balance | Perfect Counters stagger half a second longer | A good technique leaves the attacker off-balance. |
  | #2 | Escape Step | A Block instantly recharges Dash | Block, then get away: escape is the goal of self-defense. |
  | #3 | Sweep | A Perfect Counter also knocks into enemies close by | Taking one attacker down can trip up the ones next to them. |
  | #4 | Steady Breath | +3 Health per Perfect Counter | Staying calm and breathing under pressure keeps you going. |
  | #5 | Strong Block | Blocks take 10% less damage | Practiced blocks absorb more. |
  | #6 | Sharp Eyes | +1 tick of Perfect Counter window | Awareness: you see the attack coming a moment sooner. |
  | #7 | Create Distance | Blocks shove the attacker back (20% of the hit bounces back) | Pushing an attacker away to make space. |
  | #8 | Disarm | After a Perfect Counter, that attacker's next attack does half damage | Taking away what they're attacking with. (This replaced an earlier "+10 Focus" idea that had no real link to disarming.) |
  | #9 | Throw | Perfect Counter hits are 25% stronger | A throw turns the attacker's own force against them. |
  | #10 | Follow Through | Off-balance (staggered) enemies take 15% more damage | Finish the technique while the attacker is off-balance. |
- **Virtues (from character stripes).** A Virtue is used with a full Focus meter (all of it) from a **Virtue button** that appears once a stripe is earned.

  | Stripe word | Virtue | What it does | Why |
  | --- | --- | --- | --- |
  | Respect | Shield of Respect | Soaks up 40 damage for 6 s | Respect protects: people who show respect are protected by others. In co-op (later) it shields the whole party. |
  | Great Effort | Second Wind | Restores 30% Health and gives back half the Focus | Great effort means pushing on when you're tired. |
  | Self-Discipline | Perfect Discipline | Every Counter is Perfect for 3 s | Discipline is control and precision. |

  Each rank above I (the same word earned again) is 25% stronger (bigger shield, longer discipline), because practicing a virtue for longer makes it stronger. The Virtue taken into fights is the highest rank, then the most recent (a loadout choice comes later).
- **The Insight "Second Wind" is renamed "Rally"** so it doesn't clash with the Great Effort Virtue.
- **Levels:** cap 10 per belt tier (white 10, yellow 20). Each level adds +3 Health and +0.4 Power. Runs give experience per room cleared (battle 12, challenge 16, treasure/rest 4, boss 40, plus 20 for clearing the floor). Each tier's experience is set so a typical player (8 runs a week, about 110 experience a run) reaches the cap at 75% of the belt's typical time in rank. At the cap, experience stops for now; overflow into materials and Mastery comes after launch. All numbers are in `PROGRESSION` in the settings file.
- **Typical time in rank (Jay, 2026-10-07):** white through blue test every 3 months; red to red/black 6 months; red/black to brown 6 months; brown to brown/black 9 months; brown/black to black 1 year. At Action Zone black belt is 1st degree; the wait to 2nd degree is 2 years (Jay, 2026-10-23; see the work-board decisions below). White to black takes about 4–5 years.
- **Classes before testing (Jay, 2026-10-07):** 2 classes a week, with 1 week (2 classes) excused per belt; any other missed class must be made up. That makes 24 classes for a 3-month belt, 50 for 6 months, 76 for 9 months and 102 for a year. This is the Gate's time-in-rank dial. Note for Nic: DojoForge will need to count classes in rank (made-up classes included) so the dial is right.
- **Catch-up experience:** below the rank's expected level (the previous belt's cap, so a yellow belt is expected to be at least level 10), experience is doubled. A saved level above the current belt's cap (only possible when switching fake profiles) is shown capped.
- **Dojo Blessing:** a class in the last 48 hours gives +50% experience and better loot (3 points of weight move from Common to Rare on every roll). The Home Dojo shows a glow around the character and the hours left. Nothing is shown when not blessed (no punishment).
- **The Gate** is a tab in the Home Dojo:
  - one lock per requirement of the current rank, gold and lit when signed off
  - the sundial, showing classes attended out of classes before testing
  - Sensei's Seal, red and lit with the test date when approved; otherwise it reads "Lights when Sensei approves you to test" and never gives a reason
  - a pulsing "READY" when every lock is lit

  Catch-up items never appear on the Gate.
- **The Path card** sits in the Home Dojo under the buttons. It shows:
  - the next unsigned requirement of the current rank, then catch-up items (labeled "Catch-up from White Belt")
  - the next class day and the test date
  - a greyed "Video soon" until the video library is connected (milestone 9)
- **Reward moments**, biggest first:
  1. the promotion ceremony
  2. character stripes (a gold band and the stripe word)
  3. sign-offs ("Sensei Jay signed off Self-Defense #3!" with the ability unlocked; more than 3 at once are shown on one list card)
  4. Sensei's Seal
  5. the Dojo Blessing (small)

  A game level-up is only a line on the run summary. The game remembers what it has celebrated in the save, so each moment plays once.
- **First time playing (or after "Forget what I've seen"):** one welcome card lists everything the student's training has already unlocked (the legacy grant's cascade), with no ceremony, because it isn't a new promotion.
- **The promotion ceremony** has 4 tap-through steps:
  1. The character bows and the new belt is tied, with rays, confetti and the biggest sound in the game.
  2. The Gate's doors slide open on the new tier.
  3. The new belt's techniques, each with what it unlocks.
  4. The raised level cap.

  Not yet built: the trophy, the cosmetic and the new dojo room (milestone 5 and later), and the promotion card for parents (later). There are no Tower floors per tier yet (milestone 10), so a yellow belt still climbs the first tier.
- **Going down a belt** (only possible by switching fake profiles) celebrates nothing.
- **Power Rating** (`packages/sim/src/power.ts`, numbers in `POWER`): each tier's max is 1,000 per belt plus 500 per black belt degree. The sources and how they fill:
  - **Sign-offs:** signed requirements out of every requirement up to the current belt. Ranks already passed count (the legacy grant); catch-up items don't count until signed.
  - **Training Points:** 15 approved minutes = 1 point, out of 4 upgrades per ability. Points are counted, but spending them comes later.
  - **Virtues:** stripes out of 2 per belt so far.
  - **Level:** level out of the cap.
  - **Gear:** worn gear's hidden score out of the best possible at the tier.
  - **Street Smarts and Mastery:** 0 for now.

  Every source is capped at its share, so the total can never pass the rank's max (tested).
- **Hidden testing screen:** tap "Home Dojo" 5 times quickly. It lets you:
  - switch fake profiles
  - "Forget what I've seen" (replays the welcome)
  - "+1 level" / "Back to level 1"
  - see the Power Rating with its breakdown

  Power Rating appears nowhere else. This screen stays until the real DojoForge connection (milestone 9), when it should become staff-only.
- **Belt colors are drawn in code** from the belt list (two-color belts get a center stripe; stripes are white tape on dark belts, black on light ones). This is a placeholder until the palette-swapped sprite (milestone 7).

## Milestone 5 — Home Dojo basics (2026-10-07)

- **The Home Dojo is now a room you walk around in** (`content/dojo/home-dojo.json`, 13 × 8 tiles of floor). The whole room fits on screen. The same tap-to-move and stick work as in the Tower. The **notice board** on the top wall (walk to it, or the "Board" button) opens the old Home screen, now called the **Training Board** (Tower, practice room, last run, gear, abilities, Gate, Path card), with a "◀ Dojo" button back. The **door** at the bottom leads to the Tower. The title screen now goes to the dojo.
- **The bow:** a big "Bow" button appears when entering the dojo (starting the game, and coming back from the Tower) and at the start of each Tower floor. Tapping it plays a short bow with a calm bell. The fight waits until the player bows.
- **Bow and Calm Mind numbers (Jay asked Claude to choose them using game design science):**
  - **The bow at each Tower floor gives +15 Focus** (about 3 hits' head start). A small, instant, guaranteed reward turns a ritual into a habit. The dojo bow is the ritual only, with no bonus.
  - **Calm Mind: Focus builds 20% faster for the next 3 Tower runs**, earned by fully cleaning a dojo that had mess. You feel it in fights (Strikes come sooner), and it fits the name. It's counted in runs, not hours, so it never pressures a child to play now. It doesn't stack past 3, and it stays smaller than the Dojo Blessing (real class). It shows as a soft aqua glow on the character, "Calm Mind · 3 Tower runs" in the dojo, and "Calm Mind" under the Focus bar in fights.
- **How mess builds:** nothing for the first 4 hours, then fast at first and slower later (an ease-out curve), full at 7 days, and it stops there. After 1 day there's a small 15-second tidy (about 4 dust spots and a scuffed mat); after a week, about a 1-minute clean (16 dust and leaf spots, scuffed mats, 3 crooked weapons per rack). Frequent short visits always have something quick and satisfying to do, and a long absence is never worse than "needs a good cleaning". Mess never removes or damages anything and never blocks the Tower. All numbers are in `DOJO` in the settings file.
- **Planned absences pause the mess** in the rules already (vacations and illness), but nothing sends them yet. They'll come from the student app through the DojoForge feed (milestone 9).
- **Cleaning:** walk over dust and leaves to **sweep** them (a puff, a sparkle and a rising note for each spot in a streak). Stand on a scuffed mat and tap **Wipe** 4 times. Stand by the weapon rack and tap **Straighten** once per crooked weapon. The button appears only when something is in reach. "Watering the plants" from framework section 7 is left for later; Jay named three chores.
- **Welcome cards (always warm):**
  - **First visit:** "Your Home Dojo", with three short lines on bowing, cleaning and the board.
  - **Back after 2 days or more:** "Welcome back, Sam!", one of a few friendly lines, then "A little dust settled while you were away. Let's get your dojo ready together." (or "Everything is just how you left it.").
  - Real reward moments (promotion, stripes, sign-offs) now play right after the bow, in the dojo, so real achievements still come first and biggest.
- **Decorations (11 kinds, placeholder shapes)** in `content/dojo/decorations.json`. Every one is earned.
  - **Sensei's three welcome gifts** come with a new dojo: Training Mat, Weapon Rack, Dojo Banner. (Jay approved.)
  - **Eight found in the Tower:** Practice Mat, Punching Bag, Stone Lantern, Bonsai Tree, Potted Bamboo, Taiko Drum, Wooden Bench, Calligraphy Scroll. The Floor Keeper's chest always holds one, and treasure and challenge chests hold one 25% of the time. Kinds the player has fewest of come first. Duplicates are allowed once every kind is owned.
- **Decorating:** tap "Decorate", then drag any decoration. It snaps to tiles and shows a green outline where it fits and red where it doesn't. Tap one to select it, and "Put away" sends it to storage. The storage tray at the bottom places a stored decoration in the best free spot with one tap. Banners and scrolls hang on the top wall. Solid things can never block the doorway or wall off part of the room. Dust under a moved decoration moves out from under it.
- **Real-achievement decorations (Jay, 2026-10-07), for milestone 12 (certified trophies):** trophies and decorations for earning stripes, belt promotions and days trained in the dojo (10, 25, 50, 100, 250, 500 days, and other fun milestones for students to aim for). They carry the date earned and can only be earned in the real dojo. The decoration list already has a "source" field ready for them.
- **Hidden dojo testing screen:** tap "Home Dojo" in the dojo 5 times. It shows the mess level and has these buttons:
  - **+1 day / +3 days / +1 week away:** pretends the last visit was earlier, then walks back in with the bow, like a real return. +3 days and +1 week also show the welcome-back card.
  - **Clean everything**
  - **Get every decoration**
  - **Start a new dojo**

  The student profile and Power Rating testing screen is still on the Training Board (tap its title 5 times).
- **Saving:** the dojo (decorations, mess, Calm Mind, last visit time) is saved in the player's profile on the phone, as plain data with its own seeded random numbers, so the server can hold it later and classmates can visit it (shared world, step 1 of multiplayer).

## Grok bot team and the art process (Jay, in his Claude chat, 2026-10-08)

- **Five Grok bots join the team,** each with one job: Art Director, Content Writer, Learning & Engagement Designer, QA & Playability Tester (beta testing and balancing as the game nears completion), and Launch Prep (shortly before launch). Their full directions are in `docs/GROK_BOTS.md`.
- **Bots never change code.** Dojo-Ascent Programmer is the only one who changes the game.
- **Each bot has its own folder and branch** (`incoming-art/` on `bot-art`, `drafts/content/` on `bot-content`, `drafts/learning/` on `bot-learning`, `drafts/qa/` on `bot-qa`, `drafts/launch/` on `bot-launch`) and delivers through pull requests that Jay merges. Each folder has a README explaining this.
- **Nothing in a bot folder is approved until Jay says so.** Dojo-Ascent Programmer copies approved files into `assets/` or `content/` only when Jay asks, and never edits files inside the bot folders.
- **The Learning & Engagement Designer's proposals are suggestions,** reviewed by Jay with his Claude chat before anything is built. It also reviews milestone 4's open questions (powers, numbers, black belt degrees), which is the design material milestone 4 is paused for.
- **No art pack is bought.** The Art Director bot makes all art in Blender: low-poly 3D models, rigged and animated (Mixamo allowed), rendered from one fixed top-down three-quarter camera in 8 directions into transparent PNG sprite sheets with a reusable render script. Icons, portraits and scene pictures come from the same models so everything matches. This replaces the pixel-art-pack plan in framework section 13. Details: "Art process" in core-design section 13.
- **Dojo-Ascent Programmer builds the import step:** a repeatable script that trims, sizes and packs approved renders into texture atlases for Phaser.
- **Character customization replaces the placeholder circle:** a layered character (body, skin tone, face, hair style and color, gi, belt), each part rendered separately from the same model, chosen at character creation and changeable at the Home Dojo. The belt is its own layer, recolored in code to the real rank and stripes, and is never customizable. Extra looks are earned, never bought. *Refined (Nov 14, 2026, Jay's pick 8A): looks can be bought with earned coins only, never real money. See "OV-P6: Looks shop uses earned coins only (2026-11-14)" further down.*

### Milestone 5 — changes after Jay's first test (2026-10-08)

- **The bow can't be missed:** only the Bow button bows. Tapping anywhere else just makes the button pulse. In the Tower, the room's enemies stay hidden and frozen until the bow, then appear with a puff and a sound.
- **The dojo is zoomed in (Jay: "very zoomed out, a bit clunky"):** the view is now 6.5 tiles tall (a bit closer than the Tower's 8) and the camera follows the character, instead of fitting the whole room on screen. Decorations are about 75% bigger on screen.
- **Decorating for big fingers (Jay: "very hard to tap on the decorations"):**
  - A tap near a decoration (within 0.7 tiles) picks it.
  - **Tap a decoration, then tap where it should go.** If it doesn't fit, a short message explains why.
  - **Big arrow buttons** (bottom-right) move the selected decoration one step, hopping over anything in the way. Wall items only move left and right.
  - Dragging still works. Dragging the empty floor scrolls the view, and the camera follows the selected decoration.
- **Choose how to move decorations (Jay, 2026-10-08):** a missed arrow tap landed on the floor and sent the decoration across the room. Now the first time you tap Decorate, a card asks **"Tap to move"** or **"Arrow pad"**, and only that style is active. The choice is remembered on the phone and can be changed with the "Move" button. With the arrow pad, floor taps never move anything, the arrows are bigger (60 px), and a backing panel around them catches near-misses. Dragging still works in both styles.
- **Version stamp on the title screen (2026-10-08):** small text at the top-left shows when the build was made (in the phone's own time), so Jay can check his phone has the newest version. Jay's phone showed an older copy after the move-style change was published.
- **Arrow pad never covers the top buttons (Jay, 2026-10-08):** on Jay's phone the arrow pad covered "Done", so there was no way out of decorating. Now the top buttons are always drawn above the pad, and on short screens (browser toolbars showing) the arrows switch from a cross to one row of big arrows (◀ ▲ ▼ ▶) just above the storage tray, instead of shrinking.

## Art import (Jay approved all four art batches, 2026-10-16)

- **Approved:** Batch 1 (player character, every animation), Batch 2 (Tier 1 creatures), Batch 3 (Home Dojo), Batch 4 (Tower rooms). The old one-character test (`incoming-art/character-test/`) is replaced by Batch 1 and isn't used.
- **The import step** is `tools/art-import/import_art.py` (Python 3 + Pillow, a free picture library; Jay OK'd it). It only runs while building, so nothing extra goes into the game. It reads the approved list in `tools/art-import/approved.json` and never changes `incoming-art/`. How to run it and add new art: `tools/art-import/README.md`.
- **Art is shrunk to the game's tile size:** the renders are 80 px per tile, and the game draws 48 px per tile. At full size the art would use about 35 million pixels of phone memory; at 0.6× it uses about a third of that and matches what the screen shows today.
- **Packed art lives in `assets/art/`** as lossless WebP pages (exact pixels, about 40% smaller than PNG; every current phone supports WebP). The game now serves files from `assets/` (the app manifest moved there too). Download: player 2.6 MB, Tier 1 creatures 6.9 MB, Tower rooms 0.2 MB, dojo 0.2 MB.
- **Each area loads only its art:** the title screen loads the character, the Tower loads creatures and rooms, the dojo loads the room and decorations ("load art per tier").
- **A full-detail ceremony pack** (`player-big`, 0.1 MB): the character facing the camera (stand, bow, celebrate) at full resolution, so the promotion ceremony and welcome screens stay sharp when shown big.
- **The warning glow layer** is kept only in wind-ups and attacks (the only times it shows), which saved about 4 MB.
- **Belt colours follow style option C**, worked out from the belt's colours (not a table of Action Zone belt names), so other schools' belts work too. At most 2 stripes, matching `stripesPerBelt`.
- **The bow now takes 1.375 s** (`BOW.ms`, looks only), the art's full bow, instead of 0.9 s.
- **Animations follow the rules:**
  - Tower moves: the jab plays only when standing still, so walking stays smooth. The guard pose is held while guarding. Dash, hit, defeat (kneel) and the bow play once.
  - Dojo moves: sweeping plays when you walk over dust, and kneel-and-wipe and straighten play facing the mat or rack. Calm Mind doesn't use the celebrate move, which is kept for real promotions.
  - The promotion ceremony: the student bows, the new belt is tied, then arms up and a proud stance.
  - Creature wind-ups run on the rules' telegraph clock (so they always end exactly when the hit lands). The warning glow follows the art's per-frame strength and is tinted the same red as the danger circle. The danger circle itself is unchanged.
- **Characters, walls and decorations are drawn front-to-back by where they stand**, so walls and tall decorations hide feet behind them. The dojo's front wall and door are drawn in front of the character.
- **The chest:** it glints until opened, then plays its 2.5 s opening and shimmers. Its light and stars are drawn above the player (who stands on it). The chime, sparks and loot wait until the lid bursts open.
- **Doors:** closed until the room is clear, then they slide open with a warm glow (the bot's version, kept). The boss and home doors borrow the battle and rest doors for now.
- **Dojo mess:** the old "leaf" spots are now muddy footprints, a dropped towel or a water bottle. The internal name stays "leaf" so existing saves keep working.
- **(Done in K24c, see below.)** ~~Possible later improvement:~~ the game draws at the phone's basic screen resolution, not its sharper "retina" resolution, so art can look a little soft on high-end phones. Making it draw at full sharpness touches every screen's layout, so it isn't done yet. Ask Jay if it bothers him.

### After Jay's test of the art (2026-10-16)

- **Jay: "everything appears to be working properly."**
- **Style guide approved.** Moved to `docs/style-guide.md` (the bot's draft stays in its folder). Fonts are still open.
- **Boss door wanted.** Jay asked for a special Floor Keeper door. It's on the Art Director's list. Until it arrives, the boss uses the battle door.
- **Defeat needs to be visible (Jay: "it needs to be bigger and brighter… a small visual reward for killing something", without distracting from combat).** The art's dissolve was a tiny dot of light that disappeared on the light stone floor. Now a beaten creature gets about 1 second of "set free", drawn in code:
  - a warm golden flash;
  - the dissolve drawn 30% bigger, with its shadow fading;
  - a golden ring;
  - 9 small gold stars drifting up (16 and a bigger flash for the Floor Keeper).
  
  These use normal colours with a thin darker edge, so they show on any floor.
- **Next art (brief for the Art Director, 2026-10-16):** `docs/briefs/art-director-batches-5-9.md`. In order:
  - 5: the boss door;
  - 6: the customizable character (tinted skin and hair, pick-one faces and hair styles, colour palettes);
  - 7: Sensei, Senpai and Kohai, with portraits;
  - 8: icons for existing gear, Insights, abilities and decorations;
  - 9: the Yellow belt room kit.
  
  The art bot draws only. Names, words and game rules come from the other bots or Jay. Yellow belt creatures wait until their behaviour is designed.

## Batches 5 and 6 in the game (Jay approved, 2026-10-17)

- **Boss door (Batch 5):** the boss door, the only door in the room before the Floor Keeper, is now the Keeper's stone gate with its crown medallion. Its gold glow pulses while the room is being fought and stops when the door opens. The medallion stays cream and the glow covers only the medallion and frame (the bot's defaults, approved with the batch). The "home" door still borrows the rest door.
- **Customizable character (Batch 6):** 2 bodies, 6 faces, 12 hair styles, and 10 swatches each for skin, hair and gi from the art's palettes.
  - Player frames are now 128 × 160 (the feet anchor is read from the art).
  - The old single-look player packs (from `player-character/`) are no longer used. Body A with face 1, hair 2, skin swatch 2, hair colour 2 and the white gi is the default, matching the approved Batch 1 look.
- **Each piece is its own pack** (body, faces, each hair style, plus a full-detail ceremony pack per body), so a phone downloads only the chosen look: about 4 MB, the same as before. All 24 hair packs together would be about 12 MB.
- **Where the look is kept for now:** on the phone (`dojo-ascent-look`). It can be changed only from the dojo's hidden testing screen (tap "Home Dojo" 5 times → Body / Face / Hair / Skin / Hair colour / Gi).
  - The character creation screen is its own later step (`docs/MILESTONE_PROMPTS.md`). It will save the look with the student's profile.
  - It needs Jay's answers first: how the two bodies are offered and labelled, and the names of the options (from the Content Writer).
- **Character options, labels (Jay, 2026-10-17):**
  - The two bodies are offered as **Boy** and **Girl**.
  - The other options get plain numbered names, no special names: "Hairstyle 1, 2, …", "Eyes 1, 2, …" (the faces), and colours shown as swatches.
  - The Content Writer bot may write short descriptions, but the screen doesn't depend on them.

## Character creation (2026-10-18)

- **When it shows:** the first time a student taps "Tap to start". It's "Choose a look in under a minute" from the first 30 minutes in core-design, and the welcome uses the student's real name and belt: "Welcome, Sam! Sensei says you're a White Belt."
- **Changing it later:** the Home Dojo's **Look** button (top bar) reopens it, with "Done" (save) or "◀ Back" (no change).
- **On the screen:**
  - The character stands large on the left. The belt shows the real rank and isn't a choice.
  - On the right: **Boy / Girl**, **Eyes 1–6** and **Hairstyle 1–12** with ◀ ▶ arrows, and **Skin**, **Hair colour** and **Gi** as rows of 10 colour circles. Each colour's whole cell is the tap target.
  - Every option is open to everyone.
- **Fast choosing:** it uses the full-detail pictures of both bodies (0.8 MB, every face and hairstyle facing the camera), so every change shows at once. The Tower and dojo then load only the chosen look.
- **Saved with the student's progress** (`look` in the profile, checked when loaded), not just on the phone, so it can move to the game server later.
  - A look set earlier from the testing screen is used as the starting point.
  - The testing screen's look buttons are removed.
- **Saving plays the bow.** The celebrate move stays reserved for real promotions.

## Jay's work-board decisions (Jay, 2026-10-18; recorded for work-board item K1)

From section 1 of `docs/work-board.md`.

- **Bow question = recall.** Sensei shows a picture of one of the player's earned abilities and asks "What's this one called?" with 3 picture-and-word choices. After the answer, the character performs the move. A wrong answer warmly shows the right name; there is no penalty. Correct answers are counted forever, with awards at 5, 10, 20, 50 and 100 (may go higher). At most one question per day. It can always be skipped. This replaces the "Which felt best?" draft.
- **Lore comes first.** The Tower's story and enemy lore are launch scope, and the game is built around them where it fits.
- **The Bestiary is launch scope.** An enemy's entry fills in the first time the player defeats it; deeper lore unlocks with each real belt. The unlock schedule in core-design section 13 still needs updating to match.
- **First movement lesson:** "Tap where you want to go, or use the stick."
- **Real techniques decide game effects.** Each self-defense technique's callout and in-game effect must match what the real technique does to an opponent. Jay's descriptions are in `docs/self-defense.md`. The game shows outcomes (off-balance, trapped, thrown, disarmed, escaped). **Exception (2026-10-24):** an enemy can be **Injured** (a short, cartoon status: bandage sticker and dizzy stars) from the break techniques, self-defense #31–40 only. It always recovers or poofs away. No blood, gore, bones or cracks, and never the word "broken" on screen (Jay via Manager, 2026-10-24; spec: `drafts/planning/S4c-injured-status.md`).
- **The QA bot is active now.**
- **Systems design goes to Dojo-Ascent Researcher & Planner.** The board planned a sixth bot, the Game Systems Designer, to own combat, items, Forms, power-ups, difficulty, achievements and rewards. Jay instead gave those items (S1–S8) to the existing bot Dojo-Ascent Researcher & Planner (2026-10-23), so no sixth bot and no `drafts/systems/` folder were created. Answering the milestone 4 questions (powers, numbers, black belt degrees) moves from the Learning Designer to Dojo-Ascent Researcher & Planner; the Learning Designer reviews its work.
- **Claude Code is replaced by Dojo-Ascent Programmer** (Jay, 2026-10-23). Jay no longer works with Claude Code; every mention in `docs/` now says Dojo-Ascent Programmer.
- **Sensei's Lessons timing:** the Lessons system is built in milestone 7 and finished (a lesson for every launch system) in milestone 10.
- **Black belt to 2nd degree (J6, Jay, 2026-10-23):** 2 years between 1st degree and 2nd degree black belt. The game now uses 2 years: Black Belt's time in rank is 24 months in the test profiles (brown/black stays 12), checked by a test. DojoForge's real data needs the same value.
- **Cosmetics (J5, Jay, 2026-10-23):** cosmetics come from gear, in-game achievements and dojo achievements, and are never bought. *Refined (Nov 14, 2026, Jay's pick 8A): looks can also be bought in a looks-only shop with earned coins, never real money. See "OV-P6: Looks shop uses earned coins only (2026-11-14)" further down.*
- **Fonts (J7, Jay, 2026-10-23):** Fredoka for headings, Andika for body text. The game still uses the system font until Dojo-Ascent Programmer adds the font files in a later code step.
- **Belt names (Jay, 2026-10-23):** keep the game's wording, "Red/Black Belt" and "Brown/Black Belt". The curriculum's "Red with a black stripe" and "Brown with a black stripe" describe the same ranks.
- **Guided first Counter (G1, 2026-10-23, Learning proposal 6):** On a new profile, the first "!" warning slows the game to half speed and Sensei says "Look! A red circle." / "It's coming!". When the circle is nearly full, the game holds still with Counter pulsing and "Tap Counter... now!" until Counter is tapped, which always gives a Perfect Counter. The next warning: three-quarter speed, pulse, "Wait for it... Counter!". The one after: normal speed, small pulse, "Counter!". Then the guide is done for that profile. The lines come from `content/tutorial/sensei-lessons.json`. The hold-still rule is in `packages/sim` (world `guide`); the slowdown and pulse are in the client. Saves made before G1 by players who have already played a run skip the guide. Open questions are in the G1 pull request's DECIDE list.

## S1 change 1: enemy mixes (Jay, 2026-10-23)

- Five new battle rooms, each built around one enemy mix from the S1 proposal: **Brute and Swarm** and **Stone Garden** (brute + swarmers), **Guarded Swarm** and **Shield Escort** (shield + swarmers), and **Twin Shields** (only shields, so Focus runs out and Perfect Counters matter). Each room file says its mix in a `"mix"` line.
- Room files can now set `"earliestRoom"` (1 = first room of the floor). Harder mixes wait: Stone Garden from room 2, Guarded Swarm from 3, Shield Escort from 4, Twin Shields from 5. Brute and Swarm can come first. Rooms without the line can come any time, as before.
- Balance check (computer player, 1,000 runs each): novice on Standard won 35% before and 41% after (smart play); 19% before and 19% after (standing still). The limit was a drop of no more than 3 points.

## S1 change 2: Perfect Counter chain (Jay, 2026-10-23)

- Perfect Counters in a row (no Hit taken in between) make a chain. Focus per Perfect Counter: +25 for the 1st, +30 for the 2nd, +35 for the 3rd, then +40 from then on. Focus still stops at 100.
- A Hit ends the chain. A Block keeps it but doesn't add to it. The chain starts again in each room.
- From x2, the screen shows "PERFECT x2", "PERFECT x3"... under the combo counter, with a glow that gets brighter up to x5.
- "Longest chain" is not a personal best (Jay, 2026-10-23).
- Balance check (computer player, 1,000 runs each): Strikes per fight room went up 11–18% depending on the player (the limit was 20%). Novice on Standard won 35% before and 40% after (smart play).

## S1 change 4: room twists (2026-10-23)

- Three starter twists from the S1 proposal live in `content/twists/twists.json`: **Lantern Dark** (the room is dim, warning circles glow extra bright on top), **Slippery Floor** (Dash goes 1.6 times as far), and **Bell Room** (each Perfect Counter rings a bell; the 3rd bell drops a bonus prize, at least Uncommon).
- A room gets at most one twist. Only Tower battle and challenge rooms can get one, never the first room (kept calm for the guided first Counter) and never the boss. The chance per such room is 50%, which comes to about 1 room in 4 over a whole run (25.6% in a 200-run test).
- The rules are in `packages/sim` (Dash distance, bells, the bonus prize). The dim look and the banner are only in the game screen.
- No twist hides a warning. A test checks that every twist room gives exactly the same warnings, at the same times, as the same room without a twist. Lantern Dark draws the warning circles above the dimness. The twist banner sits at the top of the screen and fades back as soon as any warning starts.
- Each twist room shows a banner with a drawn icon (no emoji, so it looks the same on every phone) and Sensei saying the rule in one line. A small icon stays at the top while you're in the room; in the Bell Room it shows the bells rung, like "1/3".
- The banner and Sensei lines are the Content Designer's final text, copied word for word from `drafts/content/text/room-twists.json` (PR #23). The long Bell Room banner fits on one line at 844x390, so it is used.
- **K5 follow-up (2026-10-23):** Slippery Floor keeps its 1.6x slide but stays out of the first 3 rooms of every floor. Twists now have an optional `"earliestRoom"` field, like rooms do; Slippery Floor has `"earliestRoom": 4`. A test checks this and fails without the rule.
- **K5 balance check** (1,000 runs each, after main with G1 was merged in): novice on Standard (smart play) won 50% on main and 42% with twists. With twists switched off on this branch (so only the room order changes) it won 47%. Standing-still novice: 25% → 25%. Guided: 98% → 99% and 95% → 95%. Typical and sharp players didn't change. Keeping Slippery Floor out of rooms 1–3 didn't raise the novice number (44% before this change, 42% now). Only Slippery Floor changes the fighting itself, so most of the gap is probably random variation and the different room order. Jay decides whether to keep it.
- **G1 nudge final text (K5):** the nudge line is now the Content Designer's final "Take your time. Tap the blue COUNTER button!" from `drafts/content/text/guided-counter-nudge.json`, and the `nudgeStatus` placeholder marker is removed.
- Balance check (computer player, 1,000 runs each): novice on Standard (smart play) won 50% before and 44% after. Of that, 3 points come only from the rooms being shuffled differently (47% with twists turned off), and 3 points from the twists themselves. Standing-still novice: 25% → 26%. Guided: 98% → 99% and 95% → 95%. Items per run went up by about 1 (the bell prize).

- **G1 follow-up (2026-10-23):** If the guided Counter's hold waits 5 seconds with no tap, Sensei shows a kind hint and Counter pulses more strongly. This repeats every 5 seconds and never ends the hold (the rule is in `packages/sim`). The hint line is a placeholder that needs the Content Designer's approval. The guide also runs in the practice room. There's no existing place to replay it, so players who finished runs before G1 still skip it.

## K7: wiring the PR #10 art (2026-10-24)

- **Tower art by belt tier.** `apps/client/src/art/tiers.ts` picks the tower pack from the student's belt tier: tier 1 (White) uses `tower-t1`, tier 2 (Yellow) uses `tower-t2`. Higher belts use the newest kit until their own art arrives. `?tower=t1|t2` forces one for testing. The Tier 2 name is "Sunrise Garden" (PR #30); no tower name is shown on screen yet.
- **Icons at full size.** The `icons` pack uses `"scale": 1` instead of the usual 0.6, because icons are drawn in menus (22–44 px) and 0.6 would have left them blurry on sharp phone screens. The whole set is about 0.1 MB.
- **Auras: art only, no rules.** Elites aren't in `packages/sim` yet, so K7 only packs the auras (`auras-t1`, per-enemy entries only; the 256 px masters are reference) and draws them on the test link `?aura=swift|guarding`. The Floor Keeper's art id is `keeper`, so `auraId()` maps `floor-keeper` to it. Who becomes elite and what each aura does is S1 #3.
- **Small worn-gear icon.** On a 667 px phone the worn-gear boxes are narrow, so the icon sits small (22 px) beside the slot name and the item name keeps the full width.

## S1 #3: elites (2026-10-24)

- **Numbers in a data file.** The spec says a `config.ts` ELITES block; Jay asked for one data file instead, so every elite number is in `content/elites/elites.json` and is checked when it loads.
- **Picking.** The chance is rolled first, then the kind, then a random eligible enemy from the whole room. If Guarding isn't allowed (Guided, the first floor of a belt) or there is no brute or shield, it becomes Swift. A room with no eligible enemy still uses up its roll.
- **Extra decoration drops where the elite falls**, not in the room chest, because battle rooms may have no chest.
- **Guarding cut comes first** in the damage math (0.67x), so Perfect Counter's stagger and Strike breaking a shield work the same.
- **Balance (60 runs each, smart play, 4th-belt profile):** sharp 100% → 100%, typical 100% → 93%, novice 45% → 48%, novice Guided 100% → 100%. With every fight room forced to Guarding, room time is 1.06–1.12x (worst single room 1.43x for the novice).
## K7-fix (2026-10-24)

- **One-line text on the Training Board.** Gear and Abilities text shrinks (not below 9–10 px), then cuts with "…", instead of wrapping onto the line below. The selected item's detail still shows the full name and stats.
- **Insight card border = icon accent colour.** The colours come from the PR #56 colour key and are kept in `apps/client/src/art/icons.ts` (`INSIGHT_ACCENT`). The top stripe keeps the family colour.
- **Live deploy.** The K7 merge and the merges right after it (09:17–09:37 EDT, `f89af8a`…`7c595d6`) got no Cloudflare build. The first build after them (`a4b0d16`, 09:45 EDT) published K7. QA had checked the live link before that build ran.

## K2: Street Smarts scene (2026-10-24)

- **Script stays data.** The scene only draws what `currentLine()` returns. The loader checks every link (choice → branch, retry → choice in the same scene, star choices), so a typo fails at load time instead of trapping a player.
- **Stars follow the script's rule.** `starChoices` lists stay, helper and offer in the content copy. Only the first try at each one counts. Voice is required but earns no star, so the max is 3.
- **After a good branch**, the story goes on from the line after the choice. A retry branch's last line jumps back to its choice.
- **2–4 buttons per choice (CLAUDE.md rule 15).** The loader enforces 2–4. The store script uses the Content Designer's trimmed 4-choice helper question (#79); the temporary `pendingTrim` exception is gone (K2-trim).
- **Read-aloud uses the browser's own speech** (`speechSynthesis`), so no new package. It's on by default when the scenario's age band is 6–9, and the player's on/off choice is remembered.
- **Profile gets `streetSmarts: { best, grownup }`**, and older saves get a blank default.
- **Opens at the 2nd belt** (core-design). The tier lives in content/street-smarts/ui.json (`unlockTier: 2`); the Dojo button is hidden below it. The `?street=` test link opens it at any belt.

## K9: elites QA fixes (2026-10-24)
- **One wiring point for difficulty.** `runDifficulty(profile, testLink)` in packages/sim/src/profile.ts. The M7-P1 choice screen isn't on main yet, so the profile field starts at null (= the default); M7-P1 just sets it. GameScene builds the room from `run.difficulty`; the `?difficulty=` link only still feeds the practice room directly.
- **Boss bar in the HUD top strip** (y 16, width fits between the player's bars and the room label), never over enemy heads.

## M7-N1: named monsters (2026-10-24)
- **Stickers are decorations with source `named`.** The loader fails if a monster's sticker isn't one, so a typo can't hand out a missing prize.
- **`runsStarted` counts runs begun** (the "first 3 runs" rule). Older saves start it at `runsPlayed`. Test-link runs don't count.
- **Its own random stream.** The named roll uses a separate rng seeded from the run seed, so rooms, enemies and elites stay the same as a run without it, up to the named room.
- **Earliest wave.** The named monster replaces an enemy in its type's first wave, so it's there when the room opens. If the rolled type isn't in the room, another tier monster whose type is there takes its place.
- **No elite in the named room.** Elites are still picked (so the rng doesn't shift) and then dropped; they don't count toward the elite cap.
- **Forced test links** (`?named=`) put it in the first battle room from room 3, or in any room with `&room=`. These test runs do **not** write the journal or give the sticker (changed in K10): `meetNamed`/`beatNamed` take the run and do nothing when `run.test` is set.
- **Journal facts on landscape phones (K10):** each card's fact sits in a note beside the page at 15px on screen (the Street Smarts body size), not inside the scaled card, so it is readable and clear of the stamp. Screens too narrow for the notes keep the fact in the card, at 15px on screen, left of the stamp spot.
- **Reduced motion** is the phone's `prefers-reduced-motion` setting (the game has no setting of its own yet); it turns off the stamp shake only.
- **Journal button text** is content (`journalButton`), and the button shows from `rules.minBeltTier`.

## K10: K9 retest fixes (2026-10-24)
- **COMBO goes left during a boss fight**, under the player's bars, instead of lower in the centre, where it would collide with Sensei's banner.
- **The Sensei banner checks the door labels on screen** (they scroll with the room), so the fix works in every room, not just the Keeper's.
- **The forced-elite test link keeps the belt and first-floor bypass**, but Guided still wins over Guarding (it becomes Swift, the same swap as normal play).

## K12: Q3 named-monster fixes (2026-10-24)
- **Equal mix over a steady rate.** The swap to another named monster whose type is in the room (K-M7) made Zippy Zoom about 45%. It's gone: the rolled monster waits for a battle room with its type. The roll is still 5%, but a few floors never offer such a room, so slightly fewer floors get one. This replaces the "Earliest wave" swap note above.
- **Test links are steered, normal runs are not.** `?named=` runs pick rooms with the asked-for type from room 3 and allow a challenge room, so the link always works whatever doors are taken. Normal runs never steer room picks, so the "same rooms with or without it" rule still holds.
- **Reduced motion is a device setting** (localStorage `dojo.reducedMotion`), not part of the profile, because it's about the screen, like the OS setting it starts from. The switch is on the Title screen, because Settings (#108) isn't on main yet. After #108/#110 merge it should move into Settings (behind the grown-up gate) and leave the Title screen.
- **What stays with reduced motion:** wind-up poses, the telegraph glow, the shield tap and the player's red hurt tint. These are information, not decoration.
- **This replaces the K-M7 note** that reduced motion is OS-only and turns off only the stamp shake.

## K12: named monsters rarer (2026-10-24)
- `rules.chancePerRun` in content/named/named.json goes from 0.05 to **0.0333**, about 1 in 30 eligible runs (Manager call). The other spawn rules stay the same: yellow belt or higher, after the first 3 runs, room 3 or later, battle rooms only, at most one per floor, no elite. The 5% roll mentioned above is replaced.
- Because some floors have no battle room with the rolled type, the measured rate is about 2.8% over 1,000 seeds. The test band is now 2–4.5%.

## K12: Bouncy Bopper art imported (2026-10-24)
- Merged main (#111, A5 full set). New pack `enemy-bopper` in approved.json (the source files keep the `padded` names, per Jay). `import_art.py` was re-run. That also refreshed the player packs to the A7 art Jay approved (`#34303f` black hair swatch), which main had not re-packed yet.
- Bopper has no content json yet, because HP, power and push-paw power are still DECIDE items (#102). For now it appears only through the test link `?skin=bopper`, which draws Bopper on every enemy and changes only the picture (like `?aura=`). It is not added to any spawn pool.

## M7-P1: starting difficulty (2026-10-24)
- **Who starts on Guided:** a new profile (no runs started or played) whose feed age band tops out at 9 or under, **or** a white belt (tier 1) with 0 sign-offs at that belt (Manager decision, Oct 24). Everyone else starts on Standard.
- **Kid-facing names:** Guided / Steady / Challenge. "Standard" stays the internal id (`standard`) and is the default.
- **Never switched off a choice:** the first pick in Settings saves `difficultyChosenByPlayer: true`, and the game never changes it after that. A profile that already has runs but no difficulty gets Standard, not Guided.
- **Age band parsing:** the top number of the band ("6-9" → 9) is compared with `guidedUpToAge`. All four fake profiles are "10-13", so profile 1 gets Guided through the white-belt rule.

## M7-P9 — Play-time limit
- Ends after the current room (at the door) as a new run result `rested`, never mid-fight; loot is kept like a cleared run.
- Session = play with no 30-minute break (tunable in content). Open: is 30 min right, and should the reset be daily instead?
- Grown-up gate is a 2-second press-and-hold, not a math question or PIN. Open: is that enough of a gate?
- If time is already up when a run starts, the child still gets to play that first room. Open: block new runs instead?

## M7-P11 — Resuming a run after the app closes
- Saved at each room's start, not mid-fight: a room can't be rebuilt mid-wave, and replaying one room is fair. Open: OK, or should mid-room chest loot be kept too?
- The choice is offered in the Home Dojo ("Keep climbing" / "Rest for now"). Resting banks the loot, like the play-time limit.

- ~~**Age band parsing:** the age-based Guided default~~ was removed by the Manager call below (2026-10-24).

## M7-P1 update: everyone starts on Standard (Manager + Learning Designer, 2026-10-24)

> **Superseded in part (Nov 14, 2026):** the two "starts on Standard" bullets below are replaced by OV-B3 ([#500](https://github.com/Ingy372/Dojo-game/pull/500), Jay's Nov 14 pick 9A). A new profile in an age band listed in `content/settings/difficulty.json` `guidedStartAgeBands` (now `["6-9"]`) starts on Guided; other ages start on Standard (Steady), one tap away in Settings. See "OV-B3: Ages 6–9 start on Guided (2026-11-14)" further down. The rest of this section still stands.

- ~~**Everyone starts on Standard** ("Steady" to kids). No age-based Guided default and no age question.~~ *Superseded by OV-B3 (#500): ages 6–9 start on Guided.* `settleDifficulty(profile)` only fills an empty difficulty.
- **Kind Guided offer:** after `offerAfterLosses` (2) lost runs in a row on the same floor (belt tier), a card offers Guided before the run-over card. A clear resets the count; resting doesn't count. At most once a day (`guidedOfferedOn`, local date). The text never mentions losing (a test checks). It never switches by itself: only "Try it" changes it.
- **Offer resolved (C9 update):** the Learning Designer's review (#114, SHOULD 3) settles it: the offer is for **Guided** ("Want more time to COUNTER?" / "You can try Guided…", buttons "Try it" / "No thanks"). Steady stays Standard's kid name.
- **Home line** "You're on {name}…" shows once ever (`difficultyLineShown`).
- **Standard card** now reads "The usual pace."
- **Guided in Settings:** still on the Settings choice screen. In P1 that screen isn't behind a grown-up gate; #110 (P9) adds the grown-up gate. Merge #108 before #110.
- **Fixture:** `fixtures/5-white-belt-age-6-9.json` (Mia R., ageBand 6-9) for testing young players; ~~it starts on Standard like everyone.~~ *Superseded by OV-B3 (#500): it now starts on Guided.*
- All text is in content/settings/difficulty.json.

## M7-P9 update: daily play time, math gate, resting door (Manager + Learning Designer, 2026-10-24)

- **Daily, not per sitting:** play time adds up through the day and resets at **local midnight** (`PlayClock {date, playedMs, lastSeenMs}`). The 30-minute-break session rule is gone. Time away counts only up to `maxGapSeconds` (60), so a tab left open overnight or a long break isn't counted.
- **Grown-up gate is a sum**, not press-and-hold: "Grown-ups: what is a + b?" (a 12-19, b 6-9) with 4 choices. A wrong answer quietly goes back. `makeGateQuestion` in sim, tested.
- **When time is up mid-run:** the current room finishes, then "Great training today!" (as before).
- **No new run until midnight:** the Tower door shows "Your dojo is resting for today / Come back tomorrow for more training!" and no run starts. The Board's ENTER THE TOWER and the lost card's Try again go to the dojo instead.
- Text in content/settings/play-time.json.

## M7-P11: room pickups on resume (Manager call, 2026-10-24)

- **Accepted:** when a run is resumed, the room restarts fresh, so pickups already collected in that room (but not yet banked) are lost. Everything banked from earlier rooms is kept. No change planned.
## C9 wording (PR #115) on P1 (2026-10-24)
- Card texts: Guided "More time to COUNTER while you learn.", Challenge "Faster enemies and less time to COUNTER." Standard keeps "The usual pace." (the Manager/#114 must-fix wins over C9's "The normal way to train.").
- Home line: "You're on {name}, and you can change it in Settings." "any time" is two words everywhere.
- **Caps rule (Manager):** only fight-button names (COUNTER, STRIKE, DASH…) are in caps; menu buttons use normal case ("Settings", "Try it", "No thanks").
- **Selected difficulty:** marked with a ✓ before the name as well as the gold border, never colour alone.

## C9 wording (PR #115) on P9 (2026-10-24)
- Wrap-up line: "Nice work, let's finish this room and rest!" Rest card lines: "You trained hard today!", "Rest now, or show a grown-up your moves.", "Everything you found is safe in your dojo." The card now draws every line in restLines.
- Grown-up help: "…Then the game praises their training and returns to the dojo…". Menu buttons stay in normal case.

## C9 wording (PR #115) on P11 (2026-10-24)
- Resume card line: "You'll start again at room {room}." (the "of {total}" part is dropped). Buttons stay "Keep climbing" / "Rest for now" in normal case.

## K12b — Reduced motion in Settings; Bopper as a real enemy (2026-10-24)
- Reduced motion toggle moved from Title to the Settings sheet (bottom-left, beside "For grown-ups"); fits 667 and 844 wide.
- Bopper (`content/enemies/bopper.json`): HP 110, damage 16 (#102), disarmed push 8 (#118) via new `weapon.disarmedPower`. Wobbly 6 skipped.
- Spawn gating is room-level: new `minBeltTier` on rooms (default 1); `bopper-yard` and `staff-and-shield` require Yellow (tier 2).
- Bopper drop chance 0.1 (same as shield) — my guess, not a decided number.
- `?skin=bopper` removed (Bopper is real now); use `?room=bopper-yard` to test.

## Decor Tier 1 import (A6 pack, C10 text) (2026-10-24)
- New art pack `decor-tier1` (only `incoming-art/decor-tier1-a6/sprites/static.json`; `decor-pool-a6` left out).
- 27 pieces in decorations.json with C10 ids/names/lines: 5 random, 13 class, 3 keeper statues, 5 trophies, 1 bonus folding screen. Old Stone Lantern, Bonsai Tree, Dojo Banner kept.
- Tinted pieces: `<id>` then `<id>-tint` with setTint. Colour 1 = info.colour1; colour 2 = belt colour, or #d2a878 on White. For now colour 2 uses the current belt (pieces don't yet remember their drop floor).
- `mustTouchWall`: the folding screen's top row must be row 1, and it may not stand in front of the notice board column.
- Bow mat and cushion walk-through; other floor pieces solid — my guess.
- No earning/drops yet (next PR).

## Decor earning (S7) (2026-10-24)
Manager calls:
1. Class pieces: one every 2 classes at White belt, then one every 3 after White.
2. Uses the feed's `attendance.classesTotal` (optional) and gives one welcome class piece on the first sync.
3. Old saves seed `classesCounted` from `classesInRank` (max with classesTotal); it never goes down.
4. Class pieces in a fixed order: the class scrolls in curriculum order (file order), then gear.
5. `keeper-statue-floorN` the first time the Floor Keeper is beaten at belt tier N.
6. Each monster kind's Journal trophy on its first defeat (win or loss), including Floor Keeper and Bopper. A named monster's sticker comes with its kind's trophy.
7. S7 rates: boss 0.05, treasure 0.04, challenge 0.03, elite 0.15. Old tower pieces stay in the surprise pool; new pieces before repeats, up to 3 copies each; shown as "A surprise!".
8. Each random piece gets a 50/50 colour roll; kinds count by piece, not colour.
9. The folding screen once every Tier 1 Journal trophy is earned.
10. The meter and the lesson are left out of this PR.

My calls (not Manager):
- Classes count one per date (YYYY-MM-DD); two check-ins the same day count once. Fixture feeds shift dates to "now", so in dev a fixture can count new classes on a new day.
- "Tier 1 Journal entries" = trophies with `journalTier: 1` (swarmer, shield, brute, floor-keeper). Bopper is `journalTier: 2` (Yellow+).
- Trophy monster ids are enemy ids: Bopper `padded`→`bopper`, keeper `keeper`→`floor-keeper`. Content load fails if a trophy names an unknown enemy.
- Each piece stores its drop belt (`belt: {tier, color}`): the run's tier for Tower pieces, the current belt for class pieces. Colour 2 uses it (tan on White). Older pieces use the current belt.
- Test-link runs find no surprise pieces and bank no decorations (fixes the bankRun leak). Once every surprise piece has 3 copies, the roll gives nothing.
- C11 unique names applied to statues and trophies.

## Journal kinds (2026-10-24)
- The Monster Journal now turns pages: page 1 is the named monsters, as before. After it come the monster kinds, three per page, in trophy order (Journal tier, then file order): swarmer, shield, brute, floor-keeper, bopper.
- A kind counts as met once its Journal trophy is given (`decorEarning.given`); trophies come on first defeat (S7). Met cards show the trophy art, the trophy's name, its description as the fact, and the win stamp. Unmet cards look like the named ones: a silhouette, "?" and "Keep exploring!". Floor Keeper and Bopper have no silhouette art, so their unmet cards show a big "?" in the well. All text comes from decorations.json and named.json; nothing new was written.
- Bopper is listed for every belt (the Manager asked for all five), though its trophy can only drop from Yellow on.
- The sim helper `journalKinds` (earning.ts) builds the list and has a test.
- Manager call (2026-10-24): met kind cards show the plain enemy name, not the trophy name. It comes from the enemy file: new optional `shortName` (falls back to `name`); only Bopper sets it ("Bopper", since its `name` is "Bouncy Bopper"). No new story text. Fits the name box at 667 and 844.
- Manager call: the Artist will make Floor Keeper and Bopper silhouettes (A8); they will be wired in when they land. Until then their unmet cards show "?".

## Rest refresh (2026-10-24)
- After "Rest for now" on the resume card, DojoScene now uses the profile that `bankRun` returns and takes its dojo with `homeDojo`. Before, it reloaded only the profile, so `this.dojo` still pointed at the old dojo object: the new pieces didn't show, and later dojo edits went to that old object. Those edits could be lost, or could overwrite what was banked. The new pieces go to storage, so the walkable room doesn't change; redrawing is enough.
- There's no client test harness and adding one would mean new dependencies, so this fix is checked with before/after screenshots instead of a test.

## Form idles and Journal silhouettes (K14) (2026-10-24)
- Stance idles come from a separate A2 JSON, so the importer gained `mergeAnimations` (same frame size and anchor, no name clashes) instead of hand-merging rigs. The `-big` packs are left out (no stance art at that size).
- The link from Form to idle is data: each stance animation carries `form: <Form id>` from the art JSON. The client plays the animation tagged with the active Form's id and falls back to `idle`. A new Form needs only tagged art.
- Each Journal trophy names its `silhouette` sprite in decorations.json; a missing one falls back to '?'. A test checks every named silhouette and Form idle exists in the packed art.
## M7-P2 tutorial floor (2026-10-24)
Manager calls:
1. A "session" is a calendar day with at least one run. P5 builds the counter.
2. lesson-move is dropped; the walk-to-the-glowing-spot step teaches moving.
3. The Brute step uses only the guided Counter lines, not "Red circle!".
4. Strike is taught in the boss room when Focus fills; nothing else new in that room.
5. The chest tier uses the C7 name kids see. C7 names are not in content yet: theme.ts still shows "Uncommon", so that is what kids see for now.
6. Only brand-new profiles (runsStarted 0 and runsPlayed 0) get the tutorial floor.

My calls (not Manager):
- Tutorial floor = 3 rooms (battle → treasure → boss), each a dedicated `tutorial: true` room; normal floors never pick them. New `G` tile marks the glowing spot (tutorial rooms only).
- "Doing nothing can't lose": tutorial worlds have minHealth 1, enemies wait until the spot is reached, and the guided Counter holds still until COUNTER is tapped.
- The Insight is given automatically after the tutorial battle (no menu). The chest rarity is raised to at least uncommon.
- The easy boss is the normal Floor Keeper at 35% health and no summons (a world option, so no new art).
- `?tutorial=1` test link replays the floor.

## Kid-facing rarity names in content (K16) (2026-10-24)
- C7 (PR #92): kids see Everyday / Special / Rare / Epic / Legendary. The names are content (`rarityNames` in content/loot/gear.json); every rarity must have one or the game won't load. Ids (`common`, `uncommon`, ...) stay as they are in data, saves and code.
## Large stance art parked (K14) (2026-10-24)
- Manager call: the large (`-big`) stance art is parked for now; the dojo keeps the plain idle, which is fine.

## M7-P5 Sensei's Lessons and the Lesson Scroll (K17) (2026-10-24)
Manager calls:
1. A session is a calendar day (the player's own clock) with at least one run. next-plan-milestone-7.md now says so (it said "app open after 30+ minutes away").
2. The lesson file stays at content/tutorial/first-session-lessons.json (the plan said content/lessons/).
3. Each lesson has a `triggerKey`: the game event that brings it up. Keys are unique (load fails otherwise).
4. Both limits stay: one new lesson per session (unless `ignoresSessionLimit`) and one new lesson per room.
5. The fading follow-ups (counter hints 2 and 3) and line-welcome-home are left off the Scroll (`"scroll": false` in data), and never count toward either limit.
6. Follow the lesson file: no Move lesson, and Bow only on the tutorial floor.

My calls (not Manager):
- The profile keeps `lessons: { seen: [{id, day, room}], sessionDays: [] }`. A run started from the dojo, board or "next floor" adds today; test-link runs (?room=, ?twist=, ?elite=, ?named=) don't, same as runsStarted.
- The tutorial floor teaches on its own guide path (no limits); those lessons are saved as seen so the Scroll lists them.
- Triggers: twoAttacksAtOnce = a warning starts while another is still filling; firstStepOut = the player was inside the circle when it showed and the swing hit, blocked and countered nobody; firstPerfectUnaided = a Perfect Counter with no guide running; firstInsightChoice = the Insight picker opens; firstDecoration = entering Decorate (after the move-style choice). firstHomeReturn: first return home after the tutorial floor (wired in K17b).
- The Scroll is a Dojo button (row 2, left of Journal). Tapping a lesson replays it one screen per tap as a Sensei card, ending with its practice line. "Replay the tutorial floor" starts the tutorial floor (same as ?tutorial=1) as a normal run.
- Scroll names for lessons live in apps/client/src/game/lessons.ts (no new content field).

Follow-up (K17b):
- Manager call: the Decorating lesson shows right after the move-style choice, on the same first Decorate visit (not the next visit).
- Manager call: line-welcome-home is wired. It fires (once) on the first return home after the tutorial floor, as a Sensei card before the other welcome cards.
- The dojo's once-ever difficulty line moves below the second button row (Scroll, Journal, Street Smarts), so nothing covers it at 667 or 844 wide.

## M7-P4 Unlock cascade on the first return home (K18) (2026-10-24)
- Manager call: the cascade plays on the Training Board (HomeScene), where the tutorial floor returns. Sensei's welcome-home line (line-welcome-home, K17) plays first, then the cascade. The welcome line moved out of DojoScene.
- Manager call: if the Beginner's Stance weren't a real ability it would be a label only. It is real (`forms[0]` in content/abilities/abilities.json), so the preview uses its name from there.
- Order: an opening card ("You've already earned these in the dojo."), then each sign-off in the order it was earned (its ability on the card), then each stripe. More than 3 sign-offs are shown together on one screen, as before, so a green belt isn't buried in cards.
- Nothing plays twice: the snapshot is saved when the cascade ends. Fake profiles now shift their dates by whole days, so the last class doesn't change on every visit (it used to replay the Dojo Blessing on each visit).

## M7-P10 Three next goals (K20) (2026-10-24)
Manager calls:
1. The goals card shows after the run summary (and after any celebrations), at most once per day, and after the play-limit card when that shows. No new button: a tap anywhere closes it.
2. When there's no next technique, the real-world goal says exactly: "Keep practicing with Sensei, and your next test will come!"

My calls (not Manager):
- Three goals, always in this order: in the Tower (next level up to the belt's cap, then beat your best combo), to collect (beat a met-but-unbeaten named monster for its sticker, else a new decoration, else new gear), in the dojo (the Path's next technique and what it unlocks).
- No "N of 41 found" count on the collection goal: a long list of missing things reads like a chore.
- A seal ability with no power yet reads "a new Technique Seal".
- "Once per day" is saved on the profile as `goalsShownOn` (local date). Home only considers the card when opened straight from a run (`{ fromRun: true }`: cleared, "Back home" after a loss, or the rest card).

## M7-P7 Gradual unlock schedule and Welcome Week (K19) (2026-10-24)
Manager calls:
1. K19 shares K17's budget: one new thing per day in total (a lesson or a system).
2. The dev day offset is for the dev/test screen only, so "+1 day" really moves the session day forward.
3. Welcome Week is for existing students only (any sign-off, or a belt above white). There are no countdowns and no "you missed" messages, and the week resumes at the next session.

My calls (not Manager):
- The schedule is data in `content/settings/unlock-schedule.json`, in this order: Street Smarts, Monster Journal, Sensei's Scroll. A system the belt hasn't opened yet (`minTier`) is skipped. Later systems plug in at milestone 10. Board, Tower, Look, Difficulty and Decorate are first-session core (core-design section 13), so they're always open.
- Sensei introduces the day's system in the dojo as a card after arrival (after the welcome cards and celebrations), and its button appears then. Abilities are untouched: all earned abilities arrive on day 1.
- The tutorial floor's guided lessons (warning, Counter, Strike) don't use up the day. Perfect, Block and Step-out keep ignoring the limit, as in K17.
- Whether a profile takes Welcome Week is decided once, the first time the dojo checks. Saves that already played before this change keep everything open.
- The dev offset is kept in localStorage (`dojo-ascent-dev-day-offset`). `localDay()` adds it, so sessions, lessons and Welcome Week all move together. The testing screen shows the session day.

## Kid-facing tone pass (K19 follow-up) (2026-10-24)
Manager calls:
- The Welcome Back card body line 'Your dojo missed you.' becomes exactly 'Your dojo is ready.' (DojoScene.arrive). The card title already says "Welcome back, {name}!".
- The run-resume title (content/settings/run-resume.json) "Your climb is waiting!" becomes 'Pick up your climb?'.
- The Tower door's doorRestingLine (content/settings/play-time.json) "Come back tomorrow for more training!" becomes 'More training tomorrow!'.
- Old saves (from before M7-P7) keep everything open and skip Welcome Week.
- If the app closes mid-play during the K18 unlock cascade, the cascade replaying on the next return is fine.

## M7-P13 Learning Designer fixes (K22) (2026-10-24)
From the review in PR #151 (drafts/learning/m7-p13-recheck.md). Manager calls:
1. **C1:** the three-goals card starts at session 2. In session 1 the first return home shows only the welcome line and the unlock cascade. `goalsDue` now also needs `sessionNumber(profile.lessons, today) >= 2`. Home checks it with the same session clock as lessons (`localDay`), so the testing panel's day fast-forward works.
2. **C2:** "Take your time. Tap the blue COUNTER button!" → "Take your time. Tap the glowing COUNTER button!" (tutorial-floor.json tutorial-brute nudge; first-session-lessons.json lesson-counter-guided nudge). No colour-only pointer.
3. **C3:** tutorial-insight success "It will help you on this climb." → "It will help you until you go home." This was the only "this climb" line kids see.
4. **C4:** fight-button names in kid-facing text use the same capitals as the buttons (COUNTER, STRIKE, DASH):
   - abilities.json follow-up-kick: "Your Strike adds a second kick." → "Your STRIKE adds a second kick."
   - abilities.json quick-combo: "Practiced combos flow smoothly: Strikes cost 8 less Focus." → "Practiced combos flow smoothly: each STRIKE costs 8 less Focus."
   - abilities.json escape-step: "A Block instantly recharges Dash, so you can get away." → "A Block instantly recharges DASH, so you can get away."
   - abilities.json perfect-discipline: "For {s} seconds, every Counter is a Perfect Counter." → "For {s} seconds, every COUNTER is a Perfect Counter."
   - first-session-lessons.json lesson-dash: "Too many circles? Dash away." → "Too many circles? DASH away."
   - named.json Captain Clank senseiTip: "Listen: clank, clank, clank, then Counter!" → "Listen: clank, clank, clank, then COUNTER!"
   - Unchanged on purpose: move names ("Perfect Counter", "Block"), meters ("Focus", "Health"), the Virtue/Form names on the Abilities cards, and the Scroll's lesson titles ("Counter", "Strike", "Dash").
5. **C5:** goals card real-dojo line: "Get {X} signed off to unlock …" → "Show Sensei {X} in class to unlock …", and "Get {X} signed off in class." → "Show Sensei {X} in class."
6. **C6:** Sensei's Seal celebration "You are approved to test." → "You're ready for your next belt test!"

## K22b Locked-card wording and wrapping Abilities cards (2026-10-24)
Manager calls:
1. The locked ability card's line "Sign off {X} to unlock (catch-up)" is now "Show Sensei {X} in class to unlock" (e.g. "Show Sensei Self-Defense #4 in class to unlock"). Both this line and the goals card's real-dojo goal use one template, `showSensei()` in packages/sim/src/goals.ts. The "(catch-up)" tag is dropped: it no longer reads well after "to unlock", and the Your Next Step card already says "Catch-up from {belt}".
2. Abilities cards wrap their description and status lines instead of shrinking them and cutting them off with "…" (Rooted Form, Create Distance). Each card is as tall as its text, and a page holds as many cards as fit. Text unchanged. At 667 wide this gives 6 pages instead of 4 for the yellow-belt fixture.

## M7-P12 playtest fixes (K23) (2026-10-24)
Manager calls:
1. **First-floor results card:** after the tutorial floor, Home first shows one simple card: "Floor cleared!", the best room grade, one reward ("You found: {best item}", or a dojo decoration if no item), and Continue. No Sensei popup sits on top. Sensei's welcome, the unlock cascade and the goals come after Continue.
2. **Treasure mark:** the '$' room chip is now a small chest drawn in code (lid, box, band, lock in gold). No new art files. Rest rooms keep '+'.
3. **One short sentence each, kept in content data.** Title and Create lines moved out of client code into the new content/settings/screens.json:
   - Title: "Climb the Tower. Train in the dojo." → "Climb the Tower and train in the dojo."
   - Create: "Sensei says you're a {belt}.\nMake your character!" → "Sensei says you're a {belt}, so make your character!"
   - Guided offer (difficulty.json): "You can try Guided. You can change it any time in Settings." → "Try Guided, and change it any time in Settings."
   - Street Smarts unlock (unlock-schedule.json): "Practice staying safe out in the world. Tap Street Smarts to try it." → "Tap Street Smarts to practice staying safe."
4. **'-100 health': dropped.** The room-clear line no longer shows health lost. It still says "no damage" on a clean room.
5. **Sensei banner vs the treasure door:** the banner's every-frame placement now keeps off the whole door (its tile plus two tiles above the name label), not just the label. It moves just below the door when they would overlap.
6. **'3 COMBO' clears when the fight ends:** no enemies left standing, or the hero is down.
7. **Named monsters checked by hand** with ?named=old-thumper&room=brute-and-swarm at 667 and 844: the name plate and the "freed" line both show.
Also: the Home "For your dojo" line now measures its own height, so a two-line list no longer overlaps "Items found".

## K23b Banner layout fixes (2026-10-24)
K23's four short lines (Title, Create, Guided offer, Street Smarts unlock) were approved as written. Manager calls:
1. **(a) The "freed" banner and "Ouch! The run is over":** the banner moves. Its every-frame placement now treats the big centre message as one more thing to keep off, so if the run ends while Sensei is talking, the banner drops just below "You keep everything you found." The two never overlap, and neither is cut short.
2. **(b) The floor chest:** the same placement also keeps off the chest once it shows (its tile plus a little above). Doors, the chest and the centre message now go through one list of screen boxes, so there is one rule rather than three.

## Keon spelling (2026-10-24)
Jay's call, relayed by the Manager: "Keon is the correct spelling." The orange-belt kata is now "Keon", not "Key On", in everything students see: the fixtures' kata requirement names, the class scroll decoration (now "Keon Scroll" / "The Keon form, ready to open the next door.") and docs/curriculum.md (this replaces the 2026-10-19 "Key On" spelling). Ids are unchanged: the requirement id is `orange-kata`, and the decoration id stays `decor-a6-class-scroll-key-on`, because it is stored in saves and is also the sprite name in the generated art atlas. Ids are never shown, so old saves load as before. drafts/content/katas is left to the Content Designer (S3-K2).

## S3-P1 Kata cards on the Abilities tab (2026-10-24)
Manager calls, following the S3 plan (#161) and decision D1 (names, step counts and arrows only):
1. **Kata data lives in content/katas/** (one file per kata: id, name, requirement id, Form id or null, and each step's directions). The files are built from the Content Designer's drafts/content/katas (#163) with the school's step text, moves and kiai left out. Adding a kata means adding one file; `parseKata` in packages/sim checks each file when the game loads.
2. **The card:** each earned kata gets a "Kata" card right after its Form card, showing the kata name, "{n} steps" and each step's number with an arrow (↑ Front, ↓ Back, ← Left, → Right). A step whose direction is still an open question (no `facing` in the data) shows its number with no arrow. Unearned katas show no kata card; their Form card already says what to show Sensei.
3. **Form links checked:** Basic Form 1 → rooted-form and Basic Form 2 → flowing-form. This matches abilities.json, where the 1st belt's kata unlocks forms[1] (Rooted Form) and the 2nd forms[2] (Flowing Form), so no fix was needed. A test now guards it. Keon and David and Goliath have no Form yet (D3: milestone 10).
## K23c Ability pop-up keeps off the treasure door (2026-10-24)
Manager call: at 667 wide the ability name that pops up after room 1 (e.g. "Ripple Counter") briefly covered the treasure door and its label. The pop-up now uses the same list of protected screen boxes as Sensei's banner (doors, chest, centre message), plus the banner itself and the "Room clear!" line. It moves down below anything it would cover. To make that work, Sensei's "Here is an Insight for you!" banner is now shown just before the pop-up rather than just after it. Text and timing are unchanged.

## S3-P1 merge with main, Manager calls (2026-10-24)
After #167 and #168 merged, S3-P1 took main in with a normal merge commit. Both sides' doc sections are kept.
1. **Ids stay as they are:** `orange-kata` and `decor-a6-class-scroll-key-on` are not renamed; only the names players see say "Keon". Old saves load as before.
2. **docs/GROK_BOTS.md is fixed in #169:** the curriculum list now says "Orange Keon".
3. **A kata shows only once earned:** the Abilities tab gets a Kata card only for katas the student has; unearned ones show nothing extra.
4. **content/katas/ is rebuilt from the Content Designer's updated drafts (#168)** for all four katas. Every step now has a direction, so every step shows an arrow; a step with no direction would still show its number alone (tested).

## M7-P8 Music and Sound (2026-10-24)
Jay's call, relayed by the Manager: AI-assisted WAFU music is fine ("I don't care if music is made by ai personally."). That answers shortlist question 1; the pick stays The Mountain Temple (Vol.35) and The Long Road (Vol.29) (drafts/planning/M7-P8a-music-decision.md).
Manager calls:
1. **Download WAFU only after Jay's yes.** He has now said yes. The itch.io download button needs a browser, so the Programmer downloaded the two zips through the box browser from WAFU's free itch.io pages (the normal free flow, no login), then extracted the files. Only these four files are committed, unchanged and not re-encoded: `mountain-temple-loop.ogg` (2.96 MB), `long-road-loop.ogg` (4.42 MB), `LICENSE-WAFU-Vol35.txt` and `LICENSE-WAFU-Vol29.txt`. The zips stay out of the repo. Both licence texts are kept because their wording differs slightly.
2. **The web preview is OK:** the music files are packed inside the app build and so are reachable in the web preview too. WAFU's rule (schools never get the raw WAV or OGG files) is met because we never hand the files over.
3. **Commit the files directly, no Git LFS.** Only the two seamless-loop OGG files plus WAFU's LICENSE.txt.
4. **Volume is 0 to 5 in whole steps,** with big − and + buttons and five bars, in Settings and outside the grown-up gate. Saved on the device as `dojo.musicVol` (default 3) and `dojo.sfxVol` (default 5, the same loudness as before).
5. **Which track from each pack (Manager call).** "The Mountain Temple" and "The Long Road" are pack names, and each pack has 12 tracks. For the temple I used *The Great Hall I* (`Temple_Hall_01_loop.ogg`, 2:12); the pack README marks it for "inside, the hub". For the road I used *The Grass Road I* (`Grass_Road_01_loop.ogg`, 3:21); the README says "if you only use one track from this pack, use this one". Jay can ask for a different track; it is a one-line change in audio.json plus a file swap.
How it works: content/settings/audio.json maps each screen to a track (Temple for Title, Create, Dojo, Home and Street Smarts; Long Road for the Tower), plus the fade time and the button text. apps/client/src/audio/Music.ts plays on the same audio context as the sound effects. It starts after the first touch, fades between tracks when the screen changes, and pauses when the app goes to the background. A missing or unreadable file just means silence. The files go in **assets/audio/music/** (the game's served folder; vite's publicDir is assets/, so apps/client/public would not be served) as `mountain-temple-loop.ogg` and `long-road-loop.ogg`.

## K24a Tutorial tips wait for the player (2026-10-24)

Manager calls:
1. The Manager approved the M7-P8 track picks (The Great Hall I for the Dojo, The Grass Road I for the Tower) and gave the go for K24a, then K24b, then K24c.
2. **New tutorial waves.** Wave 1 is one Brute (guided Counter). Wave 2 is 3 Swarmers plus a Brute. Wave 3 is a small Swarmer group. Wave 4 is Swarmers from two sides, to practise DASH.
3. **Session 2: lesson-dash is a short reminder** ("Remember: DASH out of a crowd."). It stays a normal lesson; making it a fading follow-up broke 4 session tests.
4. **Health never drops below 1 anywhere on the tutorial floor**, Swarmers included (minHealth 1 covers all player damage; a test locks it).

Programmer calls:
- The tips moved from drafts/ to content/tutorial/tutorial-floor.json (13 steps, `advance` 'tap'|'move', `waitFor`), and the game runs from that file.
- Every tip waits for a **Got it** tap (the game pauses), then waits for the player to try that move before the next tip. All auto-advance timers on the tutorial floor are gone; multi-line tips show together.
- Enemies and new waves hold (`enemyHold`, `waveHold` in the sim) until the matching tip's Got it. A step that can no longer happen (for example, no enemies left) ends quietly. There's no failing and no countdown.
- The tip box is about 65% see-through, with an outline and shadow on the text. It keeps off the doors, chest and messages and, on the tutorial floor, off the hero.
- On the tutorial floor every enemy sees the player (`seeAll`), so no enemy waits off-screen while a tip asks the player to beat it.

## K24c Closer tower view and full retina sharpness (2026-10-24)

Manager calls:
- **K24a's two tradeoffs are okayed:** (1) on the tutorial floor every enemy sees the player (`seeAll`); (2) the paused tip can cover the health bar when the hero is near the bottom of the screen. That's fine, since health can't drop below 1 there.
- **Keep the 3× cap** on retina sharpness (DPR capped at 3).

Programmer calls:
- **Closer view.** The tower now shows about 6.75 tiles top to bottom instead of 8 (`VISIBLE_ROWS`), so the characters and enemies look bigger.
- **Full "retina" sharpness.** The game now draws at the phone's real pixel count, not its basic screen resolution. The canvas has DPR real pixels per screen point (DPR is the phone's pixel ratio, capped at 3) and is shown shrunk back to the screen size. Every camera is zoomed by DPR, so the layout code still works in screen points through a new `view()` helper, and tap positions are divided by DPR where code reads them directly. Nothing looks different except sharper.
- **Cost.** It draws 4 to 9 times as many pixels. In the build box's browser (software drawing, no graphics chip) the frame rate went from about 36 to about 13 frames per second at 844×390 at 3×, and memory went from 81 MB to 86 MB. Real phones draw with their graphics chip, so this box can't show real phone speed. If Jay's phone feels slower, set the cap to 2 (one line in ui/theme.ts).

## K24b — attack wind-up cue + COUNTER window (2026-10-24)
- Before an enemy attacks it shows a cue drawn in code: a "!" in a ring that fills from the top (red), turning gold and full during the counter window.
- During the counter window the COUNTER button gets a gold ring and flashes. With Reduced motion there's no pulse or flash; the cue and a steady bright COUNTER stay. No art changes.
- The Sensei tip box avoids the cue so it never hides it.

## S3-P1b — kata cards readable (2026-10-24)
- Kata step arrows are drawn as thick shapes as tall as the bold 13px step numbers, so they no longer shrink to dots at 844 (S3-T1 bug 1–2). Steps wrap one whole step at a time.
- Earned kata cards are grouped together at the top of Abilities (S3-T1 bug 3) instead of after each Form.
- No kata directions or step data changed.
- Manager-okayed K24a tradeoffs (named here as asked): (1) on the tutorial floor every enemy sees the player; (2) the paused tip can cover the health bar when the hero is near the bottom of the screen, which is fine since health can't drop below 1 there.

## R-BAL-9c — live enemy numbers (2026-10-24, targets from #188)
Jay's balance calls (D1–D5, drafts/planning/balance-research.md), recorded here:
- **D1:** enemies are scaled to the *expected* Artist for each tier, not the actual player.
- **D2:** the target bands are OK as written (Swarmer 2–4 hits, mid 5–10, Brute 10–20, Floor-keeper 40–80; enemy hits to KO the player: 12 / 8 / 5 / 5 at least).
- **D3:** XP steps are softened so the last step is ≤ 10 runs, using weights (k+11) (R-BAL-5).
- **D4:** Endless stays +3% per floor with no cap (R-BAL-6 dropped). **Manager-requested replacement (unpublished):** see the 2026-11-10 G2B-31 entry at the bottom of this log. Manager reports Jay approved on Nov 10: “Yes, cap endless at floor 13 like the Tester suggests.”
- **D5:** Challenge is ×1.5 enemy Health and Power.

Live enemy changes (maxHealth / power / guard; nothing else changed):
- Swarmer 40/8/0 → **20/7/0** (DECIDE-2), Shield 90/15/15 → **66/11/15**, Brute 180/25/25 → **126/17/25**, Floor-keeper 700/26/30 → **495/17/30**.
- Checked with drafts/planning/r-bal-9c-check.py against #188's expected white Artist (Standard / Challenge ×1.5). Hits to beat: Swarmer 2/3, Shield 6/9, Brute 12/18, Floor-keeper 50/75. Enemy hits to KO the player: 18/13, 12/8, 8/5, 8/5. All in band; the player always survives at least 5 hits.
- Elite and named Brutes follow the Brute (Guarding Brute 158 Health, Old Thumper 189). Their tests were updated to the new numbers.
- Not in this PR: R-BAL-9b (per-tier gear caps, including the white gear cut). It waits on DECIDE-1 (R-BAL-9a, Jay), which isn't recorded yet.

## R-BAL-4 — bad-luck counter locked (2026-10-24)
- A test (packages/sim/test/r-bal-4-bad-luck.test.ts) fails if `LOOT.guaranteedRareOnRun` is above 5, so a rare is always promised by run 5 at the latest.
## R-BAL-5 Softer XP steps (D3)
Jay's D3: level steps are weighted step + 11 (PROGRESSION.xpStepSoften), so a 3-month tier goes from 1.4–14.2 runs per step to 5.7–10.0. The tier total is unchanged, so the time to reach the cap is the same; early levels just come a bit slower and late levels a lot faster. Test: packages/sim/test/r-bal-5-xp-steps.test.ts.
## K25 — slower tempo, calmer screen shake (2026-10-24, from Jay's phone playtest via the Manager)
- **One tempo value.** `TEMPO.speed = 0.88` in packages/sim/src/config.ts (about 12% slower). The rules still count the same ticks; the client plays each tick 1/0.88 times longer. So movement, enemy speed, attacks, character animations (LayeredSprite) and the Game scene's tweens all slow together, and every wind-up and counter window lasts longer in seconds (50 ms → about 57 ms per tick). No tick numbers were edited, so no sim or balance test changed.
- **No shake on the player's attacks.** Basic hits, Strikes, Perfect Counters and enemy-down hits keep their short freeze (hit-stop) but never shake the screen (`SCREEN_SHAKE.playerAttackScale = 0`).
- **Being-hit shake only for older students.** The shake when the player is hit is on only at Brown belt and up, or on Challenge, at 65% of its old strength, and always off with Reduced motion (`SCREEN_SHAKE`, `hurtShakeScale`). Programmer call: a Block (hit while guarding) follows the same rule as a hit.
- Named-monster tell shakes (content timing) are unchanged; they already respect Reduced motion.

## K25b: a Block never shakes (Manager's call, 2026-10-24)
A Block is a success moment, so it never shakes the screen, at any belt or difficulty. Only being hit shakes (K25 rules: Brown and up or Challenge, 65%, off with Reduced motion). `eventShakeScale('block', …)` is always 0. This answers the K25 open question about Block. Test: packages/sim/test/k25b-block-no-shake.test.ts.

## R-BAL-9b: per-tier gear caps; white gear cut (Manager's call, 2026-10-24)
The Manager made the white gear cut from #188 (DECIDE-1, option a) under the balance calls Jay delegated to the Manager. The game hasn't launched, so no kid loses anything.
- GEAR_CAPS has all 10 tiers (Power / Health / Guard / Jade): white 1/10/3/4% … black 34/211/17/26%. Before, white was 4/30/8/12%.
- White loot (content/loot/gear.json): hands Power 1/1/1/1, gi Health 3/5/8/10, gi Guard 1/2/2/3, Jade 1/2/3/4%.
- Drops are clamped to the tier cap, including the Jade charm's Power share. maxGearScore uses each tier's own caps instead of white × tier.
- Not done here: ENEMY_SCALE for enemies outside their home tier (spec item 5), because no enemy appears off-tier yet; per-tier loot tables (R-BAL-10); XP steps (R-BAL-5, #204).

## R-BAL-12: real training powers combat (2026-10-24; #193, #195, drafts/planning/R-BAL-12-training-powers-combat.md)
Jay's Decisions A and C and the Manager's Decision B, from the R-BAL-12 doc:
- **A (Jay):** training gives 40–60% of a typical student's power. The sim gives 51–54% at every belt.
- **B (Manager):** one enemy multiplier per belt (`ENEMY_TRAINING_SCALE`, internal), and every stat a kid sees is a whole number. Content files keep BASE numbers. A run scales Health and Power with `Math.round`; Guard and timings never scale.
- **C (Jay):** a class-only kid being a little weaker is OK. No nag or guilt messages; training only adds, never takes away. No timers, streaks or decay.
  - *Clarified (L20-D, Nov 2026):* the Blessing now counts runs, not hours, and shows no countdown (OV-B5). The aura reads the best streak ever, which never goes down (LP-B3). So nothing ticks away or is lost.

What is in the code:
- `TRAINING_STATS` per belt: a sign-off adds Power + Health, a Training Point adds Health (counted up to 28 × tier), a stripe adds Guard. A piece keeps the value of the belt it was earned at.
- `trainingStats()` feeds `characterSetup`.
- Save migration: `TrainingState.stripesByBelt` is rebuilt by `migrateStripesByBelt`. Extra stripes from an old save that kept only a count go on the oldest belts with room, then on the current belt. It never removes anything.
- Test file: r-bal-12-training-stats.test.ts.
- Not done here: UI gain words (R-BAL-12d); the weapon's disarmedPower isn't scaled.

## R-BAL-12 enemy scale retune (Manager call, option B, Oct 24)
- **Manager, option B:** re-run the band check on #203's lowered base numbers × `ENEMY_TRAINING_SCALE`, and retune the scale so every live enemy stays inside the #188 bands at every belt.
- **What the check found:** the old scale (yellow and up) was a ratio against the #188 Artist of each belt. It assumed enemy files built for that belt. The live enemies have white-belt base numbers and appear at every belt, so from yellow up they were far too easy. Swarmer took 1 hit, and the Floor-keeper fell in 7–33 hits instead of 40–80. White was already in band.
- **New rows (Health × / Power ×), white to black:** 1.27/1.19, 2.14/2.06, 3.19/3.14, 4.65/4.32, 6.56/5.6, 8.46/7.06, 10.77/8.7, 13.1/10.36, 15.91/11.94, 18.72/13.8. White is unchanged. Each row passes for all three model students (typical, trains more, plays only) on Standard and Challenge ×1.5. Each row also keeps the typical student's hits and KO counts as close to white's as the bands allow. Fit: drafts/planning/r-bal-12f-live-check.py.
- **Bopper base 110/16 → 66/11** (Guard 10 and disarmed push 8 kept). No scale row could keep the Bopper in the mid band alongside the other four. Its Challenge KO fell below 8 at every belt. This changes the A5 numbers from #102/#118.
- **Guard:** `test/r-bal-12-bands.test.ts` checks every live enemy, belt, student, Standard and Challenge, and fails if a new live enemy file is not listed. Against the old scale, 131 of its cases fail.
- **Open:** the drafted C13 enemies (drafts/content/enemies) are built for each belt's Artist. If they go live as they are, this scale would double-count. They need white-base numbers, or their own scale, when they land.

## K28: K25 feel fixes (from the K25 QA report)
- **Real time.** The wind-up sound length and the warning timer use `ticksToRealMs` (realMsPerTick), so they match the slower tempo (B1, B2).
- **Challenge timers.** "60 s" now means 60 real seconds. Both the on-screen clock and the in-time check use `realSecondsToTicks` (about 1056 ticks instead of 1200) (B3). Par seconds for grades are unchanged.
- **Belt gate by rank.** The shake rule now checks belt rank: tier 8 and up, which is Brown in the standard 10-belt order. It no longer looks for the id 'brown', so a school with different belt ids still gets the shake from rank 8 (B4). A school with fewer than 8 belts gets the shake only on Challenge.
- **Named-monster wind-up shakes** (the Brute stamp) follow the hit-shake rule, through the same helper (`hurtShakeScale`): Brown rank and up or Challenge, at 65%, and never with Reduced motion (the Manager's answer to the K25 QA's DECIDE 2).
- **Removed `eventShakeScale`** and its test (k25b-block-no-shake.test.ts). Nothing used it after K28. The K25b rule that a Block never shakes is unchanged; it is part of the one shake rule, `hurtShakeScale({ kind: 'block', … })`, which always returns 0. Test: k28-real-time-rank.test.ts.
- **Manager call:** a school with fewer than 8 belts gets the hit and wind-up shake only on Challenge. That's fine for now.
- **Manager call:** par times for room grades stay in game time (rules seconds), not real seconds.
## K27: tutorial fixes from Q5 (2026-10-24, plan approved by the Manager)
- **Closing line (Manager's call; Jay will see it).** The door tip's last line was "What was your favorite part?", which a child can't answer. It is now "Great job! You finished the training floor." (content/tutorial/tutorial-floor.json).
- **Chest and boss tips wait for their own room.** The chest tip shows only in the vault and the boss tip only in the boss room (Q5 B2: the chest tip showed in room 1).
- **Boss tip closes on Got it.** "A big one!" no longer stays over the boss for the whole fight (Q5 B1).
- **The "!" cue stays below the boss bar.** While a boss bar shows, a wind-up cue is never drawn higher than just under the bar and the boss's name (Q5 B1).
- **Tutorial tip placement.** The tip and its Got it take the first spot clear of the hero, the doors and their labels (HOME), the chest, the boss and the action buttons. If no centred spot is clear, the box slides to the left edge, away from the buttons (Q5 B3, B4). If nothing is clear at all, it sits in the bottom-left corner. Tutorial tips wrap narrower (screen width minus 260 px) so they fit beside the buttons on a 667 px screen. The tip box opacity is unchanged.
- **COUNTER's gold ring only when it's ready.** The gold ring and flash show only while COUNTER can be pressed, so a gold ring never sits on a dimmed button (Q5 B5).
- 2026-10-24, Manager (K27 retest): the boss "!" must be full strength above the boss, or beside it if there's no room, clear of HOME and the health bar. Done by trying above, then right, then left of the enemy, and keeping the first spot clear of the boss bar and every door label.

## K29: end-of-run clock in real seconds (2026-10-25, approved by the Manager)
- The clocks a player reads after a run (room-clear line, Last run "Time", Fastest floor) now show real seconds, using the same ticks-to-real-ms conversion as the K28 Challenge timer (`realClock` in packages/sim/src/config.ts). They read about 12% short before.
- Manager's call: par times and room grades stay in game time.
- Note: 1200 rules ticks are 60 s of game time, which is about 68 real seconds at tempo 0.88; 60 real seconds is `realSecondsToTicks(60)` = 1056 ticks. The test checks both.
- Note for other dojos: the hit-shake cut-off (`SCREEN_SHAKE.hurtFromTier`, rank 8 = Brown) assumes the standard 10-belt order. A school with a different number of belts will need that rank mapped onto its own belts (for now, schools with fewer than 8 belts only get these shakes on Challenge, Manager's call in K28).

## K30: HOME label clear of the boss (2026-10-25, approved by the Manager)
- Found in the K27 retest: in the boss room the HOME door label sat on the boss's head and its health bar.
- Simplest fix: each frame, if a door label overlaps a live boss's head, health bar or name, it slides sideways to the far side of its door from the boss. Otherwise it stays centred on its door. Same place as the existing keep-under-the-top-bar rule.

## K31: boss name and small health bar as one pair (2026-10-25, approved by the Manager)

- One shared rule, `bossTagLayout` (packages/sim/src/bossTag.ts): the name, a fixed 4 px gap, then the small bar, stacked above the boss's head. If the stack would rise into the top HUD strip (above HUD_BOTTOM + 4, under the player's bars) (boss near the top of the screen), both move below the boss's feet together. The pair is always clamped on screen and the gap never changes.
- The name now follows the boss instead of sitting fixed under the big top bar, so the pair can't be pulled apart. The big boss bar stays where it is.
- HOME and other door labels: the name slides sideways off a label it would overlap. The combo counter is a keep-clear box too: if the pair would touch it, the same rule runs with the combo's bottom as the floor. The boss '!' cue (`windupCueSpot`) treats the pair's box as a keep-clear area, like door labels.

## K31 follow-up: name follows the boss (2026-10-25, Manager call)

- Manager call: OK for the boss's name to follow the boss (as part of the name + small bar pair) instead of sitting fixed under the big top bar.
- After merging K30: K30's `keepLabelOffBoss` also keeps door labels off the pair's box (`bossTagWorld`, including when the pair sits below the boss), and K31's `placeBossTag` still slides the name off any door label. The label moves first in the frame, then the name, so they don't fight.

## K31 QA fixes (2026-10-25)

- `bossTagLayout` now takes one input object (boss x/head/feet, the pair's half width, the screen band, and boxes to avoid) and returns ONE x for the pair. The name and the bar both use it, so they can't split. The pair is clamped on screen as a unit at the left and right edges.
- Keep-clear boxes: door labels (HOME), COMBO and its "+N% power" line. The pair first slides sideways off a box (away from the box's centre, towards the boss); if that can't clear it, it drops below the box. This applies to the above spot and the below-the-feet spot.
- Unit tests cover the edge clamp, the HOME slide, and the below spot with COMBO + power line.
- The boss '!' cue refreshes the pair's box for the current frame before choosing its spot (no extra padding). Root cause of the last 667 miss: while the pair slid sideways off COMBO as it faded in, the pair covered both side spots, so the cue fell back to a fixed spot on top of it. Now, when the side spots are blocked, the cue goes just past the pair's edge, or under it.

## K32 gear icons (2026-10-25)

- Manager calls (K32 GO, 2026-10-25):
  - (a) The #212 slot + rarity icons replace the Batch 8 per-item icons everywhere gear shows: the Gear screen worn slots and bag cards, the results list, the first-floor reward line and the in-run loot note. Two items in the same slot and rarity now share one icon; the name tells them apart.
  - (b) The worn-slot icon grows from 22 px to 40 px, on the left of the box, as long as it fits at 667.
  - (c) Importing #212 is approved: the 15 sprites are copied as-is from incoming-art/gear-drop-icons/sprites/ to assets/art/gear-drop/.
  - (d) The legendary icons stay, though legendary gear doesn't drop yet. The jade charm's red cord is not touched here (#214).
- The icons are plain images keyed `gear:<slot>:<rarity>` (`loadGearIcons` / `addGearIcon` in apps/client/src/art/gearIcons.ts), not an art pack: they are 128x128 each and the frame already carries the rarity, so there's no tint.
- A results-list line now stays on one line (it shrinks the text, down to 10 px), so its icon always lines up with it.
- Manager call on #226 (2026-10-25): keep the 40 px worn-slot icon, and wrap long worn-item names onto 2 lines with no ellipsis, so the full name shows at 667. To give the name room, the icon sits top-left with the slot and stats beside it, and the name spans the box's full width below. `twoLines` shrinks the name (13 px down to 10) until it fits in 2 lines with no word past the edge. All three boxes grow to the tallest one, and the bag fits the rows that are left.
- Manager call on #226 after QA (2026-10-25): it's OK for a charm's effect text in a worn slot to end in '…' when it doesn't fit. The full text shows on the bag card and in the detail line.

## R-BAL-12d Gain words (2026-10-24)
- Show training gains as plain "+N Stat" words on the moments a kid already sees (sign-off, sign-offs list, stripe). Each gain uses the belt it was earned at. No new screen, no counters, no "missing" or "next time" words. Wording is in content/ so Jay can change it without code. A test bans nag/guilt/streak words and caps lines at 8 words.

## R-BAL-12e: enemy weapon disarmedPower scales too (2026-10-24)
A weapon's `disarmedPower` (the Bouncy Bopper's push) now uses the same per-belt Power scale as the enemy's Power, rounded to a whole number. The content file keeps the BASE number (8). A disarmed push still hits softer than a normal swing at every belt. Test: r-bal-12e-disarmed-power.test.ts.


## K26 Sign-off list layout (2026-10-24)
- Fix the root cause (no column width) instead of shortening names: fixed column width + word wrap, measured row heights. Text floor is 12 px; past that we show "…and N more" (positive, points to the Board) rather than shrinking further.

## P-MENU-a shared button + motion tokens (2026-10-25)

- Manager calls (2026-10-25):
  - P-MENU-a has the go, built as the plan in drafts/planning/P-MENU-menu-polish.md §2.
  - Item d: keep K32's 40 px worn-slot icon and 2-line names; the empty-bag icon is drawn in code (no art file).
  - Item f: the first lit Seal plays the bow bell once; it stays silent when sound is off.
- Tokens (spacing, type, corners, 44 pt tap size, motion) live in apps/client/src/ui/tokens.ts with no Phaser import, so Vitest can check them; theme.ts re-exports them.
- The shared rounded button (ui/button.ts) acts on finger-up inside, cancels on slide-off, and has an invisible tap area of at least 44 x 44 around the drawing. A finger that slides onto a button and lifts does nothing.
- Reduced motion: buttons don't scale; they brighten at once and fade back over 120 ms. The Blessing glow stays still.
- The soft tap sound is made in code (Sfx.tap), so no sound file and no new dependency.
- Practice room moved down 2 pt (8 pt gap) so its 44 pt tap area doesn't touch ENTER THE TOWER's.
- Manager call on #228 (2026-10-25): the tap sound is fine as is; Jay tunes it at the menu check.
- Manager call on #228 after QA PASS (2026-10-25, /workspace/qa/2026-10-25-pmenu-a.md):
  - Fix the Blessing glow so the alpha you see breathes 0.25 to 0.15. Before, the tween ran over a 0.25 fill, so it showed about 0.04. The circle now has a full fill and the object's alpha carries the breath.
  - The first-floor summary card's Continue uses the shared button() at 44 tall.
  - Gear cards are left for P-MENU-b.

## B-WRAP Capacitor 8 wrap (2026-10-25)

- Manager calls (B-WRAP GO, 2026-10-25):
  - These packages are approved and pinned to exact versions: @capacitor/core, cli, android and ios 8.5.3; @capacitor/app 8.1.2; @capacitor/screen-orientation 8.0.2. No other new dependencies.
  - The app id is `com.placeholder.dojoascent`, a PLACEHOLDER. Jay picks the real one before any store upload, because it can't change after.
  - The app name is "Dojo Ascent". No new art: the Capacitor template's default icon and splash stay until Jay's icon is ready.
  - Generate ios/ only if it works without a Mac. It did (Capacitor 8 uses SwiftPM), but it can only be built on a Mac or the B-CI macOS runner.
  - Pause in the background with the smallest code. One `setAway()` in main.ts sleeps the game loop and suspends the shared audio context (music and sound effects). It runs on `visibilitychange` and, in the app, on @capacitor/app's `appStateChange`.
- Landscape: Android uses `sensorLandscape` in the manifest, iOS lists landscape only, and the app also calls ScreenOrientation.lock. Full screen: no status bar (Android windowFullscreen, iOS UIStatusBarHidden). The safe areas keep using the existing CSS `env(safe-area-inset-*)` on #game.
- The Android debug APK is built on the box with JDK 21 and Android SDK 36 (tooling only, not in the repo). The emulator smoke test wasn't possible: the emulator hung at boot on the box.

## node-22 (2026-10-25)
- Manager call: the repo's Node version matches Capacitor 8, whose CLI needs Node 22+. `engines.node` is now `>=22` (package.json and the lockfile's root entry). `.nvmrc` already said 22. The repo has no CI workflows yet, so there was no CI Node version to bump; B-CI should use Node 22.

## B-BELT grown-up belt entry (2026-10-25)
- Manager call (BETA-DEC15 D2): until the DojoForge feed sends it, a grown-up types in the real belt and stripes behind the existing grown-up gate. The sum question leads to the play-time screen, which now has a "Belt & stripes" button. Nothing leaves the phone.
- The entry is saved in the profile (`beltEntry`, in the same localStorage save), so it survives a restart. Saves without it load with `null`.
- It never lowers anything. The saved entry only goes up (belt first, then stripes), and the game uses it only when it is above what the feed shows. Lower choices are greyed out on the screen.
- A higher belt begins like a fresh promotion. Earlier belts count as passed (the existing legacy grant unlocks their items). The new belt has no sign-offs and 0 classes in rank, and Sensei's Seal is off. Stripes on lower belts from the feed are kept. Entered stripes use the words Respect and Great Effort, because a grown-up enters how many stripes there are, not which ones.
- Scope: belt and stripes only. Entering sign-offs (also in D2) is a follow-up.

- 2026-10-25 — Manager call on #246 (QA fixes): changing the belt chip resets the stripe pick to 0 (never below the saved floor on that belt) via sim `pickBelt`; Save now opens an "Are you sure?" card (shared `button()`) because saves only go up; origin/main merged normally. Promotion still plays at the next dojo visit. Celebrations reduced motion and "practiced" wording moved to bot-code/fix-celebrate-rm; square buttons go to P-MENU-c.

## R-BAL-14b (2026-10-25)
- Manager call: wire the #237 charm amounts. `lowHealthFocus` amounts are now the extra share (game multiplier = 1 + amount), so Kind Stone 0.25 = x1.25. Rally's Insight amount goes from 2 to 1 so it stays x2. Great Lamp 1 = full DASH recharge and Feather 1 = +1 COUNTER tick; the code already did both, so they only got tests. check-c7 accepts plain kid text for COUNTER-window charms whose amounts are whole ticks.
- The live content/loot/gear.json has only the 3 white charms. Lotus and Crane already match #237. Jade stays at the #188 white amounts (R-BAL-9 DECIDE-1 is still open). The 9 tier charms are not in the live file yet, because live loot has no per-tier drops; they come in with the tier-2+ gear import.

## P-MENU-b (2026-10-25)
- Manager approved the plan. A gear-card pick stays instant (the K32 detail block still shifts the grid until P-MENU-d). Code was only moved, nothing restyled. Gear cards keep their plain tap; press feedback on them moves to P-MENU-d with the new card. A Let go also redraws the tab bar, because the Gear (n) count changes.
## B-BELT Manager stand-ins (2026-10-25)
- Manager calls on #246's open questions, standing until Jay decides otherwise:
  - No sign-off entry in the beta. An entered belt starts with 0 sign-offs and the Seal off.
  - Entered stripes keep the placeholder words "Respect" and "Great Effort".
  - No undo for a belt entry. The only way back is the B-SAFE wipe-data button, which resets everything, including the belt.

## B-SAFE kid-safety items (2026-10-25)
- Manager calls (B-SAFE GO, 2026-10-25):
  - Wipe clears everything the game saved, by key prefix. That includes the belt entry and the play-time limit (Manager call: the wipe must reset the belt).
  - Beta builds switch every test flag fully off: all URL flags and the dev day offset. A beta build is made with `npm run build:beta`, which runs `vite build --mode beta` and reads `VITE_BETA=1` from `apps/client/.env.beta`.
  - The "saved on this phone" text is a PLACEHOLDER in `content/settings/safety.json`, to be aligned with B-DOCS.
- Choices made while building:
  - The wipe also removes the older `dojo.` settings keys (Reduced motion, Music and Sound volume). They don't start with `dojo-ascent-`, so a prefix-only wipe would have left them. Renaming them would have reset every player's settings. A Vitest check fails if a new saved key uses neither prefix.
  - Both hidden 5-tap testing screens (Home and Dojo) are off in beta builds. They let anyone switch fake student profiles and get every decoration, so they count as test flags.
  - The grown-up gate moved into `ui/grownUpGate.ts` so outside links can share it. `openOutsideLink()` is the only allowed way to leave the game, and a Vitest source scan fails on any other `window.open` or `location` change. The game has no outside links today.
  - After a wipe the app reloads, so every scene and module reads the empty save. The first-launch note shows again.
  - The wipe button sits in the play-time screen's bottom-left corner, away from #246's "Belt & stripes" and Done buttons, so the two PRs merge in either order.
- Manager call on #249 (2026-10-25): the "Saved on this phone" card uses the privacy wording from #240 (`drafts/planning/BETA-privacy-page.md`, "The short version"), word for word, and the PLACEHOLDER marker is gone. If the privacy page changes, `content/settings/safety.json` changes too.
- QA small fixes on #249 (2026-10-25, qa/2026-10-25-b-safe.md):
  - The B-BELT confirm card's cancel button now reads "Not yet" (`content/settings/belt-entry.json` `confirmNo`), so it no longer shares the name "Back" with the screen's own Back button.
  - The outside-link source scan in `b-safe.test.ts` also catches `window.location = …` / `location = …` and any `.href = …` assignment (for example on an `<a>` element). `==`/`===` comparisons don't match. Checked: it passes on current code and fails on planted `window.location =`, `location.href =` and `<a>.href =` lines, which were then removed.
## fix-celebrate-rm (2026-10-25)
- Manager call (QA on #246): the Reduced motion Celebrations fix and the "practiced" wording ship in their own small PR, not in #246. "Counted" means `legacy` (already passed that rank); a mix shows the real sign-offs line first, then the practiced line. Square buttons go to P-MENU-c.
## P-MENU-c
- Manager call (2026-10-25): P-MENU-c approved as planned. Merge order: #253, #249, #250, #252, then P-MENU-c. #249 (B-SAFE) was still open, so `bot-code/B-SAFE` is merged into this branch (a normal merge) so the gate and play-time buttons exist; #249 must merge first.
- `button()` gained `selected` (3 pt gold outline), `disabled` (35% and not tappable), `stroke`, `labelColor`, `labelWrap` and `labelDx`. The tap zone is added last to the given container, so it always sits above that container's dim layer.
- On a 375 pt tall phone the left column did not fit §3a's sizes with a Blessing line under the bar. The Blessing moved into the character block as a third 12 pt line, and the Path card uses 12 pt padding (not 16) when it is shorter than 69 pt.
- The XP bar remembers what it last showed (`dojo.xpBarShown` in localStorage). After a run it fills from that to the new value (from empty after a level-up). Nothing remembered means no animation.
- CreateScene's round colour dots keep their own handler (circles with 44 pt hit areas); they are not square buttons.
## fix-celebrate-rm (2026-10-25)
- Manager call (QA on #246): the Reduced motion Celebrations fix and the "practiced" wording ship in their own small PR, not in #246. "Counted" means `legacy` (already passed that rank); a mix shows the real sign-offs line first, then the practiced line. Square buttons go to P-MENU-c.
## practiced-cards (2026-10-25)
- Manager call (follow-up to #250): one counted technique shows "PRACTICED!" / "You practiced X!". The many-techniques title says "N techniques practiced!", or "R signed off, C practiced!" for a mix. Real sign-offs are unchanged. Built on bot-code/fix-celebrate-rm (reuses its rewards.ts helpers), so #250 merges first.
- Manager call (Oct 25): "Gate lock lit." shows on a one-technique card only when that sign-off lit a lock on the Gate, meaning a real sign-off of one of the current rank's techniques (`litGateLock`). It is hidden for counted (legacy) and catch-up techniques.

## P-MENU-d (2026-10-25)
- Manager extra: on a mixed sign-off card, rows that were really signed off show a green bold ✓. Counted practiced rows show "○ … (practiced)". (`signOffsRow` / `signOffsMixed`, tested in mixed-signoffs.test.ts.)
- DECIDE (K32): kept the 40 px worn-slot icon. Worn names wrap to two lines and end in "…" if they still don't fit.
- The Gear grid's rows depend only on panel space (`gearGrid`). The detail sheet lays over the panel and moves to the top when the picked card is in the bottom rows, so a pick never moves or hides a card.
- Merged origin/main (#249, #254) normally; docs conflicts kept both sides with main first. #252 (practiced-cards) is still unmerged and is carried in this branch.
- 2026-10-25 — Tester (#257 QA): the worn-gear row is pinned to GEAR.wornH (86) so the bag grid's y never moves after Wear (194 before and after at 667/844/932).

## P-MENU-e (2026-10-25)
- Manager call (Oct 25): P-MENU-e approved as written: Gate and Dojo popups use the shared rounded button(), the resume offer and other square Dojo panels become rounded, CreateScene buttons drawn at least 44 tall. Keep the Boy / Girl labels exactly as they are (still an open question for Jay).
- The Gate tab's READY chip now pops once (MOTION.pop) instead of blinking forever, and the sundial and Sensei's Seal sit on two equal rounded cards. The rest of work-board section 3c (lock sizes, label sizes, first-lit Seal bell) is not in this PR.
- #257 (P-MENU-d) was still open, so bot-code/P-MENU-d is merged into this branch (a normal merge); #257 must merge first.

## B-GEAR-BUG (2026-10-25)
- Manager call (Oct 25): urgent bug from Jay's iPhone (Safari, landscape): gear can't be taken off or changed. Goes before P-MENU-f; keep it small, since a full Abilities and Gear redesign is planned.
- Root cause: worn gear is left out of the bag grid, and the worn-slot cards were plain drawings with no tap. A worn item could never be picked, so there was no sheet and no way to take it off (`unequip()` existed in sim but the client never called it). Touch input, depth and the sheet's close/block zones were checked and are fine: Wear and Let go fire on a real touch tap at 844x390 and 932x430.
- Fix: each filled worn card is a shared button() that opens the detail sheet for that item; for a worn item the sheet's first button is "Take off" (unequip, item goes back into the bag). The sheet also shows when the bag is empty (everything worn).
## B-LASTRUN (2026-10-25)
- Manager call (Oct 25): urgent fix from Jay's iPhone test (Safari, landscape). The Last run panel must never overlap at landscape phone sizes; keep it small, an Abilities/Gear redesign is planned.
- Every block stacks below the measured height of the one before (ui/tokens.ts S1/S2). Personal bests sit on the panel's real bottom edge (or just below the content, whichever is lower), and the item list only gets the rows left between, with "+N more in your Gear" for the rest.
- A very long "For your dojo" list is cut with "…" so at least the item heading and one row stay visible; the full list is in the Dojo. Personal bests drop to one column when a row doesn't fit in half the width.
## P-MENU-f (2026-10-25)
- Manager call (Oct 25): the rest of work-board 3c becomes P-MENU-f (lock and label sizes, 96-tall Seal cards, the Seal's first-lit pop and bell). Plan approved, with one condition: the new "seal seen" save field must load old saves cleanly, defaulting to already-seen for Seals that are already lit (no flood of bells for returning players), with a test.
- Built that way: `Profile.sealsSeen` (belt ids). Old saves load it as null; the first Gate view fills it with the Seal already lit, silently. It only ever adds ids. The bell is `sfx.seal()`, the bow's bell alone, made in code (no sound file) and following the sound volume. Reduced motion skips the pop, not the bell.
- The square testing panel stays square (Manager: developers only).
## B-POLISH-1 (2026-10-25)
- Manager call (Oct 25): two small follow-ups from QA of #261/#262, one PR.
- Gear: the empty-bag hint (bag icon + words) is hidden while a worn-item sheet is open (`showEmptyBagHint`), so it no longer shows faintly behind the sheet.
- Last run: when zero item rows fit (667x375), the line reads "N items in your Gear" instead of "+N more in your Gear"; "+N more" stays when at least one name shows (`lastRunMoreLabel`).
## P-MENU2-a (2026-10-25)
- Manager call (Oct 25): P-MENU2 plan #259 merged; P-MENU2-a and b plans approved as written. Go.
- Jay picked mood A (warm dojo wood and paper) for D1. D2-D6 follow the planner's picks: D2 a 2-pick loadout (Stance + Virtue); D3 "Learn this at the dojo" / "Ask Sensei about this one", no locks, no counts; D4 tap-to-equip first, drag as a bonus; D5 read-aloud after the beta; D6 no numbers in the Fighting Style preview.
- Placeholder art only, drawn in code (wood frame, switch colours in `theme.ts` WOOD). No image files until Jay OKs the Artist's samples.
- New sizes (`BOARD`, `abilitiesSwitch`, `cubbySize`) live in `ui/tokens.ts` and are re-exported from `theme.ts`, so Vitest can test them without Phaser. No existing token changed.
- Abilities opens on Trophy Case for now; "open on Trophy Case after a new unlock, else Fighting Style" waits for the unlock tracking in P-MENU2-c and a real Fighting Style (P-MENU2-e).

## P-MENU2-b: Trophy Case (2026-10-25)
- Built on P-MENU2-a (#264), using the Manager's go, mood A (warm dojo wood) and D2-D6 as the planner recommended.
- The Trophy Case now replaces the old list. It has a belt ribbon with one knot per belt (earned belts in colour, the current belt glowing with its stripes, later belts drawn as paper outlines) and four shelves: Katas/Forms, Kicks/Strikes, Self-defense/Seals and Character stripes/Virtues. Earned items come first on each shelf.
- Cubbies are 96 or 112 wide (`cubbySize` rule), with up to 4 per row, built on `button()`. Pages show as dots between 44-tall ◀ ▶ buttons, with no "n / m".
- An earned cubby is a wood card with a red seal stamp, and its sheet says "Signed at <belt>". A not-yet cubby is a paper card with the icon at 30% alpha, a lantern and "Learn this at the dojo" in 12 pt, and its sheet says "Ask Sensei about this one". There are no locks and no counts.
- The detail sheet shows the icon, the real name, one line on what it does, the status line and, for earned katas, the kata arrows. It slides up, or fades in when Reduced motion is on.
- All wording lives in `content/abilities/trophy-case.json`, including the switch labels from A. The model is in `apps/client/src/ui/trophyCase.ts`, which has no Phaser, so Vitest can test it.
- All art is placeholder, drawn in code (seal, lantern, ribbon). No new images were added; the existing icon set is reused.

## P-MENU2-b follow-up: Manager calls (2026-10-25)
- **2 shelf rows per page.** When 2 rows fit, a Trophy Case page shows 2 shelf rows: a slimmer 28-tall ribbon, 44-tall ◀ ▶ at the sides of the shelves, and dots in a slim strip below. On these pages cubbies may shrink below 96, but never under `BOARD.cubbyMin` (72). When 2 rows don't fit, the page falls back to 1 row with the 40-tall ribbon and the 44-tall ◀ dots ▶ pager. Result: 1 row at 667x375 (5 dots), 2 rows at 844x390 and 932x430 (3 dots).
- **Darker kata arrows.** On the cream sheet the arrows now use the token `KATA_INK.onPaper` in tokens.ts. Arrows are #1d4690 (7.1:1 on paper #f2e3c4) and the step numbers are #3a2618. Before this, the arrows were #9fd3ff (1.25:1) and the numbers were white. The dark board keeps `KATA_INK.onDark`. A test checks that both colours reach at least 4.5:1.
- Merged main (#267, which untracks apps/client/node_modules) into P-MENU2-a and P-MENU2-b with normal merges.

## P-MENU2-b: Tester fixes and polish (2026-10-25)
- **Packed shelves.** A short shelf now shares its row with the next one. Each shelf keeps its own label, and every row but the last is full. With 8 cubbies the case takes 1 page at 844x390 and 932x430 (2 rows × 4) and 3 pages at 667x375 (1 row × 3). The test asserts ≤ 2 pages at 844 and 932.
- **Kata steps on the cream sheet.** Step numbers are `WOOD.ink` (#3a2618, 11.3:1). Arrows are `KATA_INK.onPaper.arrow` (#1d4690, 7.1:1).
- **Polish.** The grid is centred in the frame. Earned stripe cubbies show the short Virtue name; the sheet keeps the full name. The shelf label "Character stripes" is now "Stripes" so it fits over a single cubby without "…".

## P-MENU2-c: Trophy Case unlock moment (2026-10-25)
- **Manager approved the plan.** When a cubby becomes earned, the first Trophy Case view that shows it plays one unlock moment: a paper cover sweeps off the wood card left to right (360 ms, `MOTION.unlockSweep`), then the card pops (`MOTION.pop`) and the existing Seal bell (`sfx.seal()`) rings once for the view. With Reduced motion on, the card just fades in, with the bell.
- **Save field is `trophiesSeen`** (cubby ids), not `seen`, because `profile.seen` already holds the reward-moment snapshot. It follows the `sealsSeen` pattern: `newTrophies()` in packages/sim records an id the first time it is drawn, so a cubby on another page waits for its page.
- **Old saves.** A save without `trophiesSeen` loads as null; the first Trophy Case view marks every already-earned cubby as seen silently, so returning players see no replays. New profiles start with [] so a new student's first earned cubbies play once.
- The "POP" is the card's scale pop (no on-screen word, no new copy). No new art or wording; all drawn in code.
## P-MENU2-d: Fighting Style data (2026-10-25)
- **Two picks only (D2, the Manager's go).** The profile has an optional `loadout` with a starting Form (Stance) and a chosen Virtue. Strikes and Seals stay always on.
- **No loadout = today's play.** New profiles and old saves get `loadout: null`. A pick the student hasn't earned (or an unknown id) is ignored and that slot falls back to today's default. Nothing else in the sim changes.
- **Starting Form.** The chosen Form starts the fight. The other earned Forms follow in their usual order, so the Form button still cycles through all of them.
- **Golden test.** `packages/sim/test/p-menu2-d-golden.test.ts` compares the character setup and three seeded bot runs for 4 fixture students (new profile and old save) against `fixtures/golden/p-menu2-d-default-run.json`, captured from main (7e99af0) before any change. The Manager approved this plan with no Jay go needed, because the golden test protects today's play.
- **Tester follow-ups (merged main 5d56802 normally, no rebase).** The golden test now has a Rooted Form case (the Counter window on each difficulty, plus a seeded room in Rooted Form with `COMBAT.rootedFormBonusTicks`), captured by running `test/golden-capture.ts` on origin/main 5d56802. Changing the Rooted bonus from 2 to 3 makes it fail. `readLoadout` now keeps only ability-style ids (lowercase words joined by hyphens) and drops built-in object names like `toString`, `constructor` and `__proto__`.
## P-MENU2-e: Fighting Style screen (2026-10-25)
- **Manager approved the plan.** Mood A (warm dojo wood). Two slot cards (Stance, Virtue). Under them is a tray of picks for the chosen slot, and a plain-words preview card is on the right (D2, D6: no numbers). Strikes and Seals sit in an "Always with you" row. They are shown there, not picked.
- **Tap to equip (D4).** Tap a slot card, then tap a tray tile. The pick is saved right away to `profile.loadout` and the card pops (no pop with Reduced motion). There is no drag and no "Use this" button.
- **Not-yet picks (D3).** These are Forms or Virtues from content that the student hasn't earned yet. They show as paper tiles with a lantern and "Learn this at the dojo". There is no lock and no count. Tapping one opens the cubby sheet with "Ask Sensei about this one". It never equips anything.
- **Art.** Glyphs and the lantern are drawn in code. No #265 art is imported. All wording is in `content/abilities/fighting-style.json`. Read-aloud waits until after beta (D5).
- **Fit.** Every tap target is at least 44 px tall (tested at the 667, 844 and 932 panel sizes). Slot names wrap to two lines instead of being cut. The hint line only shows when it fits.


## B-POLISH-2: Trophy Case polish (2026-10-25)
- **Manager approved** doing the Tester's 3 polish items as one small PR. Done when: the pop goes 1 → 1.06 → 1, the 667 sheet allows 3 lines (Basic Form 1 shows '15% slower.'), and the Self-Defense cards have even side padding at 844.
- Tokens live in `TROPHY_UI` (ui/tokens.ts): `popPeak` 1.06, `effectLines` 3, `cubbyPadX` 8. The pop is two chained tweens (up, then settle), not a yoyo, so the P-MENU2-c "no endless tweens" check still holds. Reduced motion stays a fade.
- A cubby label that is one long word ("Self-Defense") can't wrap, so its font steps down (to 10 px minimum) until it clears 8 px on each side.
- Manager: mid-fight Form switching after a loadout pick is fine; P-MENU2-e explains it simply on that screen.
- **Extra scope (Manager-approved):** removed the unused `COMBAT.rootedFormBonusTicks`. combat.test.ts and the P-MENU2-d golden capture now read the Rooted bonus from `counterWindow` in content/abilities/abilities.json. The golden output is unchanged; setting counterWindow to 3 makes the golden test fail, as it should.
- **Tester fix (#271 retest):** the 10 px step-down left only ~4 px at 844, so it's gone. A label too wide for the padded width (cubby − 2×8 px) now breaks after its hyphen ("Self-" / "Defense #1"), and cubby labels allow 3 lines at 12 px; the icon shrinks (`cubbyIconSize`, min 20 px) to make room. "Learn this at the dojo" now fits in full. Wording unchanged. Measured text width vs inner width: at least 8.5 px clear each side at 667/844/932.

### B-POLISH-2 — 2nd Tester fix + Manager scope (#272 merged)
- Cubby text width counts the 2 px stroke: `tw = size − 2·cubbyPadX − stroke`. Measured: ≥ 8.0 px clear on each side at 667, 844 and 932.
- Icons stay full size (31 at a 73 cubby, round(size·0.42) everywhere, so one size per row). 3-line labels fit by trimming spacing: line gap −3, top 0, icon→label gap −1, bottom 1. Measured at 844: the tightest label ends 2 px inside the stroke.
- Fighting Style (#272) polish: the hint always shows. Title and body step down a size, then the gaps tighten, so nothing hides. The title wraps to 2 lines (no "…"). Locked tray tiles show the pick's name. An "Always with you" perk with no art gets a code-drawn gold star instead of its first letter. Re-tapping the equipped pick returns the same loadout object, so there's no re-save and no pop (tested).
- Manager calls on #272: show all not-yet Virtues as calm tiles; no +n count; no "Use this" button; wrap the title; the empty locked circle is fine for now.
- Tray tiles use the cubby rules: text width = tile − 2·8 − 2 (stroke), up to 3 lines with a tight line gap, and a hyphenated word breaks after its hyphen. If 3 tiles can't hold the widest tray word ("Beginner's", 67 px) with that padding, the tray shows 2 wider tiles. That happens at 667, where 3 would be 61 px. The smallest measured tray gap is 8.0 px ("Rooted Form" at 667). Trade-off: at 667 the third pick in a tray is not shown (the tray was already capped at 3).
- Tray paging (Manager call: never hide an earned pick). When a tray has more picks than fit, the row gets the Trophy Case's ◀ ▶ arrows: button(), WOOD.switchOff, 15 pt, 44 wide, the tile's height, greyed at the first and last page. The tray pages; it resets to page 1 when the slot changes. Tiles keep the cubby padding (≥ 8 px, stroke counted).
- Geometry at 667: the row is 199 wide. Two tiles of at least 87 px plus two 44 px arrows need 274 px, so a paged tray at 667 shows 1 tile per page between the arrows (95 wide). A tray that fits without arrows still shows 2 tiles. At 844 and 932 a paged tray shows 2 per page. A test pages through 1–12 picks at all three widths and reaches every one.

## P-MENU2-g: Last run "Scroll of the Climb" (2026-10-25)

- Layout follows the #265 Last run mock (layout only; no #265 art). All art is drawn in code: the paper scroll with rolled wood ends, room chips, stat tiles, a house badge for dojo pieces, the sparkle stars.
- Model and layout live in `apps/client/src/ui/lastRun.ts` (no Phaser); words in `content/settings/last-run.json`. No sim changes; the golden test is unchanged.
- Banner in kind words ("Floor cleared!" / "You reached room N of M!" / the rested line). Bests moved from the bottom of the panel into a Bests sheet: the student's own four bests, "New best!" on the ones set this run, no comparisons, streaks or guilt words.
- Stat tiles: Rooms, Perfect, Combo, Time (real seconds); a 5th XP tile (+n) when the content is at least 420 wide (844 and 932). At 667 the XP gain shows only as the fill bar.
- Count-up runs once per run: the run id (`runsPlayed:ticks:perfects:items`) is stored in localStorage `dojo.lastRunCounted` the first time the scroll is drawn, so reopening or switching tabs shows final values. Reduced motion: final values at once (and the run is still marked shown). Chips fade in 60 ms apart, tiles count 400 ms, then the XP bar fills 600 ms Cubic.Out.
- Found strip: every item (rarest first) and every dojo piece is a 44 px tile. An item still in the bag opens its Gear sheet (switches to Gear with it picked); an item no longer in the bag, or a dojo piece, opens a small paper sheet here. When more than fit, one ▶ at the end of the strip turns the page and wraps; page dots sit beside the "Found" label (never "n / m").
- "New for you": the first earned Trophy Case cubby not in `trophiesSeen`, with three twinkling code-drawn stars (they stay still with Reduced motion). Hidden when there is none, and on old saves where `trophiesSeen` is null. Tapping it opens Abilities → Trophy Case, where the unlock moment plays and it is marked seen.
- Short phones (content under 300 tall): 24 px chips, 44 px tiles and 4 px gaps so everything fits at 667×375 and 844×390.
## P-MENU2-f — Gear polish (2026-10-25)
- Worn items stay in the bag grid, marked ✓, instead of being taken out. The bag order is slot, then strongest, then id, and ignores what's worn, so wearing never moves a tile.
- Tiles have no text labels: an icon, a rarity border and a small ↑/↓ badge. That keeps them narrow and works for pre-readers. The name is in the sheet.
- The compare shows arrows and words only. Numbers are behind a Details toggle (D6). Down uses a soft grey, never red.
- The pager row is always reserved, so the grid's y never depends on how many pages there are.
- The sheet spans the whole Gear panel. At 667, a tile in the second row can be partly covered when the sheet opens at the top. Accepted, because the picked tile is still visible and the sheet is about 150 tall.
- Fighting Style tray dots reuse pageDots, the Trophy Case rule: dots only, hidden for one page.

### P-MENU2-f — Manager calls on #273 (2026-10-25)
1. **Worn mark:** keep the gold ✓ on worn tiles (worn items stay in the grid).
2. **Details toggle:** keep it. The compare shows arrows and words, and numbers only appear behind Details (D6).
3. **Tiles:** icon tiles with no item names. The name stays in the sheet.
4. **Rarity word (add-on):** a small rarity word sits under each tile's icon, as in the #265 mock. It is 12 px bold in the rarity colour, with ≥8 px side padding (`cubbyTextW`, `TROPHY_UI`), drawn with `wrapLikeCubby` and capped at 1 line. The words are content `rarityNames`. The widest word among the rarities that can drop (`LOOT.rarityWeights`) sets the minimum tile width, so the grid depends only on panel size and content, never on the bag, a pick, wearing or a filter. There are still at least 3 columns. Resulting layout: 3 columns × 2 rows at 667, 4 × 2 at 844 (was 5) and 5 × 3 at 932 (was 6). The doll column's minimum went from 104 to 102 so 3 tiles of 73 fit at 667. Known gap: "Legendary" is not droppable today but is in the dev seed. At 667 it has only about 3 px of padding, and at 844/932 about 6 px.
5. **Legendary sizing (Manager, 2026-10-25):** leave it as is. Instead, a guard test in p-menu2-f-gear.test.ts fails if any rarity with weight > 0 in `LOOT.rarityWeights` has a word that doesn't fit with ≥8 px padding at 667, 844 or 932. Its failure message says to resize the Gear tiles. I proved it by temporarily giving Legendary weight 1: it failed with that message, and I reverted the change.
6. **2 columns with paging at 667 (Manager, Oct 25):** at 667 the bag uses 2 columns with ◀ ▶ paging so the student figure stays on the doll. 844 and 932 stay at 4 and 5. Every rarity word, Legendary included, now sets the tile width (84 px), with ≥8 px clear each side inside the 2 px border; this replaces the Legendary guard in item 5.
## B-T3: tier 3 Ember Kitchens, Orange belt (2026-10-25)
- **Supper Rush Challenge: 90 s**, text "Clear the room in 90 seconds for a better chest!". Both come from the Researcher's PR #275 (drafts/planning/B-T3-tier3-balance-notes.md), which is **pending Jay, not merged**. Re-check these values if #275 changes. Only the Supper Rush values were taken from that note; it has no other tier 3 numbers. The note also says: if White–Orange testers miss it more than about 1 in 3 tries, raise it to 100 s, and don't go below 80 s.
- **Room sets per tier.** A tier with its own room set (tier 3: the 8 Ember rooms) uses only those rooms, and only at exactly that tier. If the set has no room of the kind asked for, it falls back to a battle room.
- **New sim support:** boss phases (attacks by health share), splitting on defeat (Dough Blob → Doughlings), and dash-only attacks (`counterable: false`: can't be Countered or blocked; the balance bot dashes out of them).
- **Hearth Cook is a floor Guardian** for the keeper statue (`FLOOR_GUARDIANS`).
- **R-BAL-12 band exception (Manager):** Hearth Cook's Challenge time for the trainsMore student is allowed above the top of the band (R-BAL-12: "accept it (Challenge is optional)"). The new enemies are in the band test.
- **Rolling pin lane** uses a round danger area for now (Manager); the real lane shape is a follow-up.
- **Art (Manager):** imported tower-t3, the Orange enemies and the three Hearth Cook rigs, plus Ladle Lobber and Dough Blob from #241. The Doughling uses the approved stand-in. No badges-trophies-a3* art.
- **Client:** the Hearth Cook rig follows its phase (p1 ≥ 0.66 health, p2 ≥ 0.33, else p3, from the phase data). It swaps only between attacks, because the next rig may not have the current attack's art (this crashed in screenshots before the fix). Art without a defeat animation fades out over 600 ms (visual only).

- Hearth Cook tuning (#279) deferred to B-T3-TUNE; 575/20 failed R-BAL-12 at belts 4–10 (Manager, Oct 25).
## R-STANCE-a — Forms renamed to Stances (2026-10-25)
- **Manager go (Oct 25):** R-STANCE-a is a rename only, as a beta placeholder (drafts/planning/R-STANCE-stances-and-kata-rewards.md §1). No new stances, no Fighting stance, no kata powers.
- Form/form became Stance/stance everywhere: content (`stances`, ids `rooted-stance` and `flowing-stance`, the kata `stance` field), sim (`StanceDef`, `activeStance`, `stanceSwitchTicks`, the `stance` action), client UI (the HUD button says STANCE) and the sprite tags in approved.json and assets/art/player-a/b.json. Kata names such as "Basic Form 1" keep "Form". No old aliases are kept.
- **Save migration (idempotent):** `migrateLoadout` in profile.ts runs on every load. If a save has `loadout.form` and no `stance`, the value moves to `stance`; if it has both, `stance` wins; `form` is always dropped. Old ids (`rooted-form`, `flowing-form`) map to the new ones, so an old save keeps its pick. Running it again changes nothing.
- A test fails if any content string or game-code string says "Form"/"FORM" outside a kata name.
- The golden run is the same as before apart from the renamed ids.
- Button labels are now at least 12 px (the STANCE and VIRTUE labels were 9 and 11 px), and the stance name under the button is 12 px.
- content/dojo/decorations.json still says "form" in lowercase where it means a kata; left as is.

### B-T3-TUNE — Manager calls (2026-10-25)
1. **Phase thresholds:** keep 0.66 / 0.33 (bestiary-plan.md: "Each phase starts at a health mark (100%, 66%, 33%)"). No spec says 50%/20%.
2. **Challenge timer:** stays tick-based, so the timer and the whole game slow together on very slow frames. `MAX_TICKS_PER_FRAME` goes from 5 to 10 (GameScene.ts), so up to 500 ms of game time (about 568 ms real) runs per frame before anything is dropped. It still stops a burst of catch-up after a long pause.
3. **Challenge words in content:** each challenge room has `inTimeText` and `outOfTimeText` next to its prompt. Supper Rush: "In time!" and "Time's up! The soup cooled, but you still earned a chest." (true: a missed challenge chest still drops `loot.chests.challenge.items` = 2). Gauntlet and Shield Wall keep "In time!" / "Out of time". The room-clear line puts a missed time on its own line, wrapped to the screen width.
4. **Hearth Cook 549/17 (Researcher #280):** White-belt base maxHealth 543 → 549 and power 16 → 17; nothing else changed. R-BAL-12 stays green (belt 3–10: Challenge hits to beat 76–80, knock-out ≥ 5).
5. **Timer label (#282 review, Oct 25):** when time runs out the timer shows only the short `outOfTimeShort` word ("Time's up!" in Supper Rush; "Out of time" elsewhere), on one line at the timer's normal size. The full sentence stays on the room-clear line, so the timer no longer wraps over the door labels at 667.
- **B-T3-TUNE door labels vs timer (#282 Tester, Oct 25):** door labels now stop at screen y 72 (`DOOR_LABEL_TOP_PX`) instead of 56. This keeps them at least 8 px under the Challenge timer (top 36, bottom ~64) for any camera position and width. The timer itself doesn't move.

### B-T3-TUNE-2a+2c — Hearth Cook pot lid, patterns, phase pause (2026-10-25)
- **Manager go (Oct 25):** rows 2a and 2c of drafts/planning/B-T3-TUNE-2-boss-levers.md.
- **Pot lid (2a):** new enemy flag `lidWhileHelpers` (on for the Hearth Cook). While any called helper (a Spark Sprite) is still up, player hits on it do 0 damage and send a `clang` event instead of a damage number.
- **Patterns:** P1 bonk, pin. P2 bonk, rush (sparks), pin. P3 rush, pin, bonk, pin. Wind-ups unchanged (pin 26, bonk 20). A pattern may name an attack twice, so the boss keeps its place in the pattern (`phaseStep`); a new phase starts its pattern from the top (after any wind-up in progress).
- **Phase pause (2c):** at 66% and 33% the game holds still for about 1 real second (`PHASE_HOLD_TICKS` = `realSecondsToTicks(1)`), the same way the guided-Counter hold does: nothing moves, nothing is hurt, the Challenge timer stops. Once per threshold per fight; a reset fight starts over.
- **Placeholder look until Jay OKs art:** a code-drawn grey lid at the end of the boss bar and a grey wash over the bar while the lid is up; a short grey tint on a clang (reuses the clank sound); at the phase pause a "ROAR!" word, an orange glow and the phase's `senseiLine`. Reduced motion keeps the lid marker and drops the glow and the tint. No new art or sound files.
- **Art gaps:** the phase rigs don't draw every attack in the new patterns (P1 pin, P2 pin, P3 bonk). The client stands in with another wind-up the rig has; the warning shape is code-drawn. Listed in b-t3-art.test.ts until real art comes.

### R-STANCE-d1 — The four real stances and their numbers (2026-10-25)
- **Manager go (Oct 25):** R-STANCE-d is split. d1 covers the stances and their numbers (drafts/planning/R-STANCE-c-stance-numbers.md, #290). d2 covers sign-off unlocks.
- Content stances: Beginner's Stance (unchanged), Cat (+1 counter window, dash cooldown −25%, takes 15% more through a block), Front (+8% power, −10% move speed), Fighting (blocks 15% more, Focus gain ×1.2, dash distance ×0.8), Horse (+10% power after 10 still ticks, −20% move speed).
- **Manager calls:**
  1. Horse is +10%, final.
  2. Old `rooted-*` / `flowing-*` saves go to Ready (stance null). The migration stays idempotent. `normalizeLoadout` drops any stance that isn't unlocked.
  3. No Front push and no strikePush field.
  4. The picker and the `unlockedStances` logic stay as they are (Ready plus the newest 3); only the ids changed.
  5. Horse uses the approved stance_rooted idle (approved.json `rooted-form` → `horse-stance`). Cat, Front and Fighting use Ready's idle. No new art.
  6. Stance text is the #288 one-liners from drafts/content/katas/stances.json. No story text was written.
- New StanceDef fields: dashCooldownScale, dashScale (defaults to 1), blockCut, focusGain, stillPower and rootTicks. The content check fails if powerScale or stillPower is outside 0 to 0.12, or if guardScale is below 0.
- **Builder choices (not in the spec):** Cat's dash cooldown is floor(30 × 0.75) = 22 ticks, matching the 22 in the spec. For Horse, guarding and standing still both count as still; walking or dashing resets the count. Stance power adds to gear powerScale.
- Kata to stance order is positional (Basic Form 1 → Cat, Basic Form 2 → Front, then Fighting, Horse) until d2.
- The golden run was re-captured. Only the stance ids and the "rooted" case changed: Cat's +1 window replaces Rooted's +3.
- **Manager confirmations (#293 review, Oct 25):**
  - Horse counts guarding as standing still.
  - Stance power stacks with gear power.
  - Cat's dash cooldown is 22 ticks.
  - "Beginner's Stance" stays until Jay decides.
  - The in-game one-liners (what each stance does) come in a follow-up.

## R-STANCE-d1: old Form saves with no virtue keep their loadout (Oct 25, 2026)
- Manager's call: a save with `loadout.form` and no virtue keeps its migrated stance, and the virtue stays empty (the default). The loadout is not nulled and the stance is not reset.
- Before: `{ form: 'rooted-form' }` (or flowing-form, rooted-stance, flowing-stance) migrated to `{ stance: null, virtue: null }`, which `readLoadout` then turned into `loadout: null`. A fight played the same (Ready first, today's virtue), but the saved loadout was gone.
- Now: `readLoadout` keeps `{ stance: null, virtue: null }` for an old Form save or an explicit `stance: null`, and `normalizeLoadout` no longer nulls a loadout whose stance isn't unlocked. Rooted and Flowing still map to Ready. Junk loadouts still load as null.
- Test: packages/sim/test/r-stance-d1-stances.test.ts ("old Form save with no virtue").
### B-MASHER — Shield bounce Focus, mash guard, kid bot (2026-10-25)
- **Manager go (Oct 25):** drafts/planning/B-MASHER-plan.md (#291), approved calls below. Turning it on for everyone is the Manager's routine tuning call.
1. **Mash guard:** a counterable enemy attack that lands while the player is mid-swing (basic-attack `attackCooldown` > 0, the 12-tick swing) counts as a Block. Dash-only attacks (`counterable: false`) still hit.
2. **It is a normal Block:** half damage, gear blockCut and reflect apply, combo and chain kept, same block event. A timed Counter stays strictly better (no damage, a stagger, more Focus).
3. **Shield bounce Focus:** +6 Focus (`COMBAT.focus.perShieldBounce`, capped at max) for basic and ripple shield bounces. The Hearth Cook pot-lid clang gives none.
4. **Glow:** a code-drawn soft gold ring for 0.4 s on a bounce. With `dojo.reducedMotion` 'on', a steady 0.4 s tint and no pulse.
5. **Kid bot:** masher plus an independent 12% roll each tick to press Counter or Strike (50/50) at a random living enemy (seeded rng). The 200-run gate (belts 1–10 × 20 seeds; room-1 KOs ≤ 20, wins ≥ 35%) runs only with BALANCE; a 3-seed kid case runs in CI.
- **Tests:** older tests that assumed a full Hit or 0 Focus now call `holdSwing` (test/hold-swing.ts) or expect the new values. The golden run was recaptured: only run outcomes changed (blocks, health, perfects), setup identical.
- **Manager calls on #295 (Oct 25):** (1) the b-t3-tune-2 boss-levers "with pauses" floor drops from 15 s to 14 s; (2) the drop in smart-bot damage taken is accepted for now; (3) the golden re-capture is OK.

### B-MASHER-2 — Mash guard fades after 3 Perfect Counters (2026-10-25)
- **Manager go (Oct 25):** E3 from drafts/planning/B-MASHER-2-mash-guard-tune.md (#296).
- Mash guard works until the room has `COMBAT.counter.mashGuardPerfects` (3) Perfect Counters, then is off for the rest of that room; every new room starts it again. The sim sends `mashGuardOff` at the 3rd.
- The first time in a run, Sensei says the line from content/settings/mash-guard.json (final wording from the Content Designer: "Three perfect counters! Your timing can fly on its own now.") with a gold ring that grows and fades around the player. With `dojo.reducedMotion` 'on': the same line, no fade-in, and a steady gold halo for 1.2 s. Text 20–26 px, padding 16/8 px.
- The golden run was re-captured again (outcomes only).
- **Manager call on B-MASHER-2 (Oct 25):** the 16–18% drop in smart-bot damage taken (vs 911ce19: −17.8% typical, −15.7% trainsMore, −17.1% playsOnly) is accepted for the beta. Smart bots still win 200/200 and the bands pass 293/293.
- **Mash guard wording (Content Designer, Oct 25):** "Three perfect counters! Your timing can fly on its own now." (the Sensei box adds "Sensei:").
- **Manager call (Oct 25): the once-per-run "Sensei steps back" line stays seen after a reload.** It's saved with the run (`RunState.mashGuardSeen`, saved as soon as the line shows); runs saved before this load as not seen.
- **Manager call (Oct 25): in co-op, Perfect Counters and Mash guard are per player.** `PlayerState.perfects` counts each player's Perfect Counters in the room; `mashGuardOn(p)` and `mashGuardOff` use it. `world.progress.perfects` still counts the room total for grades.
- **QA on #295 (layout only):** the stepped-back banner keeps off every player's sprite (its usual spot, then the top edge, then the bottom; clear of the buttons and doors when it can be, and of the players always, re-checked while it holds). Its two lines are balanced, so no word sits alone (20 px at 667, 26 px wider).
- **Manager call (Oct 25): at 667 the stepped-back banner may cover the CHALLENGE door label** (the only spot there clear of the player and the buttons). Accepted as is.
- **Manager call (Oct 25): in co-op the "Sensei steps back" line shows once per player.** `RunState.mashGuardSeen` is now the list of player ids who have seen it this run, saved with the run (a reload doesn't show it again to anyone who saw it).
### B-T3-NUDGE follow-up: phase-pause words keep off the player (2026-10-25)
- **ROAR!** starts 8 px under Sensei's banner (screen space). If it would cover the player's sprite, it moves above the player's head; if that would push it within 8 px of the banner, it goes 8 px below the player's feet instead.
- **"Help me!"** (wording unchanged) is the enemy's line, so it sits over the calling enemy's head, not in the centre, so it can't read as the student speaking. It stays at least 8 px under the banner, clear of ROAR!, and gets the same keep-off-the-player move.
- Shots (`b-t3-tune-2-shots/v4`, reduced motion on/off at 667/844/932): player overlap 0 for both words; "Help me!" centred on the Hearth Cook. Placement makes the speaker clear, so no new wording is needed.
- **Name labels too:** "Help me!" also keeps 8 px off every enemy name label (the boss's name + bar pair, named monsters' plates and tags). It nudges up first (stays over the caller), then down; never within 8 px of the banner. v5 shots: 0 overlap with player, banner, labels and ROAR!.

### B-CF-BUILD — npm only, so Cloudflare builds again (2026-10-25)
- Cloudflare Workers Builds chooses the installer from the lockfile. A near-empty `pnpm-lock.yaml` (added with B-BELT, #246) made it install with pnpm, which installed nothing, so `tsc` was missing and every build since 3022b7b failed.
- Removed `pnpm-lock.yaml`; root `package.json` now sets `"packageManager": "npm@10.9.2"` (the npm Cloudflare's build image ships; the box has 10.9.9, so we pin Cloudflare's). A test (`b-cf-build.test.ts`) fails if `pnpm-lock.yaml` or `yarn.lock` shows up at the root. No dashboard or account changes.
## P-MENU2-i: menu2 art in Trophies, Gear and Last run (2026-10-25)
- Jay OK'd the #265 art; the Manager gave the go. Only Trophies, Gear and Last run use it.
- My Style's art (slot-card, tray-tile, tray-equipped-badge, switch, glyph) is held, not imported. A test checks no quoted My Style frame names are used.
- The @2x files are packed untrimmed ("ui" source type) and drawn at 0.5. Every art draw falls back to the code-drawn version when a frame, page or pack is missing, so no code paths were deleted.
- Legendary uses the Epic art. Stat-tile words switch to dark ink on the paper tile; the "Everyday" word on the common bag tile uses #6b5a48 so it can be read on paper.
- The lantern shows on the next cubby only (the code lantern stays in the fallback).

## P-MENU2-i: Manager's calls on #286 (2026-10-25)
1. The shared #265 pieces join this PR: panel frame, title plaque, and the wood (honey) buttons for the tab bar, Bests, Again, Close and the page arrows, on Trophies, Gear and Last run. The Trophies/My Style switch and all My Style art stay code-drawn. Fallbacks, 44+ taps, 12+ px text and 8+ px padding are kept.
2. Today's layout stays; no layout changes.
3. These stay as they are: Legendary borrows Epic, the code-drawn circle on kata cubbies, the lantern on the next cubby only.
4. Dark ink on the stat tiles and #6b5a48 for "Everyday" are approved.
- How: the panel frame is drawn at 0.25 so its rail fits the code frame's margin; Gear and the Trophy Case keep their dark well over its paper centre so their light words still read. The page arrows use the honey button with the ◀ ▶ label (the art has no page-arrow sprite). Unpicked tabs are the honey button darkened. Labels on honey are #462a16.

## P-MENU2-i: QA fixes on #286 (2026-10-25)
- Gear tiles: the bag-tile art is drawn at one uniform scale (fit to the tile width). When that is too tall, the top and bottom halves are cropped and butted together, cutting out the plain middle. Nothing is stretched (`menu2Fit`).
- Contrast is at least 4.5:1, without changing the art:
  - Rarity words on paper use darker inks: Special #245a24, Rare #174a7d, Epic #5e2696, Legendary #8a4a12, Everyday #6b5a48.
  - Earned cubby names keep cream text with a 4 px #3a2618 outline (13.3:1).
  - The XP number is #245a80 and "New for you" is #8a4a12.
- 3-slice art (XP rail, shelf plank, belt cord) is now drawn exactly at the height asked. It was drawn about twice as tall, which put the XP rail under the Found dots and "New for you".
- The XP rail is 1 px taller than the bar on each side.
- Stat labels sit 8 px inside the painted wood rim (bottom and sides). On 44-tall tiles the rim is drawn at k 0.25 and the number is 14 px, so it clears the label.
- menu2-0.webp is saved as lossy WebP at quality 90, with alpha kept exact (`webpQuality` in approved.json). It went from 838 KB to 268 KB, with RGB PSNR 35 dB.
- QA round 2: the XP rail is drawn thinner where space is tight. Its bottom stays at least 8 px above Found, the dots and "New for you" (7 px tall at 667/844, 13 px at 932). The Legendary rarity ink is #5a2e08 (6.69:1 on its tile; #8a4a12 measured 4.05).

## C-RENAME-3-code — "Great Counter" in code (2026-10-25)
- Jay picked "Great Counter" to replace "Perfect Counter" in kid-visible text. Data/content was renamed in #307; this PR renames the code strings (lesson name, `GREAT x` chain, `GREAT!` pop word, Last run "N Great") and the world.ts comment.
- Internal keys (`perfectCounter` event, `mostPerfects`, `healOnPerfect`, `firstPerfectUnaided`, `lesson-perfect`) stay as-is so saves and content keys don't break.
## P-MENU2-SPACE: Training Board fits short landscape phones (2026-10-25)
- Jay's iPhone Safari landscape leaves about 290–320 pt of height. The board now lays out from the real viewport height instead of assuming 375.
- **Left column:** under 369 pt tall (the full column with the Path card at its smallest), it goes compact: 8 pt edges, the "Level N · cap" line moves beside the avatar, ENTER is 44 tall. If the Path card still has less than its full-card height, it becomes one row (label and step name). (Round 2: it is never left out; see below.)
- **Panel:** each tab gets at least the height it has at 667x375 (277 pt for Last run, My Style and the Gate; Gear and the Trophy Case already fit). When the panel is shorter, the contents scroll inside it: masked to the frame, a thin wood thumb on the right, drag or wheel. A drag of more than 8 pt cancels the button it started on. Buttons scrolled out of view are switched off. Sheets don't scroll. Scroll position is kept while you stay on the tab.
- We chose scrolling over shrinking: text stays at 12+ px and taps at 44+ pt. A 39 pt scroll at 667x320 is less of a change than restacking every tab.
- **Stat tiles:** 52/64 tall (was 44/56), so the number and its label have 12–13 px of ink between them (was 4.5–6). The icon keeps 8 pt from the final number: the number slides right if the tile has room, otherwise the icon is left out (at 932 the clock is left out next to "14:46"; the gem sits 8 pt from "+180").
- My Style slot name starts under the label's real line height (it overlapped by 1 px).
- **Round 2 (after the Tester's fail, Manager's calls):**
  - A short scroll inside the panel is OK. Leaving the clock icon out at 932 is OK.
  - Taps are clipped to the visible window. Each button's hit area is cut to the part you can see, so a touch outside the window never fires. Proof: `edgetap.mjs` touches every cut button 2 pt outside the window (no events) and 3 pt inside its visible part (it presses).
  - The Path card always shows. On short screens it is at least a one-line row (label and step name), including at 800x290. The left column gives it the space first.
  - The scroll cue is a soft dark fade at each edge with more content, plus a small gold chevron on a dark pill. The thumb is 6 pt on a faint track. All drawn in code.
  - A tab scrolls only when its content really overflows. The empty Last run, Gear and the Trophy Case don't scroll. The Gate's minimum height is worked out from its locks, its 3-line labels and its cards, not a fixed 277.
  - Gate labels get 3 lines ("David / and / Goliath" in a slot about 50 pt wide), so the label shows in full and the cards sit right under it.

## B-T3-TUNE-2b — Hearth Cook #299 art in place of the stand-ins (2026-10-25)
- Jay OK'd the #299 art. Only that art is imported: P1 pin, P2 pin and P3 bonk sheets, the lid overlays for P2/P3, and the boss-bar lid icon (`hearth-cook-lid-icon`, from `icon-lid-24@2x.png`).
- The new sheets and lid overlays merge into each phase rig (`mergeAnimations`), so a phase is still one LayeredSprite. The lid is a layer: hidden by default and shown while `lidWhileHelpers && lidUp(world)`. The art leaves the lid out in some facings (behind the body, e.g. N/NE, and E on the P3 bonk, where it sits edge-on at the hip); that is by design.
- The borrowed wind-up stand-in in `enemyAnim` (B-T3-TUNE-2a) is removed: every phase now draws its own attacks.
- Telegraph tint unchanged (Manager's call): every wind-up keeps `TELEGRAPH_TINT` #ff3b30. The bonk reads red; the pin keeps the same tint.
- Boss bar: the grey wash stays; the code-drawn lid is replaced by the icon at 24 px on its dark pill. The code lid stays only as a fallback if the icon pack is missing.
- Timing: windup_pin is 13 frames at 10 fps = 26 ticks and windup_bonk 10 frames = 20 ticks, matching the sim's telegraphTicks. The wind-up frame still follows the sim clock (elapsed / windupTotal). A test checks frames, fps and telegraphTicks against the content.
## A-LEGENDARY-wire: Legendary gets its own frame (2026-10-25)
- Jay OK'd the golden-orange Legendary frame (#304, incoming-art/legendary-frame). It replaces the Epic stand-in everywhere Legendary gear is framed: Gear bag tiles, Gear doll rings (normal, glow, pressed) and Last run found tiles. `artRarity('legendary')` is now 'legendary'.
- Imported through tools/art-import into the existing menu2 pack (one page, 72 frames). The ui loader gained `mergeSprites` so a second sheet in the menu2 format adds to the same entry; a name in two sheets stops the import. The sheet's `slice` is read as nineSlice.
- Only six frames came in: the three rings, `bag-tile-legendary-9slice`, `bag-tile-legendary-crest` and `found-tile-legendary`.
- **Bag tile = 9-slice + crest**, not the ready-made 84x100 tile: tile boxes vary by screen, and the 9-slice keeps the gold corners and stars true-size where menu2Fit would crop or scale them. The crest (amber gem) is laid on the top rail, unstretched. While picked, the Selected art still wins (same as every rarity). Pressed darkens the frame with a tint (there is no Legendary pressed tile).
- **Shine left out.** The 6-frame shine is optional extra art; Epic has none. It can follow as its own item (skipped under Reduced motion).
- **Contrast (round 1):** the gold rim and corner stars are thicker than the other frames and the word "Legendary" sat on them (lowest pixel 2.11:1). The word is lifted 4 px on Legendary tiles only. Ink #5a2e08 under the glyphs now measures median 9.28:1, 5th percentile 8.89:1, lowest pixel 4.52:1 (average background #f2e0be: 8.85:1), the same at 667x375, 667x320, 844x390 and 932x430. The Epic stand-in measured median 6.54:1, lowest 3.43:1.
- **Round 2 (Tester fail on word clearance; Manager's call):**
  - The word "Legendary" clears the gold rim by at least 8 CSS px below (descenders included) and at both sides, on Legendary tiles only. The word sits LEGEND_CLEAR (8) above where the rim begins (LEGEND_RIM.bottom 11 px in); the icon gives up the height (font stays 12 px). Tiles get a minimum width of word + 2 × (5 px rim + 8 px clear) while the Legendary art is loaded; at the four test sizes the tiles were already that wide, so the grid did not change.
  - Measured at DPR 2 from the pixels (glyph pixels vs the first rim pixel): below 9.5, left 9.5, right 9.0 CSS px at 667x375, 667x320, 844x390 and 932x430, Reduced motion on and off. Contrast of #5a2e08 under the glyphs: median 9.27:1, 5th percentile 9.10:1, lowest pixel 8.96:1.
  - Manager's call: a picked Legendary keeps its orange frame and crest; the selected highlight is drawn on top (a honey 3 px ring just outside the tile and a cream 2 px ring just inside the gold rim) instead of switching to bag-tile-selected. The ring halo is unchanged.
## R-STANCE-d2 — stances unlock from teacher sign-offs (2026-10-25)
- Manager's calls: (a) each stance (Cat, Front, Fighting, Horse) needs its own real teacher sign-off, at any belt; no automatic grant and no legacy grant. (b) Stance sign-offs stay out of Gate progress and the Power Rating Sign-offs score. (c) The picker shows all 4 stances plus Ready. (d) Katas unlock nothing for the beta. (e) Horse is a white-belt stance like the others. (f) Placeholder DojoForge ids live in content/ and fixtures/, never in code.
- The game still only reads the DojoForge feed. Stance sign-offs come in a new optional list, `stanceSignOffs` (`id, signedOff, signedOffOn, signedOffBy`), matched to `StanceDef.signOffId` in abilities.json. Placeholder ids: `PLACEHOLDER-dojoforge-stance-cat`, `-front`, `-fighting`, `-horse`. Ready has none. The content check fails on a missing or duplicate id; the feed fails on a duplicate entry.
- They are kept in `TrainingState.stances`, not in `requirements` or `abilities`, so the Gate, the Power Rating, catch-up items, the legacy grant and the trophy case never see them.
- Kata files now say `"stance": null`; a kata sign-off reads "Kata (its reward arrives in a later update)".
- A new stance sign-off plays the normal sign-off moment ("Sensei Jay signed off Front Stance!", "New Stance: Front Stance") once; the saved snapshot remembers stance ids. A stance sign-off adds no stats, so it shows no "You got stronger" line (signOffGain skips it).
- Saves: a picked stance that is not signed off loads as Ready and keeps the Virtue (normalizeLoadout); running it again changes nothing.
- Fixtures were given stance sign-offs that match what their katas used to grant, so play is unchanged: 2 white = Cat; 3 yellow = Cat, Front; 4 green = Front, Fighting, Horse (Cat locked); 1 and 5 none. The golden run was re-captured only to add the new `signOffId` field; every setup and run is otherwise identical (checked by stripping the field).
- Fixture 2 now has 4 fresh sign-offs on first visit, so the M7-P4 cascade groups them into one card (it was 3 single cards). Tests updated to say so.
- Manager's call (after review): keep the grouped sign-offs card for fixture 2's first visit; fixture 2 keeps its Cat Stance sign-off.

## R-STANCE-g — Beginner's Stance is plain standing; Ready becomes Open Leg with its own sign-off (2026-10-26)
Jay's call: Ready is the open leg stance; a new default Beginner's Stance is plain standing with no bonus; new players start in Beginner; old saves in Ready stay in Ready. The Manager's answers (Q1–Q7):
- **Q1 Sign-off:** Open Leg (Ready) needs a teacher sign-off, placeholder id `PLACEHOLDER-dojoforge-stance-ready`. Existing players keep it without one (grandfathered).
- **Q2 Numbers:** Open Leg takes the old Beginner numbers unchanged; the new Beginner is all 0. **DECIDE (flag):** today's beginners-stance numbers were already all 0 (counterWindow, attackSpeed, moveSpeed, guardScale, powerScale 0; dashCooldownScale, blockCut, focusGain, stillPower, rootTicks default 0; dashScale default 1, the neutral multiplier). So Open Leg and Beginner play exactly the same. No numbers were invented; Open Leg needs its own numbers from the Researcher or Jay if it should differ.
- **Q3 Ids:** Beginner keeps `beginners-stance`; Open Leg is `ready-stance` (matches #303). Display name "Open Leg Stance" (Jay's C-RENAME-2, recorded in #303).
- **Q4 Art:** plain idle stand-in (no stance-tagged animation yet).
- **Q5 Migration (b):** a save from before R-STANCE-g that has played a run, or has any Stance pick (d1 already moved Rooted/Flowing to null, which then meant Ready), gets `grandfatheredStances: ['ready-stance']`; if its pick was the old default (null or the old `beginners-stance`) it now starts in Open Leg. A real pick (e.g. Cat) is kept. New profiles carry `stanceMigrated: true`, so the check runs once per save, re-running changes nothing, and it never makes a new player Ready. An old save with a retired pick (Rooted or Flowing, e.g. `rooted-stance`) lands in Open Leg: the save reader turns it into the old default (null), and the migration moves that to Open Leg (Manager confirmed, R-STANCE-READY-NUM; the earlier wording here said Beginner's). After the migration, a pick that isn't signed off falls back to Beginner (null).
- **Q6 Lines:** Open Leg's abilities text is "The open leg stance." and its Fighting Style line stays "Steady and even. Good at everything." **Manager change:** the Beginner placeholder line was dropped; the main picks from merged #312 (drafts/content/katas/stance-lines-g.json) are copied into content/, not code: Beginner line `lines.beginners-stance` (and its abilities text), locked Open Leg line `notYetLines.ready-stance`, and the welcome line `welcomeStance` in content/abilities/fighting-style.json. Note: #303's draft had a different Open Leg gameLine ("Steady and even, ready for anything."); the Manager's call keeps the old line.
- **Q7 Order:** Open Leg is stances[1], right after Beginner.
- Fixtures: Open Leg is signed in 3 (yellow) and 4 (green), unsigned in 1, 2 and 5.
- The welcome card now stacks the preview below the (two-line) welcome line so they don't overlap.
- Golden run re-captured on purpose: Open Leg joins the yellow and green stance lists, Beginner's text is the #312 line, and the Cat case index moves 1 → 2. Every run result is the same.
- Base: branched from bot-code/R-STANCE-d2 (#311 was not yet on main).

- 2026-10-26 (R-STANCE-g): Manager call: Ready uses #303's approved line "Steady and even, ready for anything." Ready stays at zero numbers until the Researcher proposes a bonus (follow-up).

## R-STANCE-READY-NUM — Open Leg Stance numbers (2026-10-26)
- Manager spec, mapped exactly as #314's table: `ready-stance` gets `powerScale: 0.03` (power +3%), `dashCooldownScale: -0.1` (Dash recharge 30 → 27 ticks), `blockCut: 0.05` (blocks let max(0.1, 0.5 − 0.05) = 45% through, per `abilities.ts`), `focusGain: 0.08` (Focus +8%). `counterWindow` stays 0 (the smallest step, 1 tick, would equal Cat). No standing bonus, no downside. Each bonus is weaker than the matching specialist (#314). Beginner's Stance stays the default and all 0.
- 2026-10-26: Manager confirmed all 4 bonuses with no downside.
- Cap: +3% plus the kata max of +4% (#302) = +7%, under the +12% cap.
- Sims: new BALANCE-gated report `packages/sim/test/balance/ready-stance.test.ts` plays smart, kid and masher with each stance. The bot now also counts damage dealt (`dealt`) and enemies defeated (`kos`) per room. The existing balance report passes no stance, so it does not move. It uses the B-MASHER-c kid gate setup (belts 1-10 x 20 seeds, typical student stats per belt, belt tier, novice, standard; Mash guard and +6 Focus per shield bounce on as in play). A first version ran a bare 100 HP / 10 power character with no belt or tier, so the kid and masher lost room 1 every run; that was the report's setup, not the gate. Its "before" kid row (113/200, room-1 KOs 0/200) matches the gate on main (5254097), R-STANCE-g and this branch. The 137/200 in progress.md is from B-MASHER; B-MASHER-2 lowered it to 113 on purpose. Numbers are in the PR.
- Golden re-captured on purpose: Open Leg's numbers show in the yellow and green stance lists, and each room records the new `dealt`/`kos`. Players start in Beginner's Stance, so every run plays the same.

## Q-PREM-F2 — Settings gets a Done button (2026-10-26)
- QA (Q-PREMIUM F2) found no visible way out of Settings; only a tap on the dim background closed it. The Manager approved a corner button labelled "Done".
- Green `roundButton` (Scroll's Close colour), 96×44 in the top-right corner, 12 px from the edges, 16 px text. It calls the same `close()` as the background tap. The background tap still closes, too.
- It sits above the cards (cards start at 10% height + 44 px), so nothing else moved at 667×320.

## Q-PREM-F4 — Clear the screen on the loss (2026-10-26)
- QA saw the boss name tag, the boss bar, the fight buttons and the joystick over "Ouch! The run is over." The Manager approved hiding them on playerDown.
- On `playerDown` GameScene sets `downed`, calls `buttons.disable()` and `controls.disable()`, hides the boss tag and lid icon, and skips the boss bar in drawHud.
- `ActionButtons.disable()` / `TouchControls.disable()` hide every part and ignore later touches (`onDown` returns early, `contains()` is false), so taps after the loss do nothing. The scene restarts for the next run, which builds fresh controls.
- Try again is untouched (that is Q-PREM-F5).
- Follow-up: popups (`floatText`, `popWord`) are tracked in a set and dropped on playerDown; both return early once down. The counter chain uses the same `fightOver` rule as the combo.

- Q-PREM-F4 (QA fix): on playerDown, the Sensei bubble is destroyed and senseiSay does nothing for the rest of that run, so no bubble sits over "Ouch! The run is over." The scene restart resets `downed`, so the bubble comes back on the next run.
## Q-PREM-F5 — The run-over card has only Back home (2026-10-26)
- The Manager approved removing Try again from the lost-run card. `runOverCard` no longer takes `onRetry`; GameScene's retry callback (fade out, then Dojo if play time is up, else a new Tower run) and its comment are gone, along with the now-unused `startTowerRun` import.
- Back home is centred, same width and colours (#fff6e0 on #4a4a55, 8.12:1). Its height is `max(44, min(52, 13% of height))`, so it is 44 px at 667x320 (was 42). The card's wording and the Back home path are unchanged. No tests covered retry.
## Q-PREM-F1 — First-tap bow and arrival tap-through (2026-10-26)
- Cause of the tap-through, proven on main (8d83a95) before any change: the last arrival card ("Tap to continue" on the celebration, when nothing comes after it) closes on pointer-up and turns the dojo to play in the same moment. A second press from the same gesture (a phone's copy-of-a-tap mouse event, or a quick double tap) then lands in play and walks the hero (main: 6/6 echo taps moved the hero at 667, 844 and 932, Reduced motion on and off; docs/shots/q-prem-f1/baseline-c-main.txt).
- Fix: when the arrival steps end, DojoScene resets the touch controls and ignores new presses for `ARRIVAL_QUIET_MS` = 450 ms. After that, taps walk as usual (each run has a control tap that still moves the hero). bow.ts and Celebrations.ts are unchanged.
- Bow (a) and pulse (b): on main the touch script could not make a single tap miss (centre, edges ±45-50 px, 6-20 px drift, tap as soon as it shows, second finger held down), and every top-bar tap pulsed Bow with no menu opening. So bow.ts was not changed; the script stays as the regression check. If the Tester still sees misses on a real phone, we need a device repro (which phone, where the finger landed).
- The floor case was tested on this profile's first Tower floor, which is the tutorial floor ("Bow at the door to show respect."). It uses the same `bowPrompt()` as "Bow to begin the floor".

## Q-PREM-COLOR — one shared darker green (2026-10-26)
- `GREEN = 0x277a56` in ui/tokens.ts replaces the faint `0x3aa57a` in all 26 uses (8 files), including fills with no text (chore circle, Street Smarts worker colour) and the dev TestingPanel, so there is one green.
- Why: #3aa57a behind white text was 3.07:1 (2.85:1 behind cream). #277a56 is 5.24:1 behind white and 4.87:1 behind cream; #2e8a61 was too light (4.26:1).
- Guard: packages/sim/test/q-prem-color-green.test.ts fails if #3aa57a comes back anywhere in apps/client/src.
## Q-PREM-F6 — Again! pinned to the Last run panel (2026-10-26)
- Again! is pinned to the bottom of the visible panel (`pinnedAgain` in ui/lastRun.ts); when the contents scroll, the scroll window ends S1 above it (footer = edge 16 + 44 + S1), so nothing scrolls under it.
- Why: at 667x320 the panel inside (238) is below the Last run minimum (277), so Again! sat in the scrolled-off part and was clipped.

## Q-PREM-F8 — 12 px clear above Again! (2026-10-26)
- New `AGAIN_CLEAR = S2 + S1` (12) in ui/lastRun.ts replaces S1 (4) in two places: the scroll window's bottom (pinnedAgain footer = 16 + 44 + 12) and the gap under New for you when the panel doesn't scroll.
- When New for you (min 44) can't keep 12 px at a size, the stat tiles give up the shortfall (never under 44). At 667x375 the tiles go 52 → 47; other sizes are unchanged. Chosen over raising the minimum height, which would make 667x375 scroll.
- Why: at 667x320 a 4 px strip of New for you sat just above Again!, so a tap that landed a little high opened Abilities.
- Follow-up: action-button faces (DASH, COUNTER, STRIKE, VIRTUE) were all filled at 0.9 alpha, so the floor tinted through (DASH label fell to 4.51:1). All are solid now (`FACE_ALPHA = 1` in input/ActionButtons.ts); the dimmed not-ready states (container alpha) are unchanged. The rest card's Back home now uses Math.max(44, …) like the run-over card (F5).

## Q-PREM-F9 — readable action buttons, 44 px Dojo top buttons (2026-10-26)
- Colours live in ui/tokens.ts (`ACTION_COLORS`, `ACTION_LABEL`). Each button keeps its own hue: COUNTER 3a7bd5→2f74d3 (white 4.22→4.61), STRIKE d5713a→b75a27 (white 3.36→4.66). VIRTUE ffb02e stays gold, but its label turns dark #14121c (white 1.83→10.15), because darkening it enough would lose the gold. COUNTER's flash 6fa8ff also gets the dark label (2.41→7.70).
- Not ready: COUNTER, STRIKE and VIRTUE no longer fade the whole button (container alpha 0.45–0.55 let the floor show through). They use a solid dim fill with a #d8d2c8 label (5.59–7.38:1) and a faint stroke. DASH and STANCE still dim by alpha (out of scope).
- Dojo: decorate's top bar is 60 px tall, and Done, Move and Put away are 44 px. Street Smarts, Journal and Scroll moved down to y 60 at 44 px, because their tap zones overlapped the top row before. The play row (Board, Decorate, Look, Difficulty) stays 32 px drawn, with a 44 px tap zone.
## Q-PREM-F10 — short stat tiles and the New for you sparkle (2026-10-26)
- At 47 px tiles (667x320, 667x375) the 14 px number (17 drawn) and 12 px label (15 drawn) can't keep the label 8 px inside the rim and still stay apart. On short tiles (< 56) they are now one stack, centred inside the rim and 4 px apart (`statStack` in ui/lastRun.ts). The label sits ~2.5 px inside the rim instead of 8. If a tile ever gets too short for that (44), the number steps down to 12 px. Tall tiles are unchanged.
- The short New for you card (~73 px wide) has no room beside its label for stars, and it is flush with the content's right edge. So its sparkle (two stars, `headingSparkle`) now sits 4 px before the "New for you" heading, in the gap after Found. The tall card keeps its three corner stars. The bottom-left star no longer touches the trophy icon.
- F8's 12 px clear above Again! is unchanged.

## Q-PREM-TRY — go-home retry line (2026-10-26)
- The 10 lessons in drafts/content/tutorial/C-STORY-TRY.json now say "Nice work today. Let's rest at the dojo." (Jay picked version A). lesson-counter-guided keeps "So close! Let's try again." (it never held the old line, per the draft's notInScope).
## B-MASHER-d1 — the knock-out flow (2026-10-26)
Jay's signed spec (#292, drafts/learning/b-masher-d-knockout-flow.md), Manager picks:
- **Screens, words from content/settings/knockout.json only (no new story text):** Screen 1 "Sensei helps you up." with Sensei "Every fall is part of training." (about 2.5 s, `helpUpMs`; a tap skips it; soft fade, Reduced motion fades at once; `sfx.playerDown` is now a warm rising chime, no sad sound). Screen 2 (`keptCard`): "You kept everything you found!" with each find (items, decorations, +XP) and a small sparkle (still under Reduced motion), or "You learned this room!"; Sensei "Let's rest at the dojo."; one Head home button with a drawn door; a tap anywhere also continues; no timer. Screen 3 (Home): "Welcome home!" and one pointer, fading after about 4 s (`pointerMs`) or on a tap, then the usual homecoming (celebrations, goals).
- **Replaces Q-PREM-F4's no-bubble rule:** once the hero is down, `senseiSay` still ignores every line except the help-up line. "Good effort!", "You reached room N of M." and "Every climb makes you stronger." (runOverCard) are gone; "Ouch! The run is over" is found 0 times in apps/client/src and content (test).
- **Guided offer (M7-P1) stays,** now shown after Screen 2 (on Head home), lost runs only.
- **Home is the Training Board** (HomeScene), told by `knockout: 'run' | 'rested'`.
- **Resting line covers time-limit endings too:** a 'rested' ending (M7-P9) and a knock-out while play time is up both show Screen 2 with "Great training today! Your dojo is resting." in place of Sensei's line. The old rest card (restCard, play-time.json restTitle/restLines/restButton) is removed. The resting door itself is unchanged (DojoScene, M7-P9).
- **Pointer order:** a real class first (training nextClassDay) "Train in class to grow stronger!", else "The Tower is ready when you are."; the next-run pointer is skipped when play time is up. No "upgrade ready" pointer.
- **No read-aloud** (a separate item). **Practice-room KO:** the same kind Screen 1 words, and nothing ends; the fight buttons and stick now come back on playerReturn (they stayed hidden after F4).
- **Persistence:** the screens live only while the app stays loaded; banking is unchanged (bankRun once, same as finishRun), so a reload mid-screen loses nothing found.
- Screen 2 measures its title first, so a title that wraps (932x430 caught it) pushes the rows down.
- **K23b banner (line ~704) re-checked:** the centre message is still `this.message`, now "Sensei helps you up.", so the banner placement still keeps off it; in the shots the Sensei line sits under it with no overlap.
- Lines are 7 words or fewer, no banned words (test), and fit 667x375 in at most 2 lines (verify-ui-shots).

## Q-PREM-GRADE — room grades show on Challenge only (2026-10-26)
- One helper, `showGrades(difficulty)` in apps/client/src/game/difficulty.ts, is true only for `challenge`; missing means hidden.
- Off Challenge: GameScene hides the big S/A/B letter and skips `sfx.grade`, but keeps the "Room clear!" line and stats (gradeLine bounds still used by the ability pop-up). The HomeScene tutorial card drops its letter. Last run chips show the room mark instead of a letter. Bests drops "Most S grades".
- Last run and the tutorial card decide by the difficulty the run was played on: RunSummary now has optional `difficulty` (set in summarizeRun). Old summaries without it are hidden. Bests is a lifetime list, so it uses the player's current difficulty.
- Sim rules unchanged: rooms are still graded, the S-grade bonus loot stays, and sGrades / mostSGrades are still tracked, just not shown.
## Q-PREM-BOSSWIN — first Floor Keeper clear gets one big moment (2026-10-26)
- New profile flag `keeperCelebrated` (packages/sim/src/profile.ts). `keeperWin(profile, run, result, bossId)` says yes only for a cleared real floor whose boss is `floor-keeper`: not the tutorial keep, not a test link, not the Hearth Cook. A yes sets the flag; GameScene saves it (writeSave) before the moment shows, so it plays once per save. Later clears keep the normal "Floor cleared!".
- Old saves (no flag), changed by the Manager on 2026-10-26: a tutorial-only clear must not use up the moment. floorsCleared, floorsByTier and the Kind Keeper trophy all count the tutorial keep too (it uses the floor-keeper enemy), so they can't prove a real win. The only proof in a save is lastRun.summary: cleared, not tutorial, not test, and `defeated` includes floor-keeper. That counts as celebrated; anything else stays uncelebrated, so the moment plays (a returning player may see it once late, which is the accepted trade).
- The moment is a new Celebrations step (`keeper`): one screen with the character, rays and 40 confetti, "Floor Keeper defeated!" at 28 px. It stays smaller than a promotion (3 screens, 60 confetti, gong), per the hard rule that real achievements get the biggest celebrations. Reduced motion: no confetti, the rays stay still, and the title doesn't pop.
- Words in content: content/settings/boss-win.json (keeperDefeated, roomClear). "Floor cleared!" now comes from last-run.json `cleared`. No new story text.
- Q-PREM-F9 QA fix (2026-10-26): DASH and STANCE drop see-through alpha (0.5 / 0.6) for the same solid treatment as COUNTER/STRIKE/VIRTUE: alpha 1, dim face (DASH 0x2f4a3e, STANCE 0x34405a), stroke 0.35, label #d8d2c8 (6.44:1, 6.89:1). A missed Counter's 0.5 s lockout now also draws a refill ring around the dim COUNTER face, so it reads as "wait". Decorate's camera clamps the room top to the 60 px bar (was 48), so wall decorations are never under it. The 32 px row-1 top buttons stay out of scope.

## R-PREMIUM-b3: sound files (2026-10-26)
- **Which sounds:** tap = click_001; block = wood impacts; whoosh and dash = the 3 Kenney cloth whooshes (dash adds a quiet 8-bit jump); chest and loot = PIZZI00 / 01 / 07 by rank (loot adds a quiet coin); level up = STEEL00; promotion = STEEL04; insight = powerup2; hit and strike = Kenney impacts. Clank, the Great Counter layer (renamed from "perfect" in code) and every other event stay made in code. Files not listed are not copied; `incoming-art/` is untouched.
- **Loudness:** `tools/audio-sfx/build.mjs` measures each file and sets its gain to hit a per-event target, capped so no file peaks above −1 dBFS. The first targets made files about 13 dB louder than the code sounds, so all targets were lowered. Measured at the speakers (Sound 5, music off): every peak is −7 dBFS or lower, and promotion is the loudest (−27.7 dB RMS). The cloth whooshes get about +12 dB relative to the hits rather than a flat +8 dB; their absolute gain is −1.4 to +3.3 dB because the whole set was trimmed. The 8-bit sounds are light accents (−8 dB gain or less). Numbers: `docs/shots/r-premium-b3/loudness.txt`.
- **Formats and size:** the files ship as they came (.ogg and .wav, no conversion), 348,564 bytes in all.
- **Level up now has a caller (2026-10-31, Jay approved):** the Home levels-gained screen (`HomeScene.renderRun`) calls `sfx.levelUp()` (STEEL00) once per run that gained a level. The gate is `takeLevelUpSound` (`ui/lastRun.ts`, key `dojo.lastRunLevelUp`, remembers the run id at once), so a reopen, tab switch or resize stays quiet and a run with no level gained is silent. The sound fires from the XP fill tween's `onComplete`, so it lands with the bar (measured 0-1 ms after the last bar frame at 667x375 and 844x390), and at once with Reduced motion or when the count-up already ran, since sound is not motion. (QA fix 2026-10-31: it had been on a `delayedCall` of chips + count-up that ignored the fill's `fillMs`, so it played about 600 ms before the bar landed. A scene that closes before the fill ends never calls `onComplete`, so the once-per-run flag is not burned.) It has its own key, not the count-up's, because the count-up key is also set under Reduced motion and would hide the sound. No visual change.
- **Phones:** iOS Safari before 17.4 may not decode .ogg; those sounds then fall back to the code sound, the same as the music today.
## Q-PREM-F11 — KO tap skip and Head home size (2026-10-26)
- A tap on KO Screen 1 (after the 300 ms mash guard) now calls the sim's `skipDown`, which sets `downTicks` to 1, so `playerOut` fires on the next tick and Screen 2 shows at once. Before this, the tap only skipped the client wait, and the sim's 30 down ticks (about 1.75 s) still held Screen 2 back. `skipDown` does nothing in the practice room (`respawnEnemies`) or when the player isn't down.
- The Screen 2 fade stays 260 ms, and 0 with Reduced motion.
- The Head home button is `max(48, min(52, height*0.13))` tall, so it is never under 48 px; it is 48 at 667x320.
## Q-PREM-TRY fix — keep-practicing line (2026-10-26)
- QA found play continues after the retry line (GameScene.ts guideDone -> senseiDone only shows the line; world.ts stepGuide just moves to the next hint), so "Let's rest at the dojo." didn't fit. The 10 lessons now say "Nice work. Let's keep practicing." (Manager's call; no 'try again' wording). lesson-counter-guided unchanged.
- lesson-counter-guided's retry is now "So close! Let's keep practicing." (the guided Counter repeats after it); no lesson says 'try again'.
- lesson-counter-guided's retry now matches the other 10: "Nice work. Let's keep practicing." (all 11 share it); no lesson says 'So close' or 'try again'.

## L-PREMIUM-a2 — locked-ability hints in the Trophy Case (2026-10-26)
- Stance hints wired as written (Content Designer will reword later). Kata cubbies fall back to the stance hint by kata order (stances[n+2], clamped); past the end of any list uses the last hint.
- Trophy Case cubby sheet only; no read-aloud. Hint shows as its own line under "Ask Sensei about this one".
- Hints copied to content/hints/locked-hints.json; the draft stays, and check-locked-hints.py is kept and still reads drafts/.
## B-TUNE-GUIDED — Guided enemy Power ×0.75 (2026-10-26)
- From R-T3-TUNE-3 (#352). DIFFICULTY gets `enemyPowerScale`: Guided 0.75, Standard and Challenge 1.0. Enemy Health is never scaled by the setting.
- Applies in every fight (Tower, practice room, tutorial), on top of the belt scale. Scaled Power rounds to a whole number, at least 1 (a 0-Power enemy stays 0). Disarmed weapon Power scales too.
- The setting is read when a world is made, so a change takes effect from the next run.
- New testing fixture `fixtures/6-orange-typical.json` pins fight stats with an optional feed `testStats` (333 Health / 46 Power / 34 Guard = ARTISTS.typical belt 3), so the Tester plays the sims' numbers. Real feeds never send it.
- Out of scope: Challenge tuning and the belt-3 floor content.
- Golden: only rooted/guided changed (player Health 141 -> 154); every Standard and Challenge value is byte-identical.
## Q-PREM-F11 QA fix — no accidental Home on a mash (2026-10-26)
- QA: mashing through the KO sent the player Home in 7/8 runs (first pointerdown 100–300 ms after Screen 2).
- Screen 2 now ignores every tap (shade and Head home) for 500 ms after it appears (`ARM_MS = 500`), timed on the wall clock with the tap's own `pointer.downTime`, so a tap made inside the window but handled a frame late is still ignored.
- B-TUNE-GUIDED: scaled enemy Power floors at 1 (if it was above 0) on the belt-scale path as well; before, it could round to 0.
## L-PREMIUM-b — Counter hint (2026-10-26)
- A miss is only a counterable hit with no Counter press lately and no dash; Blocks and dashes never count.
- After 2 misses in a battle/boss room the sim emits `counterHint`; the client shows `LESSONS[GUIDE_LESSONS[0]].nudge` as a placed tip (never over HUD, red circles or buttons) and pulses COUNTER; tip fades after 3 s.
- Max 1 per room; off in the tutorial, on Challenge, while Sensei's guide is active, and after 3 Great Counters in the run. Limits in content/settings/counter-hint.json.
- Reduced motion: still gold outline on COUNTER instead of the pulse; tip removed without fade.
- The mash guard turns most mashing hits into Blocks, so a mashing kid rarely sees the tip.

## L-PREMIUM-b QA fix — the tip shows in real play (2026-10-26)
- QA: 0 tips in 1,391 real rooms, because the Mash guard turns unanswered swings into Blocks and only Hits counted; the old tests hid it with perfects=3 / perfectsLeft=99.
- DECIDED (Manager confirmed): a Block made by the Mash guard (no Counter press lately, no Dash) counts as a miss. A real Block from a Counter press, or a Dash, never does.
- missesBeforeHint is 3, per the spec.
- While the tip pulses COUNTER, STRIKE's ring stays blue and still, so COUNTER is the only gold.
## Q-PREM-F11 QA fix — no accidental Home on a mash (2026-10-26)
- QA: mashing through the KO sent the player Home in 7/8 runs (first pointerdown 100–300 ms after Screen 2).
- Screen 2 now ignores every tap (shade and Head home) for 500 ms after it appears (`ARM_MS = 500`), timed on the wall clock with the tap's own `pointer.downTime`, so a tap made inside the window but handled a frame late is still ignored.

### L-PREMIUM-a2 follow-up — kata cubby hint (2026-10-26)
- Kata cubbies now use the shared kata-cubby hint "Learn a kata in class with Sensei!" instead of the stance fallback (stances unlock by their own sign-off since R-STANCE-d2).
- The hint is read from `cubbies.kata-cubby`, which #355 added to the draft. content/hints/locked-hints.json is re-copied from main's draft, so it stays an exact copy (no second copy of the hint), and it picks up #355's reworded stance hints.
## B-MAIN-TRY11 — fix red main after #355 (2026-10-26)
- #355 added lesson-counter-guided to C-STORY-TRY's programmerHandoff (11 lessons), so q-prem-try.test.ts now expects 11 and does not count the guided Counter twice. No content change.

## B-W-ROOMS-TESTS — tests for the white-belt rooms (#359, 2026-10-26)
- White rooms have only swarmers and shields, so: the mixes test checks a white floor has at least 2 mixes using only those (belt 2 keeps the 4-mix check); Old Thumper (brute) is first met at belt 2 in the K12 and old-thumper tests (zippy-zoom and captain-clank stay at belt 1); the p-menu2 golden is re-captured, with only white, white3 and rooted runs moving (capturing without the w- rooms gives the old file exactly). No game stat changes.

## B-BRIDGE-GOLDENS — golden after the bridge swarmer move (#361, 2026-10-26)
- The p-menu2 golden is re-captured because one Narrow Bridge swarmer (white and belt rooms) moved from (17,4) to (17,3). Only the 5 runs that visit the bridge change, from the bridge room on (the white run 1 bridge room goes 224 -> 251 ticks, A -> S); the bot keeps playing on after a different fight, so later rooms in those runs differ too. Moving the swarmer back gives the old file exactly. No stat or content changes.
- Correction (R-B1-RAMP-2): #361 changed 8 run entries in the golden, not 5: white/new and white/oldSave run 1, white3/new and white3/oldSave run 1, yellow/new and yellow/oldSave run 1, and yellow/new and yellow/oldSave run 2.

## R-B1-RAMP-2 — white belt room copies stay in step with their originals (2026-10-26)
- No new content field: a copy is found by its `w-` prefix (`baseRoomId`). Room art comes from the tiles plus the belt's art pack and the Monster Journal goes by enemy, so neither needed a change.
- `?room=<original>` at white belt now opens the belt's own copy (`beltRoomId`, client only), so old test links keep working.
- A pin test checks all 15 copies keep their original's layout, doors, chest, shrine and kind. The only text allowed to differ: w-brute-and-swarm's name and mix, and w-stone-garden's mix.

## Q-DOOR-LABELS — door labels stay on screen; unknown ?room= warns (2026-10-27)
- Each frame, after the boss slide, a door label's X is clamped so the whole label sits at least 8 px inside the camera view (`clampLabelX`, `DOOR_LABEL_SIDE_PX`). A label for a door that is off screen sits pinned at the nearest edge.
- An unknown `?room=` id keeps the random-room fallback but logs a console warning (`testRoom`). Nothing shows on screen, because only testers use `?room=`.
## R-CHALLENGE P1 — 10-tick wind-up floor on Challenge (2026-10-27)
- The 10-tick minimum (`MIN_WINDUP_TICKS` in config.ts, also used by the enemy loader) now applies after the Challenge formula too, in `telegraphTicks`. Only the swarmer jab and spark-sprite dart change (9 -> 10 ticks on Challenge). Guided and Standard use the exact old formula (tested on every attack).
- Elites keep their own minimum code (`eliteWindup`); a test checks every elite Challenge wind-up is still at least 10.
- The p-menu2 golden is re-captured: only `rooted.challenge` moves (perfects 6 -> 7, blocks 2 -> 4, health 146 -> 191) because that room's swarmer jabs are 1 tick longer. Every Guided and Standard value is unchanged. The R-BAL-12 bands test stays green.

## R-CHALLENGE P2 — enemy `challenge` blocks: loader, one switch, patterns, followUp (2026-10-27)
- Enemy files may have an optional `challenge` block (`fromBelt`, `fromRoom`, `attacks`, `pattern`, `phases`). The loader checks: `fromBelt` is a real belt number from `CHALLENGE_FROM_TIER` (4) to 10, so a pattern is never unreachable; pattern and phase names exist; new attacks have strength ≤ 1 and a Challenge wind-up of at least 14 ticks; `followUp.strength` ≤ 1 and `followUp.gapTicks` ≥ the attack's recover. Enemies without a block get no new field.
- One switch: `challengeDef` (enemy.ts), called where createWorld resolves each enemy type, so summons and splits follow too. It returns the def unchanged unless the difficulty is Challenge and the room's belt and room number (`challengeAt`, set by createRunWorld; null on tutorial floors and missing in practice rooms) reach the block's gate. Then the extra attacks are appended, `pattern` is set, and a boss's Challenge `phases` replace its normal phases.
- `nextAttackIndex` follows `pattern` like boss phases. A `followUp` attack hits, waits `gapTicks`, then winds up a second hit with its own full tell at `followUp.strength`; a stagger or winded break starts it over. The second wind-up starts right after the gap (it is the same move), without waiting for the room's attacker cap. `landing` is stored for P4's tells only.
- `CHALLENGE_FROM_TIER` is added to config.ts with the exact text from #367, so the two merge cleanly.

## R-CHALLENGE P3 — pattern attacks on screen, one at a time, no lane over a red circle (2026-10-27)
- `SIM_VIEW` (config.ts) = 9 x 6.75 tiles, top strip 1.1: the smallest view of every supported size, width and height taken separately. View width is 6.75 x w / h: 667x375 12.0, 667x320 14.07, 844x390 14.6, 932x430 14.6, 1024x768 9.0, 800x290 18.6; height is 6.75 at every size. The client camera math now lives in apps/client/src/game/cameraView.ts (no Phaser), GameScene.layout uses it, and a test checks SIM_VIEW against it plus that the sim view sits inside the client view at every size (a smaller clamped box always nests in a bigger one).
- On Challenge, a pattern attack (a `challenge.attacks` entry, or a two-part attack's 2nd hit) starts only if the enemy's body and the whole danger area are inside every player's view (centred on the player, clamped at the room edges like the camera). A dash-only lane counts its full length, from the enemy to the far end, as wide as its area. If not: that swing is the first normal attack in its list and the pattern resumes after it; with no normal attack it walks closer. A 2nd hit that would start off screen is dropped.
- Only one pattern wind-up at a time room-wide. While a two-part attack is waiting for, winding up, or landing its 2nd hit, no other enemy starts any attack. The 2nd hit keeps its own full tell.
- `noOverlapWithRedCircle` is loaded (Hearth Cook lane in `attacks`, Rolling Pin roll from its `dashOnlyAttack` notes block). On Challenge only, a flagged dash lane doesn't start while another enemy's red (counterable) circle covers the player.
- Guided and Standard are unchanged; the golden file is byte-identical (no Challenge golden row moved).

## R-CHALLENGE P5 — the balance bot answers Challenge patterns (2026-10-27)

- **Landing circles:** a typical (newer) bot steps out of a `landing` attack's circle when it can clear the edge with its reaction time to spare; otherwise it Counters as before. A sharp (careful) bot always Counters. Measured over belts 4/6/8/10 x 60 seeds on the samples, stepping out costs less Health than always Countering (test).
- **Double hits:** typical and sharp bots don't Strike while an enemy's second hit is pending (`followUpStage === 1`), so Counter is ready; the second wind-up is planned like any other. Punishing the winded state after is left for C1.
- **Kid and novice play are unchanged.** All changes key on Challenge-only attack fields, so Guided and Standard runs are byte-equal with the samples on and off (test), and the golden is byte-identical.
- **Samples are test-only** (`packages/sim/test/balance/sample-patterns.ts`), shaped like plan rows C1-C5 with placeholder numbers. C13's belt-dependent fromRoom isn't modelled (one block per enemy; fromRoom 2, Floor Keeper 1). No band target is set; the table (`BALANCE=1`, run with `BALANCE=1 npx vitest run test/r-challenge-p5.test.ts --silent=false`) is for reading, labelled "sample patterns, not C1".
## Q-DOOR-LABELS-2 — door label side clamp runs after the camera moves (2026-10-27)
- The side clamp moved out of `update()` into the camera's `FOLLOW_UPDATE` event (`clampDoorLabels`). Phaser sets `worldView` in `preRender` after `update()`, so the old clamp used last frame's view and a label could sit 2.5 px from the edge for 1-2 frames when a scroll started. The listener is removed on scene shutdown.
- The top (Y) clamp stays in `update()`: the camera does not scroll far enough vertically in current rooms to show the same lag. Possible follow-up if a tall room shows it.
## R-CHALLENGE P6 — Challenge difficulty unlocks at the 4th belt (2026-10-27)
- core-design §13: Challenge can be picked from the 4th belt (`CHALLENGE_FROM_TIER = 4`). Only the difficulty is gated; Challenge rooms still appear at every belt. There is no Sensei unlock line.
- A Challenge pick saved below the 4th belt plays as Standard but stays stored, so it comes back at the 4th belt (`activeDifficulty`). Settings, the Home line and the Bests grades all use the active difficulty, so a child never sees Challenge selected while playing Standard.
- Below the 4th belt the Challenge card is dimmed (alpha 0.7, contrast 5.6:1 or better), shows 🔒 and "Unlocks at your 4th belt." (content/settings/difficulty.json `locked.challenge`), and does nothing when tapped.
- A `?difficulty=challenge` test link still wins at any belt, so the sims and goldens don't change.

## R-CHALLENGE P4 — pattern tells and first-sight Sensei lines (2026-10-27)
- "First time" is per enemy + attack (`floor-keeper:shockwave`), stored in the save as `patternsSeen` (an old save reads as none seen).
- The Floor Keeper's phase line is skipped if its shockwave line already played that fight.
- `tell` text is designer-only (not shown in game). Existing art and sounds only: whoosh on a lane wind-up, clank on the double slam.
- Reduced motion keeps every lane and circle; only the lane's sliding stripes stop.
- Sensei's guided Counter ("COUNTER!" + pulsing button) now only picks a counterable warning; before, it could pick a dash-only lane (incl. the rolling pin and hearth cook) — a real bug, test added.
## Q-SWARM-JAB — swarmer jab wind-up on Challenge (2026-10-27)
- P1's floor (`telegraphTicks`, MIN_WINDUP_TICKS = 10) already gives the 12-tick swarmer jab 10 ticks on Challenge (it was 9), C1's swarmer content included. No game-logic change.
- Guard: the elites loader now refuses `minWindupTicks` under MIN_WINDUP_TICKS, so an elites.json edit can't push an elite wind-up under half a second.
## Q-FAIR-EDGE — two Challenge fairness edges (2026-10-27)
- The pattern "on screen" check now counts downed players (only players who are out are skipped). Before, with every player down the check passed vacuously, so a 2nd hit could start off screen.
- The lane/red-circle rule now runs both ways: a counterable (red circle) attack doesn't start where another enemy's flagged dash lane (`noOverlapWithRedCircle`, uncounterable) winding up covers the player (lane from the enemy to its landing point, area + half a body). The step order inside a tick no longer matters. Challenge only; Guided and Standard unchanged.
## Q-LOCK-CARD — the locked Challenge card answers a tap (2026-10-27)
- The locked card is solid (no `setAlpha(0.7)`): fill `#1d1a26`, name `#a39bb0` (6.4:1), line `#c9b98f` (8.8:1). It no longer shows the room through it at 667x320.
- A tap on the locked card plays the existing `sfx.place(false)` (no new sound or art), pulses the unlock line (scale 1.08, 120 ms, yoyo) and shakes the card ±4 px, 3 cycles in 250 ms. With reduced motion on there is no shake; the sound and pulse stay. The card returns to its stored base x, so fast repeat taps don't drift. The tap never picks Challenge or saves.
- The locked line may hold `{belt}`, filled with the school-data belt name at `CHALLENGE_FROM_TIER` (`lockedLine` in `apps/client/src/ui/lockCard.ts`). Text without `{belt}` shows unchanged, so this works with today's text and with C-LOCK-WORDS. Supersedes the "dimmed, alpha 0.7" note in R-CHALLENGE P6.

- R-CHALLENGE P4 banner fix: the Sensei banner is placed no higher than the bottom of the top bar (room/wave label, timer, boss bar) + 6px, so at 667x375 it cannot cover the top bar during wind-ups. Shot: docs/shots/r-challenge-p4/667x375-windup-shockwave.png.

- R-CHALLENGE P4 QA: one floor for every Sensei line, `senseiHomeY(senseiTop, topBarBottom) = max(senseiTop, topBarBottom + 6)` (apps/client/src/ui/senseiPlace.ts). The top bar includes the health and Focus bars (bottom y 51), the room/wave label, the timer and the boss bar.
- Stale COUNTER! root cause: when the guided enemy's wind-up ended without a swing (staggered, hit out of it, beaten), `stepGuide` set `guide.enemyId = null` with no event, so the client's "COUNTER!" banner and Counter pulse (only cleared by guideDone) stayed up over the next wind-up, e.g. the rolling pin's dash-only roll. Now the sim pushes `guideCancel` and the client clears that cue; the client also clears it when a non-counterable wind-up starts while no guided wind-up is live.
- `?force=<attack>` (e.g. `?force=wide-bonk`) is a test link only (apps/client/src/game/forceAttack.ts): in Practice it swaps the brute for the attack's owner at Challenge with a one-attack pattern; on a run it cuts that enemy's Challenge pattern to the attack. Without the flag nothing changes.
## Q-BOW-OVER-MENU — the bow waits for menus to close (2026-10-27)
- Manager's pick: "wait until the menu closes". In the Home Dojo, a due bow is held while `mode !== 'play'` (menu, decorate, arriving) or any arrival card is open (`cardsOpen`), and polled in `update`. It shows as soon as all are closed, exactly once per scene start (`bowShown`, reset in `create`). The bow itself (prompt, tap, `playBow`, `setBowDue(false)`, `arrive`) is unchanged.
- Repro (3-yellow): with the arrival "Your Home Dojo" card up, a due bow drew on top of it (depth 80 over 70) and the next card then queued behind it. The Tower floor bow (GameScene `askForBow`) already runs before any menu can open and sets `menuOpen`, so it is not gated.
## R-CHALLENGE P7 — the balance table reads the real C1 content (2026-10-27)
- `test/balance/sample-patterns.ts` is deleted; the P5 tests and the BALANCE=1 table run on `testContent()` (content/enemies with the C1 blocks). The "off" side of the byte-equal checks is a copy with every `challenge` block stripped.
- Target = the §4b "L+B (recommended)" Challenge win % row (belts 4-10, 40 seeds), in `test/balance/challenge-targets.ts`. A cell more than 5 points off prints a `WARN` line; it does not fail the test (T1 grades at 100 seeds). Supersedes the "Samples are test-only" note in P5.

- Q-SHAKE-CENTER: the shake is driven by `lockShakeOffset(t) = px * sin(2*pi*cycles*t)` from a counter tween, not a yoyo tween to +px (which only moved right). A sine is exactly symmetric and 0 at both ends; onComplete/onStop still snap x back to rest.
- Q-P7-SEEDS: the BALANCE=1 table uses `BALANCE_SEEDS = 100` (matches T1 grading); at 40 seeds kid cells swung enough to raise false WARNs. Targets and the 5-point tolerance are unchanged. Costs ~70s only when BALANCE=1.

Follow-up after QA (#381 FAIL): the arrival sequence is gated with its own `arriving` flag, set and cleared by arrive(), instead of being inferred from the scene mode or cardsOpen. Root cause: the gate read 'arrival open' from `mode !== 'play' || cardsOpen > 0`. The "Welcome home" splash is a Celebrations overlay, not a card(), so cardsOpen stays 0, and arrive() never set the mode itself (it trusted tryBow to have set 'arriving'). So when arrive() ran with the mode at 'play', nothing marked the arrival as open, and the bow drew under the splash's input layer, where taps couldn't reach it. Also, the once-per-scene bowShown latch meant a bow that came due after the first bow could never show at all. A bow held through the arrival shows once after the last arrival step and only bows (the arrival steps don't replay).

## Q-STANCE-BANNER: action buttons are a hard keep-out for Sensei's banner (2026-10-27)
The banner's placement is one pure rule (`ui/senseiPlace.ts`, `pickBannerSpot`). Order: clear of everything → clear of hero + buttons → shrink to 20px and retry → over the arena (still clear of buttons). Covering the hero is acceptable as a last resort; covering a control the player may need during the 2.2 s is not.

## Q-VIRTUE-BANNER: all Sensei banners use the one placement rule (2026-10-27)
`placeSensei` always finishes in `placeOffPlayers` (pickBannerSpot + buttonKeepOut), not only for "steps back" banners. The Counter tip and the twist banner use the same helper. If a tall line has no clear spot, it narrows (taller, thinner) before it may go over the arena; it never goes over an action button.

## Q-TIP-BANNER: the Counter tip yields to a showing Sensei banner (2026-10-27)
The banner owns the floor (top bar bottom + 6); the tip is the secondary element. `placeCounterTip` adds the banner's box (+6px) to its hard keep-outs (with the buttons, HUD and circles) via `tipSpot`. Heroes are a soft keep-out: if the hard ones leave no spot, the tip may sit over a hero instead of hiding, so a lesson tip is never lost. Covering a button or the banner is never allowed. The tip re-places every frame, so no ordering logic is needed.

## R-INSIGHT-BAL-a: Insight card numbers and three rule tweaks (2026-10-27)
Numbers from `drafts/planning/R-INSIGHT-BAL.md` 4a, in `content/insights/insights.json`: Ripple Counter 1.2, Iron Skin 1.2, Wind Step 0.3 every 5 combo hits for 2 s (the Manager's call, #390 4f; the first tune was every 7 hits for 3 s), Double Strike 0.2 (the Manager's call; 0.25 gave a held spread of 12), Quick Hands 0.2, Rally 0.75. Press the Advantage (0.3) and Heavy Hands (0.2) are unchanged. Card text is the Content Designer's (`drafts/content/insights/R-INSIGHT-BAL-c.json`).
- **Rule A (Wind Step):** while the Wind Step burst is on, basic attacks also speed up by half the burst's bonus (`comboSpeedBonus / 2`, so +15% at 0.3), inside the existing 0.6 attack-speed cap.
- **Rule B (Press the Advantage):** the bonus also applies to winded and recovering enemies, not only staggered ones.
- **Rule C (Shield Breaker):** breaking a shield gives Focus. The amount is card data (`focusOnBreak: 7` on the `shieldBreaker` effect), not a config constant, so the text and number stay in content.
- **Virtue placeholders** (Calm Breath, Steady Start) are after-beta: not added to the pool. The pool stays 9 cards.
- **Golden fixture regenerated** (Manager approved). The golden bot picks Insights at random, so any card number or rule change moves the run. Even the three code rules alone (with main's JSON) change it.
- **Masher floor test now runs at 600 seeds (Manager, #390 4f).** `b-t3-tune-2-boss-levers` read 55% at its 60 seeds, but only 31 to 40 of 60 runs reach the boss, so that sample has an SD of about 5 points and was luck. Only the masher check moved to 600 seeds (`MASHER_N`); the floor stays 75% and the other checks stay at 60 seeds. Result with these changes: 348/437 = 79.6% (the Researcher measured the same).
- **P5 step-out test is now paired (Manager, #390 4f).** `r-challenge-p5` no longer compares total Health, which is dominated by noise. It compares landing-circle damage only, step-out vs Counter, on the first landing swing of the same seed (runs are identical until the bot's first step-out decision, so it is the same moment). Belts 4/6/8/10, seeds 501-680, newer bot, Challenge: 477 matched swings, step-out 1933 vs Counter 2278 (-15.1%), lower in 22 pairs, higher in 4 (z about 3.4). Asserts: more than 300 pairs, step-out under 90% of Counter, lower at least 3x as often as higher, lower in at least 15. Test cost about 20 s. `bot.ts` got additive `landingDamage`/`landingFirst` in `RoomStats`.
- **Golden fixture regenerated again** after the Wind Step change (the golden bot picks Insights at random).
- **Full suite:** 108 files passed, 2 skipped; 1148 tests passed, 4 skipped; about 31 s.
- **Open, for the Manager (recommended follow-up):** the step-out saving is modest because the bot re-decides every tick and stalls about 0.78 tiles from the circle centre (catch radius 0.81) near impact, then Counters too late. Committing to the step-out once started cut landing damage by 44%, 44% and 18% on three 60-seed blocks (47 pairs lower, 2 higher). Not adopted here: it would move every Challenge newer-bot measurement, including the Researcher's tune tables.

## R-INSIGHT-BAL-b: Insight budget tests, two layers (2026-10-27)
- **Layer 1** (`packages/sim/test/insight-budget.test.ts`, normal suite, no sim): one CAPS table with the proven number per card (max for amounts and seconds, min for Wind Step's "every N hits"); card ids unique and CAPS and content list the same cards; every family has 2+ cards except Virtue (the test fails when Virtue reaches 2, to retire the exception); the sum of all card attack speed stays under the 0.6 cap and disarm under 0.9. A card may be weaker than its cap; to make one stronger, run layer 2 and update the table.
- **Layer 2** (`packages/sim/test/balance/insight-budget.test.ts`, `BALANCE=1` like the other balance tables): B1-B7 and B10 fail by name and print a table (card or combo, bot, PE, limit); B9 is printed only. Helpers are in `balance/insight-sim.ts`.
- **The pick seam is a plain parameter, not a flag:** `playRoom(..., pickInsight?: InsightPicker)` in `balance/bot.ts` (test code only). Default is the old random pick, so every existing table is unchanged. No `HOOKS` object, no env flags in committed code (the draft sim used both).
- **Seeds are the counts the spec tables were measured with** (kid 100 singles / 60 pairs / 40 ruler; newer and careful 50 / 30 / 20; routes 150; pool 150 per belt; pickers 60), starting at seed 1000. Seeds 1..N are not equivalent: they read 40-45% at belts 7-10 where 1000+ reads 52-57%. Runs are seeded, so the numbers repeat. More seeds do not make a line fairer, they read another sample; the ruler's noise matters most because it is divided into every PE.
- **Skilled-bot floors are not tested** (B1 floor is the kid only); the reasons are in the test file's header.
- Not built here: layer 3 (kata powers) is R-INSIGHT-BAL-e.
- **Insight picker cards follow their text (QA fail on #389, layout only).** Root cause: `InsightPicker` drew every card a fixed 175 px (`min(height*0.55, 175)`), so any text past 2-3 lines spilled out. Now the text is laid out first and the row height is the tallest text bottom + 8 px (+2 for the 3 px border's inner edge), the same for all cards (`ui/insightLayout.ts` `fitCards`). If that would run off the screen, the body steps 16 to 15 to 14 px (TYPE.body, the smallest readable size). At 667x375 and 844x390 the cards are 180 to 184 px high and fit at 16 px, so no step-down is used. Card copy is unchanged by this fix. The card text itself now matches #391 (Press the Advantage "Hit dizzy or winded enemies 30% harder.", Rally "Below half health? Focus fills 75% faster!"); Wind Step's text matched the 5-hit / 2 s tune already.

## A4-DOJO-i: the Action Zone inside room (2026-10-30)
PR 1 of 2. The inside room only; the outside is A4-DOJO-ii.
- **Art pack `dojo-az-inside` at 0.6** (Jay OK'd the art; day art only): the 22 inside sprites from `incoming-art/action-zone-dojo/sprites/static.json`, 25 frames on 2 pages, 0.8 MB. `approved.json` lists them in `only`. The outside pack waits for PR 2.
- **The room file is data, the room is built from it.** `content/dojo/action-zone/inside-room.json` is an unchanged copy of the incoming file. `loadInsideRoom` (`packages/sim/src/actionZone.ts`) checks it (grid, spawn, exit, approach tiles, facing, at least one interactable) and builds a normal sim Room from the grid (kind `rest`, no enemies, a door at the exit). A bad file throws `ActionZoneError`, so a broken edit fails the test, not the game. Walking, tap routes and blockers are the sim's own.
- **Interactables are walk-up spots with no behaviour.** The loader gives each one a rect and an approach tile; the tests prove the spawn reaches every approach tile and the exit, and that no blocker can be entered by tap or stick from any side.
- **Depth.** Floor, walls, props, then the hero and standing sprites sorted by `sortRow` (hero by his y), then the foreground pieces, then the front wall on top. A seat-back or bag-top piece is shown only while the hero's y is less than its `sortRow`. The front wall is always on top.
- **Honest note on the seat backs.** The seats-back piece spans x 9.8 to 17.2, which is inside the seats blocker, so a hero who can only stand on open floor never needs it. The rule is built and tested at hook-placed positions; the bag tops and the front wall do matter and are proven in the shots.
- **Camera helper not lifted.** The Home Dojo's clamp is tied to decorate mode and the title bar, so lifting it would add parameters, not remove code. The inside scene has its own 6-line clamp from the room picture's bounds (same zoom: 6.5 rows tall).
- **PLACEHOLDER way in.** An "Action Zone" button in the Home Dojo (play mode, under the Scroll button) goes straight to the inside. It is marked PLACEHOLDER in the code; PR 2 removes it and routes the way in through the outside. The exit door returns to the Home Dojo. Nothing else in the Home Dojo changed.
- **Music continues.** `content/settings/audio.json` maps scene `ActionZoneInside` to the temple track, like the Home Dojo.
- **Reduced motion:** the fade in and out is skipped (0 ms) when it is on; the setting is read each time, not cached.

## A4-DOJO-ii: outside, town and the way in (2026-10-30)
PR 2 of 2. The Home Dojo, the town, the outside and the inside are joined. Day art only.
- **Art imported (Jay OK'd, Manager named the pieces):** pack `dojo-az-outside` (the approved day outside layers; no dusk) and pack `dojo-az-town` (one still picture, the Jay-confirmed "town with the new dojo" preview). `import_art.py` got an optional `onlyLayers` filter so a pack can take named layers only; nothing else in the importer changed.
- **Town scope was not clear, so the town is a picture and not a walkable map.** There is no game-ready layered town art. The town scene shows the still picture with one tappable area (the dojo roof and door) and a Home button. The tap area (`tapRect` in `town.json`) is my own measurement of the picture, not the artist's. Nothing else in the town is tappable. Missing for a real town: layered walkable art, destinations for the other buildings, dusk art.
- **The room file is data.** `content/dojo/action-zone/outside-room.json` (the artist's file, 14x9 grid) plus my changes, all listed here: (1) rows 0-5 are closed, as the artist drew them; (2) four cells carved open at (6,6), (7,6), (6,7), (7,7), the walkway to the doors, because the artist's grid left the doors unreachable; (3) row 8 open across the whole width so both lawns connect; (4) one extra blocker, `tree-3`; (5) the shrub stays passable (the hero on the doorstep draws partly behind it); (6) two exits at the ends of row 8, both to the town. `loadOutsideRoom` and `loadTown` (`packages/sim/src/actionZone.ts`) check the files and throw `ActionZoneError` when they are broken.
- **The way in.** Home Dojo -> a plain blue "Town" button (play mode, replaces the PLACEHOLDER green "Action Zone" button) -> town -> tap the dojo -> outside -> walk to the doors or tap them (the tap walks to the doorstep, tile 7.0, 6.6, then goes in) -> inside. The inside bottom door -> outside, standing on the doorstep (the doorstep does not bounce him back in: a door or exit rect fires only after the hero has been outside it). Walking off either end of the bottom walk -> the town. The town's Home button -> the Home Dojo. The Home Dojo has no designed door to the town yet; that is a DECIDE.
- **Exit cue** (gold glow and chevron, no text, `ui/exitCue.ts`): at the inside door and at both ends of the outside walk. It pulses only when reduced motion is off. The left cue sits in the stick's rest zone (the left 40% of the screen, below 40% of its height), so a thumb there is a stick, which walks left anyway.
- **Shared walking scene.** `WalkScene` is the base for `InsideScene` and `OutsideScene` (camera clamp, tap-to-walk, fades, hero and sprite sorting, arming of doors). It was written once here instead of copying the inside scene; `InsideScene` behaves as in A4-DOJO-i, plus the cue.
- **Depth outside:** ground, trees behind the building (sortRow below 6), building, phone and address bars (blank art; no real numbers in the repo), cues, then props and the hero sorted by y.
- **Music:** `ActionZoneOutside` and `ActionZoneTown` use the temple track (`audio.json`).
- **Reduced motion:** all fades are 0 ms, the cues and the town cue do not move.
- **Kept as the Manager said:** the red bag, flag stripes and handprints (branded red), and the front-wall and seat-back pieces.

## A4-DOJO-hotfix: choppy dojo, stuck Sensei line, fresh load (2026-10-31)
Three of Jay's phone bugs in one PR. Found by reproducing each on a dev server and bisecting against `95a486c4` (before #394), `18602a4e` (#394, A4-DOJO-i) and `dae15ae` (#395, A4-DOJO-ii).
- **1. Choppy dojo: Phaser `Graphics` objects are re-drawn on the CPU every frame.** Each plain button (`ui/button.ts`) was a fill/stroke Graphics plus a shine Graphics; the Home Dojo has 12, and they were 1.0 of 1.2 ms of its frame. This came from P-MENU-a (Oct 25), not #394/#395; #394 added one more button. The Action Zone exit cues (gold glow and chevron, #395) were about half of the inside, outside and town frames. Fix: draw each shape once into a texture (`generateTexture`, 4x for the cues, the screen's pixel ratio for buttons) and show it as an Image. Looks, sizes, taps and the cue tweens are unchanged (before/after shots differ by 0.13% of pixels). Also: the hero sort and the hide/show loop in the walking scenes now run only when the hero's row or a piece's state changes. Ruled out: listener leaks on re-entering a scene (none), and the 0.6 art (not a cost).
- **Honest note on the numbers.** Frame cost is measured as time to `gl.finish()` per frame in headless Chrome on software GL, so it shows the CPU/vertex share, not a real iPhone GPU. Other scenes (Create, Game HUD) still use Graphics; not touched here.
- **2. Stuck "Three great counters! Your timing can fly on its own now." line.** It is not the Counter hint. It is the B-MASHER-2 step-back banner (`senseiStepsBack`, from dd42175a, Oct 25), which showed the line and had no timer to remove it. It was there before #394/#395. The Counter hint is off on the tutorial and Challenge and does fade on its own (about 3 s); I checked it. Fix: the banner now holds `MASH_GUARD_HOLD_MS` (2.2 s, the same as before) and is then destroyed.
- **DECIDE (Manager or Jay):** the step-back line is once per run on any difficulty, so it can show on Challenge. Left as is; gating it on Challenge is one line.
- **3. Fresh load goes to the practice room: not reproduced.** Fresh load runs Title -> Create (first) -> tutorial. Title is still the first scene registered; #394 and #395 only appended scenes. The only way to the practice room (`Game` with no run) is the `?room=training` test link (empty in a beta build). Most likely cause: a link or bookmark with that parameter. No code change; tests pin the routing so a change would fail. If it happens on a clean URL, I need the exact link and the save state.

## A4-DOJO-ii-fix: outside and inside walking fixes (2026-10-31)
Jay's phone notes on the Action Zone walk (#395), one PR. The baked-texture cues from the hotfix (#397) are kept: the stronger glow is baked too (`ui/exitCue.ts`, `BAKE` 4), so no Graphics work was added per frame.
- **Exits line up with their glow.** The glow and the exit it marks now come from one place, `content/dojo/action-zone/outside-room.json` (`exits[].cue`: centre and size in tiles). The loader refuses a file whose cue centre is outside its exit rectangle, so a tap on the middle of a glow always leaves. Each exit rectangle now starts 0.1 tile inside the glow's inner edge. Before, the glow was hard-coded in `OutsideScene` at x 0.75 / 13.25 while the exit was only 0.6 wide at each end (x 0 to 0.6 and 13.4 to 14), so most of the glow was not the exit.
- **Both glows are on screen on a 667 x 375 phone** (view 11.56 tiles wide, hero at x 7): the glows now sit at x 1.9 and 12.1, so each is whole in the view (before, the left one at 0.75 was partly cut off on the narrowest phone view). A test pins this.
- **A press on a glow is a tap, even under the stick.** The left glow was inside the stick's area, so a press there started the stick and never walked. `WalkScene` passes `isTapTarget` to `TouchControls`, and `OutsideScene` says yes inside either glow.
- **Doorstep: standing there does nothing.** Coming out of the dojo you stand on the doorstep (inside `enterRect`). Entering again needs a push up or a tap on the doors (`wantsThrough` in `@dojo/sim`, used by `OutsideScene.onInput`). Before, the step's `entered` fired only on arriving, which felt like a dead door for a tap and a bounce for some pushes.
- **Inside spawn further back.** The hero now walks in to (13, 16), two tiles in front of the door mat (row 18). It was (13, 17), 0.4 tile above the exit, so a tiny push left. The exit stays where it was.
- **Collision gaps tighter.** The first row of the front yard (row 7) had closed cells where nothing is drawn: the front-left tree's trunk base is at y 7.0, so the cell (0,7) below it is open now, and the hero is no longer stopped by an invisible wall at (4,7) and (9,7) (carved open, next to the beds). `tree-3` loses cell (0,7) and its rect is (…, 7.0). `walkableCells` 28 -> 31. The artist's other blockers are unchanged.
- **PLACEHOLDER:** the Home Dojo "Town" button (`DojoScene`) is still a temporary way to the town, and is marked `PLACEHOLDER` in the code, as before. A later step puts a real door in the Home Dojo. A test pins the marker.
- **Stronger glow.** Same size, warmer: fill alpha 0.22 -> 0.42, a pale pad in the middle, a heavy edge (5 px, 0.95), pulse low point 0.55 -> 0.7. It was faint on the pale lobby floor.
- **DECIDE (Jay):** is the stronger glow right against the street picture, or too loud? It is three numbers in `ui/exitCue.ts`; the glow's place and size are two numbers per exit in the room file.

## Q-PREMIUM-2-fix: the 16 "routine" findings from the premium pass (2026-10-31)
One PR for the findings tagged routine in `drafts/qa/premium-pass.md` (#216). The 12 "needs Jay" findings (H1, H3, H4, H5, M1, M2, M4, M5, M8, M11, L1, L6) are untouched. No new art, no story text, no new dependencies; every new line is plain interface wording.
- **H2 / M6 (Board):** at 667x320 the Last run tab puts Found and New for you right under the banner, above the chips, so the Again! button no longer cuts them; the Trophy Case is a slimmer ribbon; kata cards show a star placeholder (a plain shape, no art import) instead of an empty circle; slot cards are fitted to their text. PARTIAL: the Gear tab at 320 (only some cards visible without scrolling) and bigger belt icons were not redesigned.
- **M3 (Create):** colours in two rows of five, swatch up to 40 px, whole cell taps, Done / Back under the character. At 667x320 the swatches are about 24 px (partial).
- **M7 / M12 (fight HUD):** a door's name shows only once no enemy is left and never under a loot or decoration note; the Wave counter goes away with the last enemy; the hero's floating numbers start 46 px above the head, step left, middle, right, and at most 3 show at once.
- **M9 / M10 / L2 (Dojo):** room labels 14 px, panel backdrops 0.97 (nearly solid), the hint is a pill, Erase progress sits 20 px off the screen edge; the grown-ups play-time help (`content/settings/play-time.json`) is shorter to fit its panel (same meaning). The hero standing on the Tower mat is a layout matter and was not changed.
- **L3 (Board wording):** "Level N of CAP" (at the cap: "Top level! The Gate shows how to go higher."), "Classes done" instead of "Time in rank" (value "15 of 24"), the Seal says "Lit when Sensei says you're ready.", and long lesson names show "Defense" for "Self-Defense". Lesson names themselves are school data and are unchanged.
- **L4 (Town and doors):** the Home button label is 18 px and the door arrow has a floor size (22 px inside) and a short size pulse; the pulse is off with reduced motion. PARTIAL: the Town building names are baked into the art and cannot grow without new art.
- **L5 (tutorial):** Sensei's box docks at the bottom first so walking space stays open; Got it is 24/28 px; the Room counter is hidden on the tutorial floor.
- **L7 (testing screen):** Close is at the top, the backdrop is solid, the profile list scrolls with a drag and ignores taps that were a drag. The Training Points detail line no longer overlaps Virtues (see the QA follow-up below).
- **L9 (Journal):** title 16, place and card names 14. SKIPPED: a wider left page (set by the art frame) and a different hint per card (new story text, needs Jay).
- **L10 (Practice room):** title "Practice room" and the line "Try STRIKE, COUNTER and DASH." at the top centre. SKIPPED: the 2 or 3 targets (a content and balance choice; the room's one enemy is unchanged).
- **L11 (Welcome home!):** the card sits over the top of the right panel, nothing dims, so the player card and ENTER THE TOWER stay tappable; a tap on the card dismisses it; it still fades after the same time.
- **L8 (frame time):** investigated, no change. The Board has no per-frame redraw (its animations are tweens that run only when something changes), so there is nothing obvious to trim. The finding's own first step is to confirm the 932x430 Board on a real phone; the box has no GPU.
- **DECIDE (Jay):** are the Practice-room hint wording and the Welcome-home card position right?
- **QA follow-up (#400):** (1) L7: after the list was dragged up at 667x320, Close did nothing, because a scrolled row's tap area sat above Close (masks hide pixels, they do not clip taps). Close is now added after the list so it is on top, rows that are not fully in the list view have their tap turned off while it scrolls, and the Close label is centred. (2) Inside the dojo the exit glow moved down onto the door mat (middle 18.2 tiles, same 0.8 height), so tapping anywhere on it walks the hero into the exit rectangle, which starts 0.1 tile inside the glow's top edge (same idea as the outside fix). The glow is only drawn in a different place; the exit rectangle, spawn and the 1.3-tile "standing still never leaves" gap are unchanged. (3) The Training Points detail line starts at the row's left edge and uses its full width, so it stays on one line.
- **N1 (testing screen on a high-density phone):** the canvas runs at camera zoom 1/DPR, so the pointer's raw x and y are device pixels while the layout uses scene units. The testing screen compared the two, so on DPR 1.5 or 3 some buttons and rows were dead, swipes to the right of the list did not scroll, and scrolling moved DPR times the finger. It now reads the pointer's world coordinates (worldX / worldY) everywhere, like the Home panel does. I searched the client for the same mistake: every other pointer reader (TouchControls, ActionButtons, DojoScene decorate mode) already divides by DPR or uses `getWorldPoint`, so nothing else needed fixing; a test now fails if a raw `pointer.x` / `pointer.y` appears without that conversion.


## PB-01: Loadout v2 (five slots), sealSlots(belt), the slot seed (2026-11-01)
First code step of `drafts/planning/R-PROGRESSION-BETA.md` (#407). Data and save shape only: **no fight changes**. `characterSetup` still reads only the Stance and Virtue, so Power, Health and every run are exactly as before (the golden fixture is unchanged). No UI change.
- **Loadout has five slots:** `stance`, `virtue`, `strike` (null = Spin Kick), `kata` (null = none), `seals` (family ids, no repeats). `readLoadout` reads each on its own: a save with only `{ stance, virtue }` (or the old `{ form }`) still loads, with `null`, `null`, `[]`. Odd ids, repeats and the wrong shape are dropped, never an error. `Profile.version` stays 1. `emptyLoadout()` is the all-default loadout.
- **`sealSlots(tier)`** (`loadout.ts`) reads one table, `SEAL_SLOTS_BY_TIER` in `config.ts`: White 2, Yellow 2, Orange 3, Green and Blue 3, Red and up 4. The table is in `config.ts`, not a JSON file, because `packages/sim/src` does not import JSON; the plan said "in data" and this is where the repo keeps its numbers. The Red-and-up row is the Redesign's and is not in the beta.
- **Slot rules, as pure functions:** `equipSeal` (free slot, earned, not already in; "full" changes nothing so the screen can ask for a swap), `swapSeal`, `removeSeal`, `normalizeSlots`. `normalizeLoadout` now also puts an unearned Strike or kata power back to its default, and drops unearned or repeated Seals and those past the belt's slots, from the end.
- **Types only for the rest of 4.1:** `SealFamilyId`, `SealRankDef`, `SealFamilyDef`, `StrikeDef`, `KataPowerDef` in `abilities.ts`. No data files yet (PB-02, PB-03, PB-04).
- **The seed:** `migrateLoadoutV2` / `seedLoadoutV2` fill a `loadoutV2: false` save once: newest earned Strike, Seals up to the belt's slots from the families earned first, kata null, and `showSlotNote` true only if Seals were seeded. Running it twice changes nothing. New profiles, and old saves that never played and picked nothing, start `loadoutV2: true`. `dismissSlotNote` clears the note flag.
- **The seed is not called yet.** There are no Seal families until PB-02, so calling it now would mark every old save done with no Seals seeded. `earnedPicks` gives an empty family list and empty kata list for now, so until then a Seal or kata pick normalizes away. PB-02 (families) and PB-03 (Strikes) call `seedLoadoutV2(profile, seedInputFor(training))` once they can supply the real lists. The tests run the seed with supplied lists.
- **`equipPick` (Fighting Style screen)** now keeps the Strike, kata and Seal slots when a Stance or Virtue is picked (one line); the screen itself is unchanged (PB-05).
- **Old tests:** the Loadout literals in five older test files gained the three new fields (`emptyLoadout()`); no assertion changed otherwise.


## PB-02 — Seal families, ranks and the Seal slots (2026-11-01)
- **A Seal is a family.** `content/abilities/seal-families.json` lists six: Escape (#1, #2, #4, #15), Counter (#3, #5, #6, #7, #10), Guard (#8, #9), Throw (#11, #12), Disarm (#13, #14), Lock (none), the plan's 4.3 map. That list is what PB-02 shipped. Jay later ruled that #4's real name is OPEN and its family is Advancing, not Escape. The file on disk still has the old Escape list until the Programmer adds Advancing. The 1.5-tile push is unchanged. Rank = the number of signed-off techniques in a family; the effects are the union of the signed-off ones, so the order they were signed in changes nothing. A family unlocks at its first signed-off technique. Names and kid text are S4 placeholders; the numbers are S4's, in data. The kid texts have no digits (the loader checks).
- **Which technique is which number:** the nth seal-kind entry in `training.abilities` (curriculum order, the same order `buildTraining` uses) is technique n. `signedOffTechniques` reads that.
- **`live` flag:** Throw and Lock are `live: false`. They cannot be equipped, give no effects and are not in `unlockedFamilies`. Throw is wired and waits for R-G2B-04; Lock has no ranks and is locked (plan 4.3). Turning one on is one flag plus its ranks' effects.
- **A student's Seals are now only the families in the Seal slots.** `characterSetup` = Strikes (still always on until PB-03) + the equipped families at the student's rank + gear. A profile with a null loadout therefore has no Seals (it used to get every unlocked Seal). There is no legacy fallback on purpose; the plan says to stop using "all unlocked Seals".
- **Interim, until PB-05 (the equip screen):** a student cannot pick Seals in the UI. Old saves get their slots from the seed (below); a brand-new profile has none until PB-05; a family earned after the seed is not auto-equipped. The Fighting Style screen's "always on" list now shows Strikes only.
- **The seed is wired.** `seedLoadout()` in `apps/client/src/game/student.ts` runs `seedLoadoutV2(profile, seedInputFor(training, abilities))` once for a `loadoutV2: false` save and writes it. It runs at boot (`main.ts`, after the grown-up's wipe) and again in `GameScene.create` (idempotent). Strikes and kata powers are still empty in the seed input until PB-03 and PB-04, and the seed runs once, so PB-03 must also fill the Strike slot for saves seeded here (a second step guarded by its own flag, or a Strike-only pass).
- **The effects follow S4's rank table, not the old ten Seals one-to-one.** For example Sharp Eyes' +1 window now rides on #15 (Escape), Create Distance's reflect on #8 (Guard), Disarm on #13, Steady Breath and Follow Through on #10 (Counter), Strong Block on #9. A yellow student who used to get all ten at once now gets only the families they equip, at their rank. The old `abilities.seals` list stays for the Trophy Case text and `training.abilities[].perk`; it no longer feeds `characterSetup`.
- **New effects (S4's), all in data:** `counterHits` (#1: 0.3 strength, 2 hits; #15 adds 1) lands extra hits after the Perfect Counter hit; `counterPush` (1.5 tiles away from the player, not for bosses, never into a wall); `reflectStaggers` (20 ticks after a reflected hit); `disarmAttacks` (2: the disarm lasts two swings, via `EnemyState.disarmLeft`). Strength stacks by the largest, hits add up. Existing effects (`strikeCostCut`, `staggerBonus`...) are reused.
- **Not in PB-02: #16 and #20.** They are Green seals in no family of the beta map. `strikeCost` already exists (`strikeCostCut` in `PlayerMods`), so #20 needs no new effect. A Strike-scoped `staggerBonus` for #16 does not exist and is not built. Both need an item once a Green family map exists (PB-09 or the Green/Redesign item). The unmerged G2B-10 branch (`origin/bot-content-g2b-10-seals-16-20`) is where their content sits.
- **Palm Heel (#7)** keeps the data amount 0.5; the old text said 25% and S4 says 0.25. PB-09 should settle which.
- **Golden fixture re-captured on purpose** (again for the reach trim) (`p-menu2-d-default-run.json`): the white3, yellow and green setups lose their Seal effects (a null loadout has none), and the rooted run changes (health, blocks, perfects, window). Every other run is byte-identical. The test header says so. G2B-01's golden commit (99cc8d25) touches the same file; whoever merges second re-captures with `captureGolden()` rather than resolving by hand.
- **Green is belt index 3** (0-based; the school's list is white, yellow, orange, green), `tier` 4, so `sealSlots(4)` is 3.
- **Tests:** two Seal tests in `abilities.test.ts` now equip the families they use (Counter on Yellow, Disarm on Green); the Disarm one allows half a point of rounding. The "no families yet" test in `p-prog-b-seal-slots.test.ts` and the "setup unchanged by seed" test in `p-prog-f-migration.test.ts` were rewritten for the new rules.


## PB-03 — The Strike slot; the two always-on Strike upgrades are retired (2026-11-01)
- **A Strike is a `StrikeDef`** in `content/abilities/strikes.json`: Spin Kick (default), Jumping Spins, Butterfly Flow. The default is what an empty Strike slot means. Spin Kick copies `COMBAT.strike` exactly (30 Focus, one 2.5 hit, reach 1.4, lunge 0.7, recovery 8) and a test keeps them equal, so default play is byte-for-byte today's Strike.
- **Earning:** kick combo n unlocks the StrikeDef with combo n (the nth kick-combo requirement in `training.abilities`, the same order as PB-02's technique numbers). Spin Kick needs none. `earnedStrikes` lists the others; `equipStrike` refuses a locked one and treats Spin Kick as "empty the slot".
- **Old id to new id, by combo number, stored as data (`legacyIds` in strikes.json):** `follow-up-kick` (old Spin Kick Finish, combo 1) -> `spin-kick`; `quick-combo` (old Butterfly Flow, combo 2) -> `jumping-spins`. `butterfly-flow` is new at combo 3 and has no old id. The old Butterfly Flow name is now Jumping Spins, because the old list's second entry was the combo-2 unlock. `normalizeLoadout` resolves old ids before checking what is earned.
- **Retired:** Spin Kick Finish's extra hit (`strikeExtraHit` 0.5) and Butterfly Flow's -8 Focus (`strikeCost`). `characterSetup` no longer applies the `strikes` list; its effects are only the Seals in the slots plus gear. The `strikeExtraHit` and `strikeCost` effect types stay in the engine (gear and Insights use them; #20 will).
- **The old `abilities.json` `strikes` list stays for one release:** it is the migration source and the Trophy Case's unlock words. Its two entries are renamed (Spin Kick, Jumping Spins) and their text no longer promises an always-on bonus. Remove it later with the legacy ids.
- **New fight mechanism:** a Strike has a list of hits; `delayTicks` counts from the button press. A hit with delay 0 lands at once, later hits go in `pendingStrikeHits` and land on the same enemy id (nothing happens if it is gone or defeated). Spin Kick has one hit at 0, so it takes the old path. `returnToStart` clears the queue.
- **Strike slot seed for saves PB-02 already seeded:** new profile flag `strikeSeeded`. `seedLoadoutV2` sets it. `seedStrikeSlot` (once, guarded by the flag) keeps a Strike already in the slot (old ids resolved) or else equips the newest earned one, or leaves it empty. A save with no flag reads as seeded only if it is fresh (never played, no loadout); a new profile is seeded. `seedLoadout()` in the client runs `seedStrikeSlot` for `loadoutV2` saves and writes the save once.
- **Placeholders:** Jumping Spins (0.7, 0.9, 1.1 at 0, 5, 10 ticks; recovery 14) and Butterfly Flow (2.8 at 6 ticks; recovery 14) follow the redesign's rules (all three Jumping Spins hits beat Spin Kick's one; Butterfly Flow hits harder and lands later) but are not balanced. PB-09 settles them. Every Strike costs 30 Focus.
- **Golden fixture re-captured on purpose:** the yellow and green setups lose `strikeExtraHit` and `strikeCost` (they had earned both upgrades), and every setup gains `strike` (Spin Kick). No profile in the golden has a Strike equipped, so every run is byte-identical. Header in `p-menu2-d-golden.test.ts` says so.
- **Who loses what:** a student who had both old upgrades no longer gets the extra hit or -8 Focus on every Strike. The seed gives them the newest earned Strike (Jumping Spins at combo 2, Butterfly Flow at combo 3) so the slot is not empty.
- **Interim until PB-05 (equip screen):** there is no way to equip a Strike in the UI. The Fighting Style "always on" row now shows the equipped Strike (Spin Kick when empty); its heading is now misleading and PB-05 replaces it. New profiles are `strikeSeeded` and stay on Spin Kick.
- **Tester's low notes (folded in):** (1) the stale empty text "Strikes and Seals you earn show up here." is now "Your Strike shows up here." in `fighting-style.json` and `gear-board.json`. (2) The Run tab row has the same empty text (new `alwaysEmpty` in `last-run.json`). (3) The stale "always on" comments in `HomeScene.ts` are fixed. (4) `familyRank` returns 0 for a family that is not live, so PB-05 can use it without `unlockedFamilies` and still not offer Throw or Lock. (5) **Golden runs never apply effects (pre-existing, not from PB-03):** `playRun` in `test/balance/bot.ts` (line 373) calls `createRunWorld(..., [], ...)`, so the golden runs use the setup's stats, stances and `strike` but not its `effects` list (Seals, gear). Only the golden's rooted case passes `setup.effects`. That is why dropping the two Strike effects changed the golden setups and no run, and why the golden cannot catch an effects change; the effect tests have to. No code change.
- **Heading:** the row is headed "Your Strike" (was "Always with you") in the Fighting Style, Gear and Run tab screens, since nothing is always on now. PB-05 replaces the row with the slots.
- **Follow-ups:** the Trophy Case has no entry for combo 3 (`abilities.strikes` has two perks), so Butterfly Flow shows as "coming later" there. #16 and #20 still have no family. The balance bot (`test/balance/bot.ts`) reads `COMBAT.strike` for reach and Focus, which is right while every Strike has reach 1.4 and costs 30.


## MENU-BAG-01 — The Bag screen: 6 x 4 slots a page (2026-11-02)
- **A full-screen Bag, not a bigger grid in the Gear tab.** At 667x375 the Gear tab's panel is about 345x277. The doll needs 102 px, so 6 columns of 44 px tiles cannot sit beside it, and the filter row, pager and four rows need about 304 px of height. The Bag screen covers the whole view, so the grid gets all of it. The Gear tab's own grid stays as it was, and a new **Bag** button (56x44) on its filter row opens the screen. (If you would rather have one bag view only, the Gear tab's grid can go and the doll screen keeps the rings, the Strike row and the Bag button. That is a bigger change, so it is not done here.)
- **Layout (`bagScreenLayout`, `ui/gearBoard.ts`).** Fixed 6 columns x 4 rows = 24 slots a page, at every size. A 44 header row holds ◀ Back (96 wide), the title (`Bag (n)`, or `Hands (n)` when filtered), the three slot filters (44 each, the same as the rings) and the ◀ dots ▶ pager (shown when there is more than one page). The grid starts at y=60 with 8 px padding and 8 px gaps. Tile width is the fit (about 101 at 667, capped at 104). Tile height is the fit (67 at 667x375, 73 at 844x390), capped at 76, and also capped so two rows end above a bottom sheet.
- **Sizes.** 667x375: 101 x 67. 844x390: 104 x 73. 932x430 and 1024x768: 104 x 76. Every tile and every header control is at least 44 x 44 (MIN_TAP); a test checks it at five sizes (also 568x320).
- **Empty slots are drawn.** Slots with no item show as faint outlines, so a short bag still shows the 6 x 4 shape. An empty bag shows the usual words over the grid ("Your bag is empty..." or the filter's line).
- **Tap to select, then Wear stays.** The tiles are the Gear tab's tiles (one shared `gearTile()`), and the sheet is the same `renderSheet` (Wear / Take off, Let go with its ask, Details). Rows 0 and 1 get the sheet at the bottom and rows 2 and 3 at the top (the sheet's own rule), and the tile heights are chosen so the picked tile is never covered; a test checks it for every slot. Tapping outside the sheet closes it.
- **Wear on this screen.** The wear flight goes to the doll's ring, which is not on this screen, so the picked tile gives one small pop instead (none with reduced motion), and the gold ✓ shows on it. Wearing never moves a tile.
- **Paging.** 24 a page. ◀ ▶ and dots as on the Gear tab. A filter goes back to page 1. Tests check that paging reaches every item once.
- **How it is built.** `bagOpen` flag and `renderBagLayer()` at the end of `renderPanel`, on its own container at depth 40 (above the tabs, below the Testing panel), so wear, take off, let go, filters and paging all just re-render. Back sets `bagOpen` false. The Legendary frame's icon is small at 67 px tall (the frame takes the room); it is the existing tile art, not changed.
- **Not done:** the Shop's Sell / Break down on the bag screen (R-SHOP, SHOP-BAGCAP-01) is not wired here; the screen has room in the sheet area when that item comes.
- **Tester note: Gear sheet and "Your Strike" at 667 wide.** The full-width sheet at the top is 172 px tall and the Strike label starts at 168, so it touched (375) or overlapped (320) the label. `gearSheetBox` now also returns `lift` (at most S2 = 8 px); the top sheet moves up into the panel's 10 px padding so the label is 4 px or more clear. A sheet at the bottom (picked tile in a low row) still covers the Strike row at 667; a 258 px panel has no room for both. The Bag screen is the way round that. DECIDE (Jay): drop the Gear tab's 2x2 grid for the Bag button only?
## G2B12-FIXES: the Green playthrough fixes (2026-11-02)
- **Door hint:** "The doors are open! / Pick one." is now one fixed pill at the top centre (16 px, own camera, kept clear of the HP bars and the room label), shown from `doorsOpen` until the room is left. It waits out the Insight picker and menus so it never sits over their title. It is not a floating popup any more, so it no longer fades or hides behind other text at 667x375. With one door: "The door is open!". No motion, so Reduced motion has nothing to change.
- **"▶ Video soon" removed from the Home path card** until a video exists. This replaces the earlier decision for a greyed "Video soon" (milestone 9). Bring the tag back when the video library is connected.
- **First-visit modals:** they were already one at a time (each card waits for the one before), but a first visit was five cards in a row. The Welcome Week "Okay!" card now waits for the second visit (`arrivalQueue.systemMayShow`); the first visit keeps Bow, Your Home Dojo, the class gift and Celebrations. DECIDE (Jay): if you want the longer chain back, change one line in `DojoScene.arrive`.
- **Favicon:** `assets/favicon.svg` plus a 32x32 `assets/favicon.ico`, linked in `index.html`. Placeholder art in code (dark tile, gold belt stripe); it needs Jay's OK before it stays. Not new art imports.
- **Fake student seed:** picking a profile on the hidden testing screen now runs `seedFakeStudent`. It raises the level to the profile's expected level (never lowers it; xp 0) and, for tier 2 and up with an empty bag, gives one Rare item per slot and wears them. It never touches a bag that has gear. Green (24 of 28 sign-offs): Level 30 and 3 worn Rares, was Level 1 and no gear. QA finding 4's design question (should a real Green arrive at Level 1?) stays with Jay; real saves are not changed.
- **Gear sheet and the "Your Strike" row:** when the item sheet would cover the Strike row (932x430), it starts right of the doll column (`gearSheetBox`), if that leaves it 280 px or more. Smaller panels (667, 844) keep the full-width sheet, which still covers the row until the sheet is closed.
- **Comments:** the leftover "Always with you" mentions in `lastRun.ts` and `HomeScene.ts` now say "Your Strike".

## LOOT-B3-01: Ember Kitchens drops are live (2026-11-02)
- `content/loot/drops.json` now has the five new `enemyDropChance` keys from `drafts/content/loot/LOOT-B3-01.json` (rates per #431): spark-sprite 0.025, doughling 0.02, dough-blob 0.07, ladle-lobber 0.07, rolling-pin 0.07. Brute (0.15) was already live. The brief said six keys; the draft has five new ones (six Ember enemies counting the brute). `chests` and the four live entries are unchanged. The `notes` line was reworded (it said "draft"). Drafts were read, not edited.
- Floor Keeper and Hearth Cook have no entry on purpose (the boss chest is their prize).
- Test `loot-b3-01.test.ts` proves the keys load, every Ember enemy (and a Blob's Doughlings) has a chance, and each of the five really drops gear at about its chance (6,000 kills each, within 4 sigma). Guardians drop nothing from the kill.
- Expected drops per run, from the #431 measurement: 4.61 on belt 3 vs 4.43 on belt 1 (1.04x). The balance bot never applies gear effects (`playRun` passes `[]`), so a drop cannot change a fight. `npm run balance` passes (3 files, 9 tests). Its numbers differ from my earlier baseline by noise-sized amounts (at most 3 of 200 wins), most likely because a drop now rolls a gear item and shifts the run's random stream, or because the baseline tree was not identical. I did not run a clean-main baseline to tell which, so I do not claim the table is unchanged.
### MENU-BAG-01 B1 follow-up — the Bag has its own page field (2026-11-02)
- Why: the Bag and the Gear tab shared `this.page`, and `renderGear` (drawn behind the Bag) clamps it to the Gear page count. At 1024x768 with more than 24 items the Gear tab has fewer pages than the Bag, so ▶ was reset on every redraw. The Bag now uses `bagPage`, with `bagPageCount` and `turnBagPage` in `gearBoard.ts` (pure, tested with 30 and 60 items).
- B1b: at 667x320 the picked row-1 tile sits under the sheet at either end. `sheetAtTop` now takes the end that hides less of the tile, so its top strip stays out and a tap there closes the sheet (tapped through to the closer). Not claimed: the whole tile is not clear at 667x320.
## C430-FIXES: the Content Designer's #430 trio (2026-11-02)
- **(a) Boss tag vs the buttons:** at 667x375 the Thunder Drum name and bar sat over Virtue. `placeBossTag` now also avoids the five action-button boxes (`buttonKeepOut`). `bossTagLayout` got a last-resort search over every spot on screen (cost: far from the boss, far from the top of the order) when sliding or dropping a rung still overlaps. It only runs when the old logic found nothing. DECIDE: when the buttons crowd the area, the tag can now sit a little away from the boss. It never sits over a button. Shots: 4 viewport/motion setups x 7 boss offsets, 0 button hits (`pass-fail.md`).
- **(b) Stationary enemies:** a new optional `stationary: true` on an enemy def. It requires `speed` 0 (or no `speed`); every other enemy still needs `speed` above 0. In `world.ts` a stationary enemy returns before any move, circle or path code. `drafts/content/enemies/` thunder-drum, sleepy-sentry and thorn-sprout now have `speed: 0` and `stationary: true` (was 0.01). DECIDE: that is three edits under `drafts/`, which the task required. River Watcher's 0.01 muddy-splash strength is not an enemy speed (a no-damage slow zone) and was left alone.
- **(c) Bellows Puff's push in the sim:** a def with `push: { damage: 0, intoHazard: false, distanceTiles? }` now slides the player on a Hit by `distanceTiles` (default `COMBAT.enemyPushTiles` = 1.5), away from the Puff, in 0.1-tile steps, stopping at a wall. The slide clears any walk path and emits `{kind:'push'}`. No damage, no combo reset, no counter-miss note. A Block takes 0 and does not slide; Perfect Counter still counters; blockReflect does not apply to a push (nothing to reflect). The loader refuses `damage` above 0 or `intoHazard: true` (the sim has no hazards or ledges). DECIDE: 1.5 tiles is a new constant, a guess. Change `COMBAT.enemyPushTiles` or the def's `distanceTiles`.
- **Puff balance finding:** with the push modelled, a Puff room (w-bamboo-hall with all enemies Puffs, belt 1, 100 Health) costs the player 0 Health in every skill/stance. Before, with the push dropped, it was a hit-and-take-damage enemy. The push costs only time and position now. If a Puff should be a threat, give it a real number (reach, speed, a second attack) or a hazard; the numbers in the Puff def (`power`, `health`) no longer matter in the sim. See `test/balance/puff-push.test.ts` (gated by BALANCE=1) and the Delivery Note.
- **Follow-up (NEXT):** no client visual or sound for the `push` event yet; the player just slides.
### ZAPKITE-ZIGZAG: the Zap Kite's zig-zag lane (2026-11-02)
- What: a baked `dash-zigzag` shape (glow, fill, edge, 576 x 288 px) in `incoming-art/dash-telegraph`, built by `build_dash_telegraph.py` from `source/zigzag.json`. It is rotated like the lane. Not imported into the game.
- Why a JSON beside the art: the Zap Kite is still a draft (`drafts/content/enemies/zap-kite.json`, reach 3.0, areaRadius 0.6) and the dash art is not imported, so there is no game content to read yet. When the Zap Kite is imported, align the numbers to its enemy data.
- Manager's #444 decisions: the art shows the TRUE hit capsule, and the drawn path stays inside the hit lane. The sim hits every point within areaRadius of the segment from the enemy to enemy + reach (`flaggedLaneOn`, `attackBox`), so the capsule is 2 x 0.6 = 1.2 wide and 3.0 + 2 x 0.6 = 4.2 long (round ends). `length` is now 4.2 and `width` 1.2; the lane's middle is `reach / 2` = 1.5 tiles in front of the enemy (the preview places it that way).
- Clamp: `strokeWidth` (0.5) is the band's thickness. The builder clamps `amplitude` to (width - strokeWidth - 2 x the 0.023 outline) / 2, so the whole path, stroke and outline included, fits in the 1.2 width; 0.3 is the largest that fits. Turns 2 -> 4: a thinner band lets four corners read again (a plain S-bend with a 0.5 band looked like a ribbon). The drawn path is 4.2 long including its round ends; the band's ends are rounder and smaller than the hit capsule's (radius 0.25, not 0.6), so they sit just inside it. DECIDE: if kids should see the whole 1.2 wide hit area, not only the zig-zag inside it, add a faint capsule under the zig-zag later.
- No game code, content or balance change. The other three shapes' PNGs are byte-for-byte the same after the rebuild.
- Test: `zapkite-zigzag.test.ts` (7): the data is sane and equals the draft Zap Kite's capsule (4.2 x 1.2); the three layers have the size the data asks for; every drawn pixel of fill and edge lies inside the capsule; the path swings to both sides and runs the full 4.2; no pixel is red.

## GUARD-SCALE-01: bigger Guardians (2026-11-02)
- **Rule:** a Guardian (any enemy with `boss: true`) draws, collides and reaches `guardianScale` times its old size: 1.5x. The Stone Giant and the Lost Lightbearer use 1.75x. All three numbers, and the camera zoom, live in `content/settings/guardian-scale.json` (`guardianScale`, `bigGuardians` by enemy id, `bossZoom`). No factor is written in code (a test greps for 1.5 and 1.75 in the loader and the enemy code). The loader (`guardScale.ts`) refuses numbers outside 1 to 2.
- **What scales:** `radius` (so the hitbox, body block and Strike target), and every attack's `areaRadius` (x scale), `reach` and `startRange` (plus the extra radius), in both `attacks` and `challenge.attacks`. `maxHealth`, `power`, speed and tick timings are unchanged.
- **Ranged reach keeps the gap from the Guardian's edge.** A literal x1.5 on `reach` would start a shockwave 1.5x farther out than its Guardian's edge, off the screen at 667x375. So `reach` and `startRange` grow by the extra body radius (`radius*(scale-1)`), and `areaRadius` is multiplied by the scale: the gap from the new body edge to where the attack starts stays what it was. A sweep centred on the Guardian stays centred. Floor Keeper: radius 0.85 to 1.275; sweep area 2.1 to 3.15; slam reach 1.1 to 1.525.
- **Room to dodge at 667x375 (13.33 x 7.5 tiles in a Guardian room, with the held 0.9 zoom; the check itself uses the tighter 12 x 6.75 normal view):** the farthest a player can get out of a red circle inside the view was 1.25 tiles (Floor Keeper) and 1.22 (Hearth Cook); it is now 1.79. A Dash is 2.5 tiles, so one Dash always clears it. The biggest circle is the Keeper's sweep, 6.3 tiles across, under the 6.75-tile view height; the strip beside it is at least 2.5 wide. The model is player-centred and ignores walls and the Guardian's body. All six supported screen sizes pass. `SIM_VIEW` (the fixed Challenge fairness view) is unchanged.
- **Zoom-out:** the first time a living Guardian walks into the camera's view (600 ms after the room starts), the camera eases out to 0.8x (450 ms), holds (700 ms), eases back (650 ms), once per room. Reduced motion on: no zoom at all (`bossZoomPlan` returns null). Cosmetic only; it does not change the sim or `SIM_VIEW`.
- **Held room zoom (placeholder), decided by the Manager 2026-11-02:** every Guardian room holds a permanent camera zoom of `bossRoomZoom.zoom` (0.9 in the data, `placeholder: true`, so Jay can pick the final number). It is a fixed camera size, not motion, so it applies with Reduced motion on too. The pull-back's 0.8 is the total (see the QA fixes below), not 0.8 on top of 0.9. At 667x375 the view is 13.3 x 7.5 tiles and the Hearth Cook's and Floor Keeper's heads clear the top HUD bars (shots in /workspace/shots/guard-scale-01). It is client only: `SIM_VIEW`, and so the Challenge fairness gate, is unchanged.
- **Reach trim, decided by the Manager 2026-11-02:** the body stays at the full 1.5x. `reachGrowth` (0 to 1, in the data) says how much of the extra body radius `reach` and `startRange` take: 0.5 now (was the full 1). `attackGrowth` (circle size) stays 1, so the red circle matches the picture. Why: with full reach, B5 belt 4 read 45.3 against the 46.0 gate (main's own number was 46.0). Belt 4 by setting (B5 only, same 150 seeds, no gate or seed change): reachGrowth 1 = 45.3, 0.5 = 46.0, 0.25 = 44.7, 0 = 46.0; attackGrowth makes no difference to belt 4 (1, 0.5, 0 all the same at reach 0). So there is no setting above 46.0: belt 4 sits exactly on the gate, as it did on main. 0.5 keeps half the old gap from the Guardian's edge.
- **Known look issue (now fixed by the room zoom):** the Guardian's head used to pass behind the top HUD bars at 667x375.
- **Not live yet:** the Stone Giant and Lost Lightbearer have no enemy files. Their 1.75 entries sit in data by id and apply the day those enemies exist.
- **Golden fixture re-captured on purpose** (`p-menu2-d-default-run.json`; header note in the test). Only the boss rooms (`keepers-hall`, `w-keepers-hall`) changed in each run; every setup is identical.
- **Noisy test:** the "holding Strike costs less Health" total in `r-challenge-p5` now uses 300 seeds (was 60). At 60 seeds the bigger Keeper's damage flipped it from 94658 to 94707 (noise: on main the gap was 0.2%). At 300 seeds, on 481566 vs off 483377.
- **Balance:** see the Delivery Note on the PR; Guardian rooms cost the kid bot more Health, and the B5 belt-4 gate is on the edge.
### START-LEVEL-PIN: tests that pin the start-level rule (2026-11-02)
- Jay's rule: a new student starts at Level 1 with 0 XP whatever the belt, even with a belt entry; real check-offs start active; level comes only from in-game XP.
- Main already behaved this way (the start-level check after #428 found no conflict), so this is a test-only PR: `packages/sim/test/start-level-pin.test.ts` (8 tests). No src, content or balance change.
- Checked the tests bite: setting the new-profile level to 5 fails 6 of 8; making a belt entry set a level fails 1.
### START-LEVEL-PIN-GAPS: two surviving mutants killed, one test fixed (2026-11-02)
- The Tester's mutation run on #445 found two mutants of the start-level rule that survived: an old full-shape save (no level or XP, runs played) loading above Level 1 or with XP, and feed sign-offs being ignored. Two tests added to `start-level-pin.test.ts` (8 to 10).
- The old "applying a belt entry only changes the feed, never the profile" test could not fail (the profile was never passed to anything). It now records the entry on the profile, applies it to the feed, builds the training and calls `gainXp(p, training, 0)`, then checks the profile is byte-for-byte the same and Level 1 / 0 XP.
- Each new or fixed test fails under its mutant (old save to 1 + runsPlayed, old save with 5 XP, sign-offs ignored, `gainXp` lifting the level to the belt, `gainXp` adding XP at 0). Test-only; no src, content or balance change.
### J27-APPLY: real technique names in live content (2026-11-08)
- Applied the 12 `live: true` renames from `drafts/content/abilities/J27-seal-renames.json`, matched by id or technique (never by position). Each has the new name in `name` and the old one in `altName`. In abilities.json, seals off-balance -> Double Punch, sweep -> Back Fist, create-distance -> Palm Heel, follow-through -> Double Knifehand Block, and strike quick-combo -> Jumping Spin Kicks. In strikes.json, jumping-spins -> Jumping Spin Kicks and butterfly-flow -> Butterfly Kick. In seal-families.json, escape #1 -> Double Punch, counter #3 -> Back Fist, counter #10 -> Double Knifehand Block, throw #11 -> Osotogari and disarm #13 -> Inside Kick. No ids, texts or effects changed.
- Not applied: `familyMoves` (applyNow false). #4 Steady Breath stays in Escape, with its name OPEN and its effect unchanged. Every OPEN item is untouched, and so are the 29 draft (`live: false`) renames, which wait for their drafts to ship.
- #16's kid line ("Quick low hammer fist, then high back fist.") is already in the J27 file. #16 is not in content/ yet (it is a draft), so there is nothing live to set.
- `check-j27-seal-names.py` is a pre-apply check. After the apply, its only findings (16) are "altName must be / is not the current name", because the current name is now the new one. Every other check passes.
### G2B-04: Throw (thrown state, counterThrow, downBonus) and the Lock caps (2026-11-08)
- **Thrown state:** a new enemy mode `thrown`. A Perfect Counter with Outside Reap (#11, `counterThrow` 30) on a throwable enemy tumbles it `COMBAT.counter.throwTumbleTiles` (1) away from the player (stopped by walls) and keeps it down 30 ticks: no moving, no wind-up, then back to chase. Event `{kind:'thrown'}`. The client draws it like a stagger for now (no tumble art yet).
- **Who:** `throwable: true` in content (brute.json, swarmer.json). The enemy loader refuses `throwable` on a Guardian; `canThrow` also refuses bosses and elites. Every other enemy is staggered as before.
- **Reap and Finish (#12, `downBonus` 0.25):** +25% damage against a thrown enemy. A thrown enemy is not "pressed", so staggerBonus does not also apply (matches R-G2B-balance-check section G: Throw package 4.0 then 4.5 basic-hit units).
- **Throw is live** (numbers are the S4 ones from R-G2B-seal-families-16-40.md). **Lock stays `live: false`:** it has no ranks yet (#17 Arm Bar is R-G2B-09) and the loader does not allow a live family with no ranks.
- **Lock caps (Manager, 2026-11-02):** the hold after a Perfect Counter (stagger 20 + Counter #6's +10 + any later Lock rank) caps at `COMBAT.counter.holdCapTicks` = 24, so Arm Wrap now holds 24 ticks, not 30. The Seals' staggerBonus together caps at `COMBAT.counter.sealStaggerBonusCap` = +20% (`capSealEffects`). The Press the Advantage Insight (+30%, its card text says 30%) is not a Seal and is not capped.
- Steady Hold (#37) now belongs to Counter, not Lock (Jay, Nov 8). Lock's future ranks (R-G2B-09 and later) leave it out; no rank is built here.
- **Knock-down look (Manager addition):** a thrown enemy's existing sprite turns (no new art). It tumbles one full turn plus a quarter over the 1-tile slide (350 ms), lies on its side for the rest of the 30 ticks, then eases back up (220 ms). Only the art turns; the health bar stays upright. Reduced motion: no tumble and no slide; it snaps to lying down and snaps back up. Numbers are in `apps/client/src/ui/thrownPose.ts` (look only, not tuning).
- **Throw card text:** the Trophy Case Throw card (abilities.json `throw`) said "Great Counter hits are 25% stronger." It now reads "A Great Counter knocks a big or fast foe down. Hit it while it rests!"
### BF-ORANGE-UNLOCK: Butterfly Flow unlocks at Orange (2026-11-08)
- Butterfly Flow is kick combo 3, learned at Orange (docs/curriculum.md, Kick combos; Jay approved it at #3 in R-PROGRESSION-BETA). Main counted the student's strike-type abilities by position, so the Orange kick showed up as the 2nd entry and Butterfly Flow came at Green.
- Root fix: each Strike in `content/abilities/strikes.json` now names its `belt` (white, yellow, orange), the loader requires it, and `earnedStrikes` matches a signed-off kick requirement by belt instead of by list position (`signedOffCombos` became `signedOffKickBelts`).
- Tests check the mapping against docs/curriculum.md and every fixture school, and walk the belts: White none, Yellow Jumping Spins, Orange Butterfly Flow once its kick combo is signed off, Green and up both.
### Jay's decisions recorded (2026-11-08, via the Manager)
- J19: Hook Kick (#5) reaches around the guard, so it counts as a guard break (option A).
- J16: Ember Knight is added as a 5th form shift. The final boss gets 3 forms, shifts at 33% Health, and is invulnerable during the shift glow.
- J10: WAFU approved the music for use by other dojos.
- J21 (partial): self-defense #4, Drive Back, is in the Advancing family.
- J27: callouts use the real technique names. The Content Designer will send the list.
### Jay's decisions, Nov 8 (docs only; nothing built ahead of the Planner's PR)
- Real dojo technique names only, no made-up game names.
- J20: the kick combo shows as "Hook Kick".
- #4 Drive Back pushes an enemy back.
- Steady Hold (#37) moves from the Lock family to Counter. Lock's planned ranks no longer include #37 (G2B-04 adds no Lock ranks; Lock stays off until #17 Arm Bar).
- J26 (placeholders until playtest): test a fight zoom of about 15%; "GREAT!" shows smaller after the first one in each room; vibration is light and on by default, with an off switch.

## Self-defense #4: the name is OPEN, the family is Advancing (2026-11-08)
- Jay ruled the real name of self-defense #4 is OPEN. Advancing is the family, not the name. OPEN is not in the Escape family.
- The in-game effect stays a 1.5-tile push (`counterPush`). PR #453 already measured that distance and kept it.
- `content/abilities/seal-families.json` still lists technique 4 under Escape, under the old game name Drive Back. The Programmer adds an Advancing family and moves #4 onto it. This note does not edit that file. OPEN is the only confirmed member so far.
- The plan is in `drafts/planning/R-G2B-seal-families-16-40.md` and `drafts/planning/power-and-progression-redesign.md`.
### GUARD-SCALE-01 QA fixes (2026-11-08, from the Manager)
- **(a) The dip no longer stacks:** `bossZoom.zoomTo` (0.8) is now the total camera zoom at the bottom of the dip. `bossZoomPlan` takes the held room zoom and returns the share of it to tween to (0.8 / 0.9 = 0.889), so the camera goes 0.9 -> 0.80 -> 0.9, not down to 0.72.
- **(b) Reduced motion:** unchanged in effect and now pinned by a test: no dip tween at all, the camera is at the held 0.9 from the first frame (the held zoom is a fixed camera size, not motion).
- **(c, d) North wall and the HUD:** in a Guardian room the camera limits now allow enough strip above the north wall (`bossHeadroom`) that the room's biggest Guardian, with its centre as high as it can go (one wall tile + its radius: knockback, a dash-past or its spawn), is drawn whole with its head and health bar at least 4 points below the HUD bars (56 points). It is worked out at the current zoom on every camera update. When a living Guardian near the player is that high, the camera is also lifted above the player (`frameBoss`, eased, never so far that the player has less than 1.5 tiles below them) so the head sits at least 8 points under the bars, which also holds during the dip at 667x375 (the Keeper's crown stays off the energy bar). Probe: settled head top 57-65 points (bars end at 56) at 667x375, 844x390 and 1024x768, Reduced motion on and off; the eased lift takes up to about 250 ms to catch up after a sudden jump (seen only with the probe's teleport). Rooms without a Guardian keep the 1.1-tile strip. Client only; no sim, SIM_VIEW or balance change.
- DECIDE: when the player is near the north wall of a Guardian room the camera can now show a little more dark strip above the wall (up to about 2 tiles) than before.
### J27-APPLY: Advancing family (2026-11-09, Manager's note)
- New live family `advancing` in seal-families.json (text from drafts seal-families-text.json). Technique #4 moved from Escape to Advancing, with its effect unchanged (`counterPush` 1.5). Its name is still OPEN, so the rank shows the neutral label "Self-Defense #4" until Jay names it. "Drive Back" is retired: it was removed from moves-text.json (`gameName` null, family advancing) and from the world.ts comment. The loader now knows the `advancing` id, so there are seven families.
- check-j27-seal-names.py is a pre-apply check. Its familyMoves step looks for #4 under Escape and now reports "not found" (2), on top of the 16 altName findings. Nothing else fails.

## PB-05: Fighting Style slot cards (2026-11-11)
Children pick the Strikes, Seals and Kata they have earned from the Fighting Style screen, on a landscape phone, without a change to balance or the school curriculum.
- **Five slot kinds.** Stance, Virtue, Strike, Kata, and one card per Seal slot (2 at White and Yellow, 3 at Orange). White and Yellow also show one quiet locked card named with the belt that opens the third slot (Orange Belt on this school). The old "Your Strike" row on this screen is the Strike card now. Gear and Last run still show their Strike row. Trophy Case cubbies are unchanged.
- **Tap a card, then a pick.** A free Seal slot fills. When every Seal slot is full, the screen asks "Swap with which one?" and the next tap on a Seal card swaps. Cancel is one tap. Take out removes a Seal. Nothing is swapped silently.
- **Names.** The screen uses the live family and Strike names (J27). The older labels in the copied `seal-families-text.json` are not shown. #4 still reads "Self-Defense #4" until Jay names it. That is the one digit on this screen; the new sentences have none. The Seal line is "{family} Seal: {name}" with no rank number, so it stays inside the no-numbers rule (D6).
- **Advancing.** The push (`counterPush` 1.5) still applies only when Advancing is in a Seal slot. Yellow's #4 is catch-up and not signed off, so Advancing is not offered there. Orange has it signed off and can equip it.
- **Kata is a placeholder.** A signed-off kata can be chosen. The card says "Power coming soon". The choice is saved and does not change a fight. No kata power was invented.
- **Lock** shows "Coming later" and cannot be equipped.
- **New dots.** The first visit marks what the student already has, so old unlocks do not all light up. A pick earned after that shows a soft dot on its card until the card is opened. With Reduced motion on, the dot does not pulse. There is no tray slide.
- **Help.** The six lines from `fighting-style-help.json` show once each, one per visit, in session order. A line that yields to a same-visit tip waits and is not marked seen. Those tips are not built yet (PB-13), so nothing yields today.
- **Art.** The eight approved pictures from `incoming-art/icons-slots/sprites/` are in `assets/art/slot-icons/`. Escape, Throw and Advancing have no picture, so those cards use a plain disc. No new art was drawn.
- **Green belt HUD (reported, not changed).** A seeded green profile starts in Beginner's Stance on the fight HUD even though Open Leg, Front, Fighting and Horse are signed off. The equipped Stance is the default (nothing chosen). The earned stances are in the tray. Choosing one is two taps and then the fight starts in it. The seed does not auto-equip a Stance, and this change does not either.
- **DECIDE:** Seal cards are labeled "Seal", not "Seal 1", so the screen shows no slot numbers. The belt name on the locked card tells which slot is later.
- **Phone check follow-up.** The open card stays on the dark wood with a gold outline. A light gold fill put the words under 4.5:1. The tray uses the full width, with the line on its own row, so three picks fit on a page. A pick on the next page is one arrow, which keeps equipping inside three taps once the arrow counts. The cards sit 4 px in from the row so the outline stays at least 8 px inside the panel.
- **QA entry (2026-11-11).** The Training Board draws a Testing button under Practice room. One ordinary click opens the existing fixture screen. Five taps on the title still open it too. A beta build does not draw the button, and `openTesting` returns before the screen is built, so that entry cannot open it there. No profile API, no balance change, and nothing is auto-equipped.
- **Switch contrast (2026-11-11).** The selected Fighting Style half was white on gold `#a8703f`, measured 4.15:1. That half now uses the wood frame brown. Glyph pixels read `#ffffff` on `#885838`, 6.00:1, at 844×390 and 667×375. The gold outline still marks the selected half. Got it uses the same brown, so its white label clears 4.5 as well. Cancel and Take out keep a 72×44 tap target at both sizes. The painted face is shorter than that target.
- **Slot note (2026-11-11).** A row of its own for the one-time note was drawn past the wood on a phone (content bounds 7 px outside the frame at 667). The note now shares the line under the cards, so it stays in the panel. While it is up, the first help line waits and is not marked seen. Crowding is the painted share of the inner board, not the box around the outermost objects (that box counted the empty wood and read 85.9% / 88.6%). Painted share with the note up is 41.6% at 844 and 48.9% at 667. The frame-to-content gap is 12 px.
- **QA fixes (2026-11-14).** The Testing button moved beside Practice room (96 wide, 44 tall; Practice room keeps the rest of the row). Its own row had squeezed the next-step card to about 11 pt at 375 tall. A beta build draws no Testing button, and Practice room keeps the full row there. The Testing screen gets an "Old save (show slot note again)" row. It sets `loadoutV2` and `strikeSeeded` back to false, clears the Fighting Style seen and help lists (an old save has none), saves, and calls the same `seedLoadout` the game runs at start. The note shows only when the student has Seals (Orange). It is a row inside the fixture screen, so a beta build cannot reach it. Picks already in the loadout are kept, as the real seed keeps them.
## G2B-31: Manager-requested replacement of D4's Endless no-cap (2026-11-10, unpublished)

Manager reports Jay approved on Nov 10: “Yes, cap endless at floor 13 like the Tester suggests.” This is the Manager-requested decision text for replacing D4. Prepared for Manager review and publication; unpublished. This entry does not assert independently verified Jay approval. The Manager owns recording the D4 replacement. There is no need to ask Jay again.

- **Replacement rule:** Guided and Standard Endless still rise at +3% per floor, then the scale stops at floor 13 (×1.4685, written as ×1.47). Challenge Endless stays at the existing Summit baseline, with no further +3% floor scaling. Floors can continue past 13; only the scale is capped. The active Challenge baseline is not ×1.5.
- **Replaces:** D4 (R-BAL-9c, 2026-10-24), which kept +3% per floor with no cap and dropped the R-BAL-6 soft cap. The no-cap call is no longer the active recommendation in this entry. The Manager owns recording this replacement.
- **Conflict with D5:** the R-BAL-9c log still records D5 as Challenge ×1.5 enemy Health and Power (2026-10-24). The current `bot-manager` board records Q-CHALLENGE as done (Oct 27): new attack patterns instead of bigger numbers, plan #363 / #369. The same board's G2B-18 Manager note (Nov 1) says the Manager dropped D5 (Challenge ×1.5), per that Oct 27 call. `drafts/planning/R-CHALLENGE-PATTERNS.md` records the same plan. This entry cites those Manager-recorded sources; it does not assert an independently verified Jay quote. Live runtime, read-only on `main` `1b07659f`: `DIFFICULTY.challenge.enemyPowerScale` is 1; Health is not multiplied by difficulty.
- **Why:** Guided and Standard pass every checked cell through floor 13 and fail at 14. Challenge Endless is frozen at the existing Summit baseline so it does not stack +3% per floor. The older “Challenge already on the edge at floor 0” finding used the dropped ×1.5 multiplier and is not a check of the live Challenge baseline.
- **Evidence:** Guided and Standard rows in the table below are the current floor-13 cap evidence. Challenge rows are a historical check that used D5 ×1.5; they are not a pass/fail result for the live Challenge baseline, and this entry does not claim that every current Challenge tier passes. Boss beat = Lost Lightbearer hits-to-beat; swarm KO = Storm Wisp hits-to-KO the player. Bands: boss 40–80; swarm KO at least 12.

| Skill | Diff | Scale used | Boss beat | Swarm KO | Result |
|---|---|---|---|---|---|
| weak | Guided | ×1.4685 | 73 | 16 | **PASS** |
| weak | Standard | ×1.4685 | 73 | 12 | **PASS** |
| weak | Challenge | ×1.00 (historical D5 ×1.5) | 75 | 12 | historical only |
| typical | Guided | ×1.4685 | 73 | 20 | **PASS** |
| typical | Standard | ×1.4685 | 73 | 15 | **PASS** |
| typical | Challenge | ×1.00 (historical D5 ×1.5) | 75 | 15 | historical only |
| strong | Guided | ×1.4685 | 78 | 22 | **PASS** |
| strong | Standard | ×1.4685 | 78 | 17 | **PASS** |
| strong | Challenge | ×1.00 (historical D5 ×1.5) | 80 | 16 | historical only |

The six Guided/Standard cells PASS at ×1.4685. The three Challenge cells are a historical ×1.5 check only and are not a live-baseline result. Source note checkout `dc926cb5`. Guided/Standard artist, config and enemy inputs are unchanged on current main (`1b07659f`).
- **Coverage and gaps:** Endless unlocks at Black belt, after launch (core-design §13), so only Black was checked. The three model students are playsOnly / typical / trainsMore (labeled weak / typical / strong in the note), on Guided, Standard and Challenge. The kid, newer, careful and masher playstyle bots were not run. The check is hits-to-beat and hits-to-KO only; there is no full-run win-rate sim (`playRun` is not modelled for Endless rooms). The note says the Guided/Standard cap search used the full Black cast; the printed table shows the binding pair (Lost Lightbearer, Storm Wisp). Live Challenge (Power ×1, Health unscaled, patterns) was not re-measured, so this entry does not claim that current Challenge tiers pass. The planning script `drafts/planning/r-g2b-balance-check.py` still hardcodes `CHALLENGE = 1.5`; that script was not edited in this correction. No new tuning numbers are introduced here.
- **Not edited in this docs change:** `docs/work-board.md` (R-BAL-1, R-BAL-6), `docs/core-design.md` §12 ("no ceiling" / "each floor is about 3% stronger"), `drafts/content/enemies/bestiary-plan.md` and `.json`, and `drafts/planning/balance-research.md`, which still state the old no-cap wording. Update them when the Manager publishes the D4 replacement. This change does not edit game code or `docs/work-board.md`.
- **After the Manager records this replacement:** Programmer applies `scale = min(1.03^f, 1.03^13)` on Guided/Standard. Challenge uses `scale = 1.0` at the existing Summit baseline, with no further floor scaling and no ×1.5.

## OV-B1: Sensei's Pick (2026-11-14)
- **Approved by the Manager:** the plan as written, without the "try it" fight. The swap line names the Seal that came out.
- **When it rests a Seal:** the first Seal card (the oldest pick) rests, the new one goes last. Only the newest new Kick goes in; older new Kicks say "ready".
- **Old saves:** `picksKnown` starts empty (`null`); the first check records what is earned and moves nothing.
- **Switch words:** "Sensei's Pick: On/Off" is Programmer wording; OV-C2 and OV-L1 had none. Content Designer may replace it in `content/abilities/fighting-style.json`.
- **Lesson:** `lesson-sensei-pick` is a fading follow-up and not on the Lesson Scroll, because it has no practice line. It skips the session limit so it shows with the first pick.
- **Switch hidden on Guided** and while the slot note shows, so the row stays clear.

## OV-B7: Grown-up belt fix (2026-11-14)

- **Gate:** no change. The sum question stays, with no PIN, and the belt screen is only reachable through it.
- **How low a fix can go:** down to the feed's own belt and stripes. A fix replaces the saved entry (`fixBeltEntry`); an entry at or below the feed is dropped.
- **After a lower fix:** `seen` is set to the new progress, so a later raise back to the old belt isn't a surprise promotion and the lower belt plays no moment.
- **Level after a lower fix (Manager):** the stored level and XP are kept; the game only shows and plays the level capped by the belt. `gainXp` no longer clears XP when the stored level is above the cap, so nothing is lost if the belt is raised again.
- **Words:** from OV-C2 with the OV-L1 changes ("Keep {belt}", "Your belt was updated."). The new save-confirm line "Save {entry}? If it is wrong, a grown-up can fix it here." is Programmer wording built from OV-C2; the Content Designer may replace it in `content/settings/belt-entry.json`.
## OV-B5: Dojo Blessing counted in runs (2026-11-14)

- **Old saves (Manager OK):** the first check gives a save that has had any class 5 runs once, quietly, with no card. Long histories never flood it.
- **Run-out (Manager OK):** no "Blessing ended" line, so there's no loss message (OV-L1).
- **When a run is used:** at the start of a counted run, so XP and loot use the run's own `blessed` flag. Test-link runs and the tutorial floor don't use one.
- **Class dates:** one class per date (YYYY-MM-DD), same as class pieces. The 48-hour window and `BLESSING.hours` are gone.

## OV-B3: Ages 6–9 start on Guided (2026-11-14)

- **Jay (Nov 14, question 9 A):** ages 6–9 start on Guided. This replaces the Oct 24 call of no age-based Guided default.
- **Which ages:** a content list, `guidedStartAgeBands` in `content/settings/difficulty.json`, so another dojo can change it without code.
- **Old saves:** only a profile with no difficulty yet gets the start pick (`settleDifficulty`), so nobody's saved choice changes.
- **"One tap away":** the existing Settings chooser (Settings, then Steady). No new button.

## OV-FX1: Dojo stuck after Settings during the arrival (2026-11-14)

- **Root cause:** the top row stays drawn from `play` while the bow and arrival run in mode `arriving`. A screen opened then saves `arriving` as its way back; if the arrival ends first, closing the screen restores `arriving` and nothing ends it.
- **Fix:** a Dojo button only acts in the mode it was drawn for (`button()`), so no screen can open during the arrival. The row stays on screen, so nothing jumps. Hiding it with `renderUi()` was rejected: that would wipe the one-time difficulty line drawn on entry.
- **Music/Sound:** the − and + width floor is `MIN_TAP` (44), not 36.

## OV-B6: 12 Power-ups (2026-11-14, OV-P5 retune 2026-11-15)

- **OV-P5 (#511):** the pool is 12. Wind Step is dropped and six numbers move (Press 0.4, Shield Breaker 12, Double Strike 0.3, Warm Up 60, Swift Strikes 7, Iron Block 0.12). The `comboSpeed` effect type and the Wind Step icon stay (no card uses them), so nothing about effects or art changes. Saved runs never store the pool, so an old save simply stops being offered Wind Step.
- **P5 bot checks:** they test the bot's answer to a pattern, not the cards, so they keep the 9-card pool they were measured on, numbers and all, in a test file instead of filtering the live pool.

- **Cards and numbers:** the 4 that passed in R-POWERUPS-15 (`drafts/planning/R-POWERUPS-15-data.json`), with the OV-C1 names and text. Existing effect types only.
- **Caps:** the `insight-budget` CAPS rows are the OV-P1 numbers. Quiet Mind's cap moves from the old placeholder's 0.15 to 0.25, the number R-POWERUPS-15 measured and the 13-card `BALANCE=1` run passed.
- **Placeholders gone:** the real Calm Breath and Steady Start ids are in the content, so the sim's stand-in cards and the "Virtue has fewer than 2 cards" exception are deleted.
- **Rename:** families `rooted` and `flowing` are now `guard` and `speed` (R-POWERUPS-15 section 5, Manager OK). No save stores a family, so no save change is needed.
- **Icons:** the 4 #485 icons go into the existing `icons` pack through `tools/art-import` (1x only; the game draws them at 44 px).
## PB-04: kata power slot (2026-11-15)

- **File:** `content/abilities/kata-powers.json`, not `content/katas/powers.json` as the plan says. Four loaders read every `content/katas/*.json` file as a kata card, so a powers file there would break them. It sits next to `strikes.json` and `seal-families.json`.
- **Passive (Manager, Nov 15):** always-on stat types only: powerScale, attackSpeed, blockCut, focusGain, startFocus, strikeCost, counterWindow. Nothing that fires on an event. The list is `PASSIVE_EFFECTS` in `effects.ts`. The loader and `p-prog-e` both read it, so PB-11's real powers are checked against it.
- **Damage cap:** checked when the data loads (`loadKataPowers`). The biggest Stance `powerScale` plus the power's `powerScale` must be at most `STANCE_POWER_CAP` (0.12). Data over the cap fails to load and is never clipped in a fight.
- **Earning:** each power names its kata's curriculum requirement (`requirement`), so the sim doesn't need the kata files. A test checks it matches `content/katas`.
- **Old saves:** PB-05 saved the kata id in `loadout.kata`. `resolveKataPowerId` maps it to that kata's power, and the seen list maps the same way, so the New dot doesn't come back.

## LP-B1: one Path screen (2026-11-15)

- **Layout A (Manager, Nov 15):** Home opens on the Path, with a Board button. The Board keeps three tabs: Last run, Gear, Abilities.
- **After a run or knockout:** Home opens on the Board, so the Last run results and celebrations show where they always did. Every other visit opens on the Path.
- **Code:** sim `myPath.ts` (`pathView`: tiers, class step, game step); `goals.ts` and `GoalsCard.ts` deleted. The file is not `path.ts` because that name is the pathfinding module.
- **Intro once:** `pathIntroSeen` replaces `goalsShownOn`. Old saves with runs get the intro; new profiles start with it seen.
- **No art imported:** the Tower, Gate and cards are drawn with the existing frame and button helpers, not the mock images.

## LP-B2: faith wiring (2026-11-15)

- **Ceremony length (Manager, Nov 15):** the verse and covenant share one screen, so a promotion is at most 4 screens (Oct 18 QA cut).
- **Sensei's question** shows in the ceremony only (each promotion plays once); the Faith page shows the verse and covenant without it.
- **Summit scroll:** it has no promotion into it, so it shows on the Faith page for Black Belts only, never in a ceremony.
- **Students who start above White** get their letters and scrolls already lit on the Faith page, with no ceremony for promotions before the app.
- **Guardian lines are data:** keyed by enemy id (`faithOverlayKey`), so only Guardians in both the pack and the game speak; today that is the Hearth Cook.
- **No art:** the banner, the Faith page and the scrolls are drawn; no images imported.

## LP-B1b: My Path words (2026-11-15)

- **One source:** each line named in path.json's `pointerSpots` is read from the file at that spot, and a test fails if a key goes unused or an old string comes back.
- **Grown-ups hint is exempt from the 8-word limit:** it is for adults, and it wraps to the screen.

## LP-B3: Class Chest and best-streak aura (2026-11-15)

- **Chest contents (Manager, Nov 15):** the class pieces in their fixed order first, then gear of Uncommon or better, matching the overhaul review's Class Chest row. Coins wait for L13.
- **First sync** still opens only one welcome chest, so a long class history never floods the dojo or the bag.
- **Gear is seeded** from the class count and the next item id, so the same sync always gives the same item.
- **The aura reads the best streak ever**, saved when the Dojo opens; the Tower shows the larger of the saved best and today's streak.
- **Word check:** a test scans every string in content/ and the game code for streak-loss wording; `_note` keys and code comments are skipped.
- **No art:** the chests and the glow are drawn in code.

## LP-B3b: count classes by the feed total too (2026-11-15)
- A Class Chest follows real classes, not app opens. When the feed sends `classesTotal`, its growth since the last sync is the floor for chests, so a long absence never loses one. Without a total (old feeds) we can only count the dates still in the window.

## LP-B4: coins and the Stage 1 looks shop (2026-11-15)
- **Coin rates are LP-P1's (#494)** and live in `COINS` (config.ts): 60 a finished run, +3 a battle or challenge room cleared, +10 the boss, +10 a win, +150 a Class Chest. Fixed amounts, never random, never lost. Test-link runs pay 0. The Star Chest's 100 waits for L2b.
- **Resting before clearing any room pays 0** (otherwise starting a run and resting at once would pay 60 every time). A rest after a cleared room pays like a loss.
- **The coin table test:** newer and careful (who win nearly every run) must stay within 1 coin of #494; kid and masher within 5. On main just before OV-B6 (#512) every cell was within 1; #512 moved the kid and masher cells by up to 4.2 coins. T1 (at least 60 a run, at most 2x spread) is checked on the whole table with BALANCE=1.
- **Looks never touch a fight:** the shop's save (`profile.shop`) is read only by `shop.ts` and the look code; a test checks no other sim file reads it and stats are unchanged with every dye worn.
- **Dyes are tints drawn in code** over the gi and hair layers; the belt layers are never tinted by a dye. The look editor (Create) shows the student's own colours, without dyes, so its colour choices are visible.
- **One tap buys:** picking a tile previews it on the hero and shows the price and the coins before and after; the green button then gets it and wears it straight away. Looks above the belt show a lock and "Comes with a new belt!".
- **Hair dye colours** are placeholders I picked (R-SHOP 3.4 names them without colours); Content and Art can change them in `content/shop/catalog.json`.
## OV-P6: Looks shop uses earned coins only (2026-11-14)

- **Jay (Nov 14, question 8 A):** the game has a looks-only shop paid for with earned coins. It never takes real money: no purchases, no ads, no paid coins.
- **What it refines:** J5 (Oct 23, "cosmetics ... are never bought") and the character customization line ("Extra looks are earned, never bought"). Both still stand for real money. "Bought" now means only with coins earned in play.
- **Looks only:** shop items change how the character looks. They never give power. Real training stays the main source of power, and the belt layer is never for sale.
- **What still earns looks:** gear, in-game achievements and dojo achievements still give looks, as J5 says. The shop is one more way to get them.

## LP-B4b — how shop effects and wall paint are made (2026-11-15)
- **Drawn in code, from data:** each effect is a recipe in `content/shop/catalog.json` (one of 16 shapes, colours, count, lifetime, size, spread, motion). The sim checks every recipe against hard caps (24 pieces; trails 0.8 s, puffs and hits 0.4 s, wins 3 s), so a bad recipe fails the tests, not the phone. One renderer (`apps/client/src/fx/shopFx.ts`) plays all of them.
- **Never part of the fight:** effects live only in the client and are drawn under the danger marks, so they never hide a warning. The sim only stores what is worn.
- **Reduced motion:** a single still picture under 0.5 s, and no walk trail at all.
- **Wall paint:** a see-through MULTIPLY tint over the Home Dojo back wall, so the dark beams stay dark and only the paper panels take the colour.
- **Shop tabs:** with 7 groups the shelves no longer fit a 375 px tall phone, so groups sit under 4 tabs.
- **Placeholders:** effect colours and recipes are the Programmer's picks for the Manager's art gate (contact sheet in `docs/shots/lp-b4b/`).
- **Art gate fix (Manager, Nov 15):** pale effects were hard to see. Every particle now has a 1.5 px darker edge (its own colour at 45%) and stays at full strength for the first 40% of its life before fading. Pale puffs, hit pops, two trails and the firework spokes are bigger or thicker; the dust cloud is darker. Before/after in `docs/shots/lp-b4b/before-after.png`.

## LP-B5 — fewer fight buttons: no STANCE, VIRTUE only at full Focus (L7, 2026-11-15)
- **Stance is picked before the run:** the in-fight STANCE button and its name tag are gone. The sim's stance action is left in place, so replays, hashes and balance don't change; nothing in the client sends it now.
- **VIRTUE appears only when it can be used:** Focus full and no Virtue active. It always shows in its old spot (learnable by feel), grows in over 200 ms with no pulse, and just appears with Reduced motion. Hidden, it can't be tapped, so "Fill your Focus first" is gone; "Already active" stays. The Focus bar still shows the filling (the ring on the button is gone).
- **One first-time line:** `lesson-virtue-ready`, "Your Focus is full. Tap VIRTUE!", shows the first time VIRTUE appears. It counts as that session's one new thing (if the session already had one, it waits for the next), is not on the Scroll (no practice room, like `lesson-sensei-pick`), and clears itself after 3 s so it doesn't sit over the fight.
- **Banner keep-out:** VIRTUE's spot stays a keep-out zone for Sensei's banner even while hidden, so a banner is never under the button when it appears.
## TUT-P1b: slower tutorial rules (2026-11-16)

- **Manager call (Jay asked for a slower tutorial):** core-design section 7's "under two minutes to the first Perfect Counter" is now **under five minutes**. "Under one minute to the first action" stays.
- **Tutorial text:** every kid line is 8 words or fewer (TUT-L1, #519).
- **Falling stones** follow the 5 TUT-L1 rules (#519), written into `drafts/planning/TUT-P1.md`: melon-size cartoon stones with a soft thump, framed as practice, the circle always fills first, slower help after 2 misses and done after 3, and a kind stumble line.
## L20-D: docs now match Jay's Nov 14 answers (review 8.1)

Jay's answers to the Fable review's questions (Nov 14, board section 000) applied to the docs. Status of each row in review section 8.1:

| # | Row | Status |
|---|---|---|
| 1 | Real-training share | **Fixed.** About 60% everywhere (Q10 A): `CLAUDE.md` rule 10, core-design 3 and 12, framework, the redesign draft. The `config.ts` comment and staff report change in L16 (Programmer). |
| 2 | Power Rating can't be full | **Fixed in docs.** Street Smarts and Mastery rows dropped, with five rows left (Q6 A). Code (`power.ts`) follows in L16. |
| 3 | Self-defense count | **Fixed.** Stops at #40 (Q5 A). `curriculum.md` updated; Brown/Black → Black gets Review Trials (L9). |
| 4 | Launch date | **Fixed.** Early April 2027 (Q4); the beta plan's "date is open" is struck. |
| 5 | Bestiary | **Fixed.** The Monster Journal is the launch Bestiary; a bigger one is after launch (`CLAUDE.md`, core-design 13). |
| 6 | When Insights unlock | **Fixed.** Core-design 13 lists Insights in the first session, as the game does. |
| 7 | Catch-up items | **Open: needs a Manager call.** The fix (a move unlocks with the belt for effort promotions; catch-up shows only on the Path) changes game behavior, so it's a build item, not a doc edit. |
| 8 | Kata | **Fixed.** Kata give their own kata power; stances are separate sign-offs (Q1 B). Core-design, framework and `curriculum.md` updated. |
| 9 | Four "scrolls" | **Partly.** Names are now: Lesson Scroll (lessons, built; moves into the Book in L10), Sensei's Scrolls (quiz, after launch). Renaming the last-run screen and merging into the Book is L10 build work. |
| 10 | Rooted/Flowing names | **Open: waits on Jay** (L14 rename words). |
| 11 | Timers and streaks | **Fixed.** Decision C clarified: the Blessing counts runs (OV-B5) and the aura reads the best streak ever (LP-B3), so nothing ticks down. Framework's 48-hour line updated. |
| 12 | Training Point ceiling | **Fixed in docs.** One number: 28 per belt (as the stats use). The staff report's 4-per-requirement count changes in L16. |

## FX-GREAT: rating words are sky blue and step off enemies (2026-11-16)
- Gold and red now mean only "an attack is coming" (the "!" cue). Every praise word uses one sky blue (#7fd4ff), at least 90 degrees of hue away from both, at 75% opacity so the arena shows through but it stays readable (Manager, Nov 16).
- Big (heavy) hit numbers moved from gold to the same sky blue, for the same reason.
- Placement: nearest clear spot to 30% height, above or below. Must-avoid order: "!" cues (never let go), enemies, other words, the hero and buttons, then doors and banners. It may overlap an enemy or a banner when nothing is clear, but never a "!": if no spot clears every cue, the word is skipped that time, and it hides while any "!" turns up under it later (Manager, after QA on #530). An older word it would pile onto is dropped.

## TUT-B1: falling stones never hurt and never trap a kid (2026-11-17)
- Stones do no damage. A landing on the hero is a 0.8 s stumble (no moving or buttons), and that wave drops again.
- "Never stuck": after 2 misses the circle fills 1.5x slower and the rules name the nearest safe floor tile for an arrow; after 3 misses the wave counts as done. Manager go, Nov 17.
- The room isn't done until every stone wave is done, so the tutorial step can't be skipped by walking out.
- Fill times sit in the room file as playtest settings (TUT-Q1 tunes them); the rest (circle size, gap, stumble, help) are in `STONES`. No balance numbers changed.

## TUT-B2: practice dummies are passive and tutorial-only (2026-11-17)
- `"passive": true` on an enemy means no moving and no attacks at all, so a passive file can't carry an attack, a speed, or a boss, shield, summon or other fight extra. That keeps "it can't hurt you" true by construction, not by tuning.
- Passive enemies are allowed only in tutorial rooms; the loader refuses them anywhere else, so a dummy can't leak into Tower floors.
- Health 40 and 120 are first-pass numbers (Manager to confirm). The rule they must keep: a starting hero reaches the STRIKE cost on the big dummy before it falls (tested).

## TUT-B3: the tutorial floor follows TUT-P1 beats 0-11 (2026-11-17)
- Floor order: Tower Path (story, stones, bow), Training Hall (dummies, STRIKE, swarmers), First Steps Hall (Brute, DASH, Insight), vault, Keep. Each room owns a fixed span of lesson steps (`TUTORIAL_ROOM_STEPS` in `GameScene.ts`), so a tip never shows in the wrong room.
- Story cards and the close line live in `content/tutorial/tutorial-story.json`, so they swap without code (placeholders until Jay checks the tone). Every tutorial line is 8 words or fewer (`TUTORIAL_MAX_WORDS`, tested).
- Sensei "walking ahead" is shown as the glowing safe spot and arrow; there is no Sensei sprite yet.
- STRIKE glows gold and pulses only while the STRIKE step is waiting and focus is full.
- Art: the TUT-A1 `tutorial-path` pack, named by the Manager for this item. Dummies use still frames through `staticCharacter`.
- Review fixes (Manager, #536): a stone wave may name its own `"safeSpot"` in the room file (the loader refuses one inside a red circle); the Tower Path uses an open path tile two rows below the steps and lamps. Sensei's banner treats that spot and its arrow like a button, so it never covers them. The Tower door has no room-type word, practice dummies stand solid from the start, and the tutorial's last room shows no "Room clear!" stats line, only Sensei's close.

## TUT-B4 — tutorial pacing (2026-11-17)
- Stone waves carry their own calm pause (`pauseSeconds` in the room file, default `STONES.gapSeconds`), so the tutorial can be slower without changing other rooms.
- A success line shows alone for 1.5 s; a tip that comes due meanwhile waits, and the world pauses while it waits so nobody leaves the room before it shows.
- The Brute's tip is a Got it tip and the Brute stands still under it, instead of being held off-screen.
- A returner with a saved run is asked about it before the welcome; the welcome rewards play now on "No" or on the bow home after "Yes".

## L16-B — staff Power Rating report, 5 rows (2026-11-17)
- Rows 1, 2 and 12 above are now in code. `POWER.shares` in `config.ts` has 5 rows: sign-offs 40, Training Points 10, virtues 10, level 25 and gear 15, which is about 60% from real training. Street Smarts and Mastery are gone.
- The Training Points row now fills against 28 per belt so far (`TRAINING_POINTS_PER_BELT`), the same ceiling the stats use.
- The report is staff-only (`powerRating` is read only by the Testing screen), so a player's real power does not change. The golden `playRun` test (4 students, 3 seeds) still matches.

## TUT-B5 — arrow to the HOME door after the tutorial close (2026-11-17)
- TUT-Q1 (#539) found the Keep's HOME door above the screen after the close on every run. In tutorial rooms only, once the doors open, an open door the camera can't see gets a small gold arrow (the stones help arrow's shape) at the nearest screen edge, under the health bars and the door line. It bobs, holds still with Reduced motion on, and goes once the door is in view (Manager, Nov 17).
- It stays up under the close card's Got it, since that card says the door home is open; it hides under menus. Normal floors are unchanged.

## L10-B — the Book (2026-11-17)
- One Book screen, opened from a Book button on the Path bar, with four tabs: Moves, Monsters, Faith and Trophies (Manager, Nov 17). Moves has the katas, kicks and self-defense from the Trophy Case, then a Lessons shelf with every lesson Sensei's Scroll kept and a "Tutorial floor" cubby whose sheet has Replay. Trophies has the Virtue stripes and the monster trophies (Street Smarts badges join in L17). Monsters is the Monster Journal; Faith is the FAITH DOES pages, also opened by the banner.
- Only buttons moved: the Dojo's Journal and Scroll buttons, the Board's Abilities tab and its Trophy Case / Fighting Style switch are gone. Saves are untouched, and Welcome Week still opens the lessons and the Journal at the same times. `l10b-book.test.ts` checks that an old save shows the same items.
- Decisions row 9: the Board's "Last run" tab is now "Last climb" (`content/settings/last-run.json`).
- Book words are in `content/settings/book.json`.
- Review fixes (Manager, #541): monster trophies get their own shelf row with one label; their art is fitted by its painted part so it fills the cubby; on a small phone (Path bar under 760 wide) the four bar buttons are 12 px narrower and the banner letters size to their room, so FAITH DOES stays readable.

## L8-B1 — Lock becomes two groups (2026-11-17)
- L8-SPEC sections 1 and 3: `lock` is replaced by `lock-arm` (#17, #28, #31, #36) and `lock-wrist` (#32, #33, #35, #39) in `content/abilities/seal-families.json`. Both stay `live: false` until the hold (L8-B2), so nobody can equip them and they give nothing yet. #28 carries `dashOnBlock` and #33 `healOnPerfect` 2; the hold, evolve and cue ranks have no effects yet.
- Names and lines are the L8-C1 draft. "Lock (arm)" and "Lock (wrist)" are placeholders (`namePlaceholder: true`) until Jay names the groups (L8-J); the ids never change. Both use the existing lock picture.
- An old save with `lock` in a Seal slot loads with that slot empty and nothing else changed (Manager, Nov 17). `l8-b1-lock-groups.test.ts` checks it, plus: no Lock rank carries a capped number, #31–40 rank in at least 2 families, and the caps stay 24 ticks and +20%.
- Contrast (Tester, #541): unlit FAITH DOES and Faith-tab letters are `#b0a088` (5.0:1 on the banner, 6.2:1 on the tab cells); a dimmed wood tab is lighter (tint `0xc0a888`) with darker ink `#24140a` (about 5:1).

## L8-B2 — the Lock hold (2026-11-17)
- L8-SPEC section 2: a new switch effect `counterLock` on #17 (Lock arm) and #32 (Lock wrist); both groups are now `live: true`. With either equipped, a Perfect Counter's stagger is also a hold (`held` on the enemy, a `held` event). The hold is the stagger: same length (20 ticks, up to 24 with Counter #6, capped by `holdCapTicks`), and it ends when the stagger ends or a High Block Strike re-staggers.
- A held enemy can't use its shield: hits land even if the shield is up, and a broken shield doesn't grow back while held. Guardians, bosses and elites are never held (`canHold`). A throw wins: with Throw equipped, a throwable enemy is thrown, not held.
- The loader now only needs an effect on a live family's first rank; later ranks can be a look or a cue only (the evolve and cue ranks).
- Client: a held enemy wears a bronze `#c07a2c` ring with a dark outline, a PLACEHOLDER until Jay OKs the Artist's ring (never the ! yellow `#ffd166`). It breathes gently and holds still with Reduced motion on. The hold plays the guard swish.
- Board fix (Tester, #541): opening the Board from a Book tab lands on Last climb (`boardTab` in `ui/book.ts`).

## L8-B3 — Seal stages and the evolution card (2026-11-17)
- L8-SPEC section 4: a Seal family's stage comes from its rank: stage 1 at rank 1, 2 at 3, 3 at 6, 4 at 9 (`familyStage`, `STAGE_RANKS` in `sealFamilies.ts`). An evolution adds no numbers.
- `rewardMoments` takes the families (optional, last argument). A family whose stage went up since the snapshot gets one `evolved` moment, after the sign-off cards; the snapshot then moves on, so it shows once. If it comes with a promotion, it is a line on the summary screen, like the other extras.
- Legacy cascade (L8-SPEC section 3, Manager's call): a student already past rank 3 sees the evolved Seals on the existing welcome card ("Your Seals evolved!" plus one row each). No evolution cards play on that first visit.
- The evolution card: the medallion turns and gains its ring; with Reduced motion it only fades in. Title, "Stage N", "Self-Defense #n" and one line.
- The loadout's Seal line ends with "Stage N" and an evolved Seal card wears its rings; the Book's self-defense sheet says "<family> Seal: Stage N". The PB-05 no-digits test now allows the "Stage N" label.
- PLACEHOLDERS: the words in `content/abilities/seal-evolution.json` (copied from the L8-C1 draft) and the code-drawn bronze rings (`art/stageRings.ts`, one ring per stage past 1, dark outline). `incoming-art/lock-stages-l8` waits for Jay's OK.
- Fix (Manager, #544 review): a Seal with no slot picture yet (Escape) shows its first technique's Book icon as its medallion, on the evolution card and the loadout (`addSealMedallion`). The Book sheet's earned status ink is now `#8b4513` (5.6:1 on the cream paper, was 4.4:1).

## L11-B1 — the seven belt Guardians (2026-11-17)
- Each file copies the Hearth Cook's three attacks (same ticks, so every wind-up is at least MIN_WINDUP_TICKS) and its three phases, with the L11-SPEC section 3 move names. Base 495/17/30 like the Floor Keeper; R-BAL-12 found it in band at belts 4-10.
- Each Guardian is checked in the bands test only at its own belt (new `toBelt`), because it only appears there. No Challenge exception was needed.
- Names, colours, intro, "freed" and lore come from `drafts/content/bosses/` and the bestiary plan. The draft text about unbuilt moves (puddles, copying, gusts) was left out. Tells, sensei lines, tips and descriptions are PLACEHOLDER (said in each file's notes) until L11-C2.
- Ember Knight keeps the draft colour #d9532b; the Artist's concept sheet asks whether to use #e8772e instead. It only shows before art lands.
- A test makes sure each Guardian is used only in a boss room with `minBeltTier` equal to its belt. No room uses them yet.

## L11-B2a — the floor-set switch (2026-11-17)
- One true/false per floorSet name in `content/settings/floor-sets.json`, read by `floorRooms`. A tier turns on in L11-B2 by moving its 8 rooms into `content/rooms/` and setting its set to true.
- Fail safe (Tester, Manager): only a set marked true is live. A missing file, an unlisted set or any other value is off, so that tier keeps the shared rooms and a moved room can't go live by accident.
- The L11-C1 draft rooms stay in `drafts/content/rooms/L11/`; only the test loads them (Manager).

## Hand-over to Claude Code (2026-11-17)

- **Claude Code takes over completely (Jay, Nov 17: "you are taking over completely").** Programming, writing, planning, balance, testing and art attempts. The Grok bot team is retired; their last board is on the `bot-manager` branch. CLAUDE.md and `docs/work-board.md` updated.
- **Polish pass next (Jay):** "a polish on most of the game besides possibly artwork. but i would like you to try your hand at it." Claude may try art; Jay approves all art and new words before they go in.
- **No Apple or Google developer account exists yet (Jay, Nov 17).** Phone builds and store testing wait on them; the web link is the beta fallback.
- **Linux line endings everywhere** (`.gitattributes`). Windows checkouts had CRLF endings, which failed 16 byte-for-byte and source checks.
- **Automatic checks on GitHub** (`.github/workflows/checks.yml`): tests, type checks, the live build and the beta build on every push to `main` or a `claude/` branch and on every pull request.
- **Class Chests after a long time away:** one visit adds at most 5 gear pieces to the bag (`CLASS_CHEST.maxGearPerVisit`). Every class still counts as a chest and still pays its coins and its Home Dojo piece, so nothing is taken away; the arrival card lists the pieces and counts the coins.
- **Old local copy kept:** this computer's `main` was a month behind GitHub; it was moved to GitHub's latest, and the old copy kept as the local branch `backup/local-main-oct18`.

## Jay's overnight list (2026-11-17/18)

- **The Home Dojo is the main hub (Jay).** The game opens in the dojo. Run stats, gear and the fighting style moved off the main screen onto a **training station** in the dojo (a stand against the left wall; walking up to it opens the Training Board, whose back button returns to the dojo). My Path stays one tap away (top-right button).
- **Walk south out of the dojo into town (Jay).** The dojo's south door is now its front door. The town is walkable (`content/dojo/action-zone/town-walk.json` over the confirmed town picture). The grey house in the town picture is the student's own dojo: you come out of its door, and walking back in takes you home. The Action Zone's door goes to the real dojo. The Town button is gone. The Tower is entered from the training station (Enter the Tower) or My Path.
- **The dojo view shows more of the room while walking** (8.6 tiles tall instead of 6.5) so the station is in sight; decorating keeps the close view Jay asked for on Oct 8.
- **New Equipment screen (Jay: "premium feel like Archero 2, Survivor.io").** One full-screen view replaces the Gear tab's paper doll and the separate Bag screen: the hero on a pedestal with three big slots, the whole bag as a scrolling grid of rarity-framed tiles (best first, filter chips, green upgrade arrows, Wearing ribbons), a pop-up item card with one big Wear / Take off button, and Wear best. The compare stays arrows and words, with numbers behind Details (D6 and CLAUDE.md rule 13). The old gear-tab code is unused and can be removed later.
- **Desktop and tablet support (Jay: students want to play on Windows computers).** This changes CLAUDE.md's "touch only" rule: touch stays first, and the keyboard and mouse also work. Arrow keys or WASD move; Space/K = Counter, J = Strike, L/Shift = Dash, E = Virtue; key hints show under the fight buttons on computers without touch. On screens bigger than a phone the layout is drawn larger (`UI_SCALE` in `ui/theme.ts`: 1 on phones, about 2 on a 1080p monitor) and stays sharp.
- **Combat changes wait for Jay.** The playtest notes (`docs/reviews/playtest-notes-2026-11-18.md`) explain the "looking for the yellow !" problem and seven fixes; nothing is built until Jay picks.

## Station art and place (2026-11-18)

- **Jay approved the training station art** ("the station looks great") and **turned down the tatami floor** ("a no go"): the floor stays bare or almost bare to start, and students decorate it themselves. More decorations to choose from is the way to dress the room.
- **The station stands in the room's top-right corner** (Jay): 2x2 floor tiles at columns 13-14, rows 2-3 (1-based), solid. Walking up to it (below it or to its left) or tapping it opens the Training Board. Wall decorations can't go on the wall behind it.
- **Walking around, the dojo view fits the whole room** under the top bar, so the corner station is always in sight (the close view at 8.6 rows hid the top of the room under the buttons). Decorating keeps the close view.
- The station art is in the dojo pack (`tools/art-import/approved.json`, source `incoming-art/claude-dojo-v2/sprites/`). The import tool now only replaces a pack's own numbered pages (it used to delete `dojo-az-*` when importing `dojo`).

## Art review answers (Jay, 2026-11-18)

- **Order of the art work:** (1) the hero's run animation draft, (2) a character screen mockup, (3) the Hearth Cook as the first two-phase boss, (4) town upgrades. One per session; Jay approves each before it goes in the game.
- **Sharp spikes, horns and crystals are allowed on monsters** (Jay: "spikes can be sharp, change that rule"). `docs/style-guide.md` updated. Still no blood, teeth, claws or edged weapons.
- **Guardians get two phases, with a big visual change at half health** ("gets serious"): a short transformation the boss can't be hurt in and can't hurt in, then new attacks in phase 2, each still telegraphed. Each Guardian gets its own change (steam, spikes, size and muscle, armor glow...) plus shared signs (aura, eye colour, bar colour). The transformation stays smaller than a real promotion celebration. **The final boss keeps its three forms** (J16).
- **Gear looks (recommendation, not yet decided):** a Wardrobe that keeps every look found; wear the best stats and show any found look; dyes earned (Guardians, Journal) or bought with earned coins. Fits L15 after the beta.

## The new run is in (Jay, 2026-11-18)

- **Jay approved Claude's run draft** ("yes put the new run in"). It replaces the hero's `walk` animation for both bodies, everywhere he moves (Tower, dojo, town): 12 frames at 36 fps, the same 1.5 tiles per loop, so the feet stay planted. The approved `player_custom_a|b.blend` now hold the run (the old walk is kept in them as `walk_before_claude_run`). The player packs grew by about 0.3 MB.
- **Character from a photo: not now (Jay).** Possible later on-device only with a parent check; Jay will revisit it once everything else is built.
- **Computers are never blocked by "Turn your phone sideways" (Jay, Nov 18: he couldn't get past it on his desktop).** The message shows only on touch screens held upright (`pointer: coarse`). On a computer, a window taller than it is wide plays the game in a 16:9 box in the middle (`style.css`).

## Nov 18 playtest fixes (Claude Code, Jay's OK in chat)
- TUT-T2: stone waves can follow the hero (`onPlayer`, `aroundPlayer` offsets in the room file). TUT-T3: `world.doorHold` keeps an open door shut until the bow (Tower Path only).
- T5 the Opening: `COMBAT.opening` (1 s, strength 1.5, no Focus, knock-back 0.8 tiles, bump 1). No Opening from Countering a landing (ground slam), so moving stays the best answer there. The golden run was re-recorded. Two bot pattern checks in `r-challenge-p5.test.ts` were re-measured with the Opening: step-out vs Counter -5.9% (gate now 3%, was 10%), lower in 11 vs higher in 3; the double-slam hold check is now "within 1%" (it was already noise).
- Chest v2 replaces the bot's chest in every Tower pack (import tool `except`). Jay asked for the chest redo on Nov 18; the art still needs his look on a phone.

## Jay's Nov 18 playtest, round 2 (Claude Code)

- **Stones:** 0.3 s between waves after the first (was 0.8-1.0 s); waves 2-5 fill in 1.8 / 1.7 / 1.6 / 1.6 s (was 2.0 / 1.9 / 1.8 / 1.8).
- **Boss win goes to the Home Dojo and a Home Tour (Jay).** The first tutorial clear lands in the dojo (bow, "Floor cleared!" card, real celebrations), then Sensei walks the student: welcome, the Training Station (camera pans to it), out the door, the town (the camera drifts over the street and the real dojo's door), back home, then the station opens the Training Board with Sensei's last line. Saved as `homeTour` (`dojo` / `town` / `board`), so it survives closing the app; `homeTourDone` stops a Book replay from starting it again (old saves count as done). Mid-tour the station waits for the last stop. The words are drafts in `content/dojo/action-zone/home-tour.json` (placeholders until Jay OKs them). The tour is the short version of `docs/tutorial-design.md` part C: no gift box, sleeping spots or broken lantern yet.
- **Closer cameras (Jay: "zoomed back in some").** Walking in the dojo shows 7.6 rows (was the whole room, 10.1) and follows the hero; the town shows 7 rows (was 9), so it scrolls sideways. The town picture gets soft this close: a wider, sharper town is rework item 3 in the art audit.
- **The "!" wind-up badge is an Easy (Guided) help only (Jay),** plus the tutorial floor that teaches it. Standard and Challenge read the enemy's body, its glow and the red circle (every attack is still telegraphed).
- **Chest sound (Jay: "almost off putting"):** the plucked jingle is gone; the chest (and the shop's chest) plays a sound made in code: a soft wooden thump, a quick sparkly harp run up, a warm bell chord. No new files.
- **Training Board overhaul (Jay: "lacking compared to everything else"):** the Equipment screen's violet glass look (`ui/boardTheme.ts`): a violet night with soft light, the left column on a glass card with the hero on a lit pedestal, a gold level medal and gold bars, a breathing glow behind ENTER THE TOWER, violet tab chips, a glass panel with a gold edge; Last climb and Fighting Style drawn on the glass (no paper scroll, no wood tiles). The Book keeps the wood look for now. Three code-text tests that pinned the wood look were updated to the new look.
- **Art audit:** `docs/reviews/art-audit-2026-11-18.md`. Bar is 7 of 10; 10 rework items in order (tier-1 enemies first, then the Home Dojo room and mats, then the wider town).
- **Monster look (Jay, Nov 18):** the bright, cute draft (version A) is "too kiddish" for 8+. Monsters should appeal to 8-14 too: readable, a little cool and mysterious, not babyish. Version B (night: lifted shadow colours, glowing eyes, determined brows) waits on Jay's look.
- **The Shades are in (Jay, Nov 18: "draw them sharper and bigger", "put them on the live link").** The White belt monsters are Claude's redesign (Inkling, Sentinel, Rumbler, Warden looks; the game names stay Swarmer, Shield Guard, Brute, Floor Keeper) in Grok's colour family, lighter, with glowing light-lines and more detail. Rendered at 160 px per tile and packed at 96 px per tile (twice every other pack); the game draws them at half size, then 25% bigger than their hit circle (`ART_BOOST` in `art/tiers.ts`). Fight rules unchanged. The pack grew from about 7 MB to 21 MB (9 texture pages instead of 3). Story: each Shade carries a stolen shard of the light, set free when beaten.
- Still showing the old monsters: the Monster Journal stickers and silhouettes, and the journal trophy decorations (named-monster and decor-tier1 packs). Elite auras were sized for the old art.

## The town redesign (2026-11-18, Claude Code)
- **Jay:** "total rework of the town... crowded and hard to move around. When there are 5-20 people running around town, it's going to feel extremely crowded." He OK'd the layout sketch: "I don't mind if it's bigger and more walking... make it very martial artsy... Sakura trees... the town is also supposed to progressively get nicer and nicer as you play through it."
- **New layout, 46 x 30 tiles (was 24 x 12, about 70 open tiles; now about 3x the open ground or more):** a 5-row main street across the town in front of the Action Zone (centre), the market (west) and the Hall of Masters lot (east); a big open plaza with the statue in the middle, four sakura in stone planters and benches at its edges; the practice yard (walkable wooden floor, makiwara, banners, weapon rack); a torii gate south of the plaza into a garden (zen sand bed, moss garden, stone lanterns); My Dojo on the east side with the koi pond below it. Every path is at least 3 tiles wide; nothing stands in the middle of the street or plaza.
- **Rendered in Blender with the house toon kit** (`incoming-art/claude-town/source/build_town.py`, `pack_town.py`), as separate pieces: 4 ground pieces plus every standing piece, so the hero walks behind trees, roofs and the gate. New art pack `town` (2 pages, 2.0 MB). The old `dojo-az-town` picture pack is kept until Jay OKs the new town, then it can be dropped.
- **The town grows with the real belt (stage = belt tier, 1-10; black belt degrees keep stage 10),** following core-design 12 ("new districts open as the Tower's light returns with each real promotion"). Nothing is ever removed for missing class; a piece is only ever replaced by a nicer one. Stages: 1 the base town; 2 red paper lanterns, flower boxes at My Dojo; 3 koi and lily pads, two more makiwara; 4 the gate turns red, plaza banners; 5 the Hall of Masters is built on the lot; 6 the green trees become sakura, bamboo, fallen petals; 7 the stone lanterns are lit, a pond lantern; 8 the taiko drum pavilion in the garden, a pagoda beyond the back wall; 9 gold banners and roof tips on the Action Zone, a wooden dummy; 10 a golden statue with a glow and a gold ring in the plaza. Stages and blocked cells are data in `content/dojo/action-zone/town-walk.json`; rules in `packages/sim/src/town.ts`. The Hall of Masters and the market are pictures only (no door yet).
- **Test links (off in beta builds):** `?room=town` opens the town from the title, `&townstage=N` shows a belt's town, `&crowd=N` adds N pretend classmates (look-alikes with first name + initial) who walk around and never block anyone. Real multiplayer is not built.
- **DRAFT:** the new town is on the branch preview only, waiting on Jay's OK before it goes on the live link.
- **The real Action Zone in the town (Jay, Nov 19: "I need the actual Action Zone building and sign... modeled from real life pictures", then "make it look better... detailed with much better quality").** The made-up Japanese dojo in the middle of the main street is replaced by the real CMA Martial Arts building, at its true size (8 tiles wide, the same scale as the hero and the entrance scene). It is rebuilt in the town script with the same look as the approved entrance art (tan ribbed metal, brown gable roof, red CMA MARTIAL ARTS letters, the kick-logo badge, brown double glass doors, white windows, the two banners, the bench, the red chairs and the flower beds) but with much more detail: ribbed wall panels, a standing-seam roof with a ridge vent, rake trim and gutters, door glass with reflections, push bar and kick plates, window blinds, banner grommets. It is rendered at twice the detail (160 px per tile) and drawn at half size, so it stays sharp up close. The sign letters use Arial Black (Windows); the bot's original font was not on this computer. The stage-9 gold banners made for the old made-up dojo are gone (stage 9 keeps the wooden dummy). The camera looks a little higher near the main street so the whole sign shows. The "Action Zone" tag sits between the doors and the sign. The entrance scene itself still uses the old picture; if Jay likes the new building, the entrance can be re-rendered to match.
- **Town detail fixes and night (Jay, Nov 19):** the kick-logo badge above "CMA" is removed; the left bench moved so its leg clears the flower bed; the right red chair is straight. The back tree line is no longer a row of pink balls: it is a natural mix of real sakura, pines and round trees in two uneven rows, with a clearing behind the new Tower gate.
- **The Tower in the background (Jay: "put the tower that the players climb somewhere visible").** The town picture now starts 9 rows above the old top edge, with far hills and a sky. The Tower (lavender tiers, gold bands, warm windows, a big door, its light at the top) stands beyond a new gate in the back wall, at the end of a short path north from the main street between the Action Zone and the Hall of Masters. Walking up the path, the camera pulls back (15 rows) and up so the whole Tower shows. The gate is closed (the Tower is still entered from the Training Board).
- **Night (Jay: "a night time mode that is supposed to feel very warm and welcoming").** From 7 pm to 6 am on the phone's clock (test link `?night=1` / `?night=0`, off in beta builds) the town turns a soft blue-violet (`NIGHT_TINT`), the hero and classmates a lighter one, and every lit thing stays warm and bright: windows and shoji, paper lanterns, the market counter, the lit stone lanterns (from belt 7), the gate lanterns, the Tower's windows and its light. Each light has a soft warm glow and, near the ground, a pool of light on the paving. Fireflies drift over the plaza, garden, yard, pond and street; stars twinkle in the sky. Reduced motion stops the fireflies and twinkling. The lights are a second Blender pass (only the lit parts, with the rest of each piece cut out), so it costs 0.4 MB, not a second copy of the town. Only the town has night so far; the Home Dojo and the Action Zone entrance are still day.
- **No pagoda; a rock garden instead of the practice yard (Jay, Nov 19).** The stage-8 pagoda beyond the back wall is gone ("it will be confusing having 2 towers"); stage 8 keeps the taiko drum pavilion. The practice yard (wooden floor, blue mat, makiwara, banners, staff rack) is replaced by a rock garden ("enough wood colour and blue in the personal dojo"): raked pale gravel in a low stone curb, three moss-topped rock groups with raked ripples, a stepping-stone path, and a stone lantern (lit from belt 7). Growing pieces: a stone water basin with a bamboo spout (belt 3, replacing the extra makiwara and banners) and a red maple (belt 6). The gravel is walkable; the rocks, basin and maple are not.
- **The entrance uses the new building (Jay, Nov 19: walking up to the door "reloads the old image").** The Action Zone entrance scene now draws the town's detailed building (town pack, at twice the detail, half size) instead of the bot's old building layer and its blank phone and address bars, plus the town's bench and the two straight red chairs instead of the old ones. Town tile (23, 9) maps to the entrance's door front (7, 6). The ground, flower beds, shrub, small bench, palm, trees and bin stay the bot's approved art; the walk grid is unchanged.
- **Entrance: a detailed palm, no walkway bush (Jay, Nov 19).** The old palm is replaced by a new one made with the town's pieces (a ringed, gently bent trunk, coconuts, eleven drooping fronds with long pointed leaflets; twice the detail, drawn at half size); it is an entrance-only piece (`place: "outside"`), kept out of the town and its walk file. The little round bush in the middle of the walkway is no longer drawn.
- **The Action Zone inside room, v2 (Jay, Nov 19, from his photos of the real dojo).** The bot's layout, grid, sprite names and footprints are kept; the detail is redone in Blender (`incoming-art/claude-az-inside/`): knotty-pine target wall with 12 yellow targets, red and blue mat strips under it, the big red square and logo, freestanding bags, folded crash mats, a weapon rack, the white cube shelf with cones, the sky-and-clouds pro shop (gear grid, two big logo t-shirts, red window, glass display case), white cross doors, the handprint wall with the black-belt plaque, brown vinyl tile, a WELCOME mat, soft shadows and light pools. Jay's removals: no ninja rig ("I have plans for the dojo"), no lion picture or belt rack, no lobby couch, no posters above the back doors, no kick shields on the crash mats, no gear bags in the red box's cubbies, no jacket on the seats, no restroom sign, and no wing end walls (the short walls at the pro shop and cross-door ends). The lobby bench and the two end-wall blockers are gone from `inside-room.json`, so those cells are walkable (364 walkable cells, was 355); the spawn stays (13, 16). Faith texts (the creed boards) are the same approved pictures.
- **Mural figures follow the school logo (Jay: "use the kick in the center of the school logo as a reference").** The Kung Fu kicker is the logo's own figure, cut out of `logo-mark.png`; the Jiu Jitsu stance (straight punch, rear fist chambered) and the bottom jump split are drawn in the same style (solid black, loose gi, thin white line where an arm crosses the body) by `source/make_silhouettes.py`. All three are at one scale; the stance figure faces the logo like the kicker.
- **Test link `?room=dojo`** opens the Action Zone inside room straight from the title.

## The Action Zone inside room: things to do (Jay, Nov 20)
- **Art from Jay's photos:** the belts on the belt verse board are drawn like the real wall: one belt per card in the "from" colour (the yellow/orange split is gone), a black stripe down the middle for the red/black and brown/black strip belts, a square knot with two tails hanging in a V. The words are unchanged, pixel for pixel: the board's fonts aren't on this computer, so `source/repaint_belts.py` repaints only the belts on the approved picture. The red box in front of the mat is one solid padded red (three panel seams, blue base); no cubbies, nothing on top (Jay: ignore the binders and flags).
- **Walk-up button (bottom right, where Counter sits in a fight; E/Space/Enter on a computer):** Read at the two wall boards, Bow at the mat's edge, Throw at the yellow targets, Train at a bag. The wall boards are `read` spots in `inside-room.json` with an `image` (`assets/boards/*.webp`, loaded only in this room).
- **Reading:** the board opens at full width over a dark screen; drag or the mouse wheel to read more, +/- or pinch to zoom; a big round red X in the top-right corner (or Escape) closes it. The belt board shows every belt, like the real wall.
- **Bowing on and off the mat:** `matBow` in `inside-room.json` (the mat's edge at row 9.9 in the two openings). Rules in sim (`holdAtMat`, `matBowHere`, `bowAtMat`): a hero who hasn't bowed is held at the edge, with a short line over their head; stepping off, the Bow button turns the hero to face the mat, then bows. A bow is forgotten if the hero walks away from the edge without crossing.
- **Star Wall (Claude's design; Jay may redesign):** the wall fills the screen with the 12 yellow targets. 30-second round: targets light up one at a time (sometimes two after 10 s, rarely gold), lit for 1.7 s shrinking to 0.8 s; tap a lit one to throw a star (it sticks). 100 points plus up to 100 for speed, gold 300; hits in a row raise a multiplier (x2 every 3 hits, up to x5); a miss resets the streak. Best score saved (`starWallBest`). No power, Experience or items. Rules and numbers in `packages/sim/src/starWall.ts`.
- **Punching bags:** Train swaps in a practice world: the three bags are passive targets (`content/dojo/action-zone/heavy-bag.json`, not a Tower enemy, so not in the Monster Journal) that are refilled every step, so they never run out; their floor squares open and the bag's round body is the obstacle. The fight buttons appear (the hero's real stats and Focus); hits swing the bag, show the damage and a "N hits" count. The X, or walking away from the bags, ends practice. Nothing earned.

## Kata practice at the Action Zone logo (2026-11-20, Jay)
- **Decision D1 is lifted (Jay: "yes, change this rule... make everything reflect it").** The game may now show a kata's moves, not only its name, step count and arrows. Kata practice helps students train for the real dojo. Each step in `content/katas/*.json` now lists its **beats**: the direction the hero faces (F up, B down, L left, R right on screen, hero starting with its back to the camera), then the technique. Turns, pivots, cat stances, chambers and catches happen by themselves. The beats come from the school sheet in `drafts/content/katas/`; **Jay will check them** and send Pinon 1–3, Nahanchi and Possi.
- **Where:** stand in the middle of the floor logo (the `kataSpot` in `inside-room.json`, centre 13.5, 5.2, radius 0.9) and the walk-up button says "Practice Kata". The menu lists every kata up to the student's current belt (white: Basic Form 1; yellow: Basic Forms 1 and 2; and so on), with a Time Trial switch (remembered on the phone).
- **Playing:** the hero steps to the middle, bows in and takes the Open Leg Stance; walking is locked. An arrow pad (left) and the kata's technique buttons (right, one colour per family: blocks blue, punches red, open-hand strikes purple, kicks orange, Break the Hold green) appear. Only the buttons that kata uses are shown. Tap the arrow, then the technique. Right: the hero turns, does the move and steps a little; a satisfying snap, thump and chime that climbs the scale. Kiai beats show "KIAI!" with a bigger sound and shake. Wrong: a gentle buzz, the button shakes, and **Misses** counts up. Tapping a move before an arrow says "Arrow first!" and isn't counted. After two misses on one beat the right button glows. The X quits at any time. On a computer: arrow keys/WASD and number keys.
- **Finish (kept small):** back to the middle, bow out, a small chime and a card: misses, time (Time Trial), and the bests (fewest misses, fastest time; "Fastest time yet!" when beaten). Again / Done. Saved as `kataBests` per kata. No power, Experience or items.
- **Jay's terms (Nov 20, used everywhere in the game):** Open Leg Stance (not "ready stance"), High Block (not "overhead block"), Rear Leg Front Kick (not "front kick"), Break the Hold (not "choke break"). Two more buttons: Reverse Inside Block (Keon steps 4–5, David and Goliath steps 7–8, as the school sheet says) and Palm Down / Spear Hand (no kata uses it yet; ready for the katas Jay sends next).
- **Art still needed (Blender, same hero model):** the Open Leg Stance, Low Block, Inside Block, Reverse Inside Block, High Block, Reverse Punch, Backfist, Palm Down / Spear Hand, Rear Leg Front Kick, Break the Hold. Until then the hero uses stand-ins (`content/dojo/kata-moves.json` marks them): the fight stance for the Open Leg Stance, the counter move for blocks, the jab for punches and the Strike for kicks. The button icons are code-drawn placeholders.

## Kata moves and stances art draft (2026-11-20, overnight job from Jay)
- **Pinon 1 uses Palm Down / Spear Hand** (Jay, Nov 20). Its beats are added once Jay sends the Pinon 1 steps.
- Jay asked Claude to research every kata technique and the front, horse and cat stances, then animate them in Blender; anything unclear is saved for Jay. Research notes and questions: `docs/kata-technique-reference.md`. Art draft: `incoming-art/claude-kata-moves/` (**not approved, not in the game**).
- Built on the approved hero (same model, rig, layers, camera). One rig addition: a wrist bone (`hand.L/R`) so a hand can open into a knife hand or spear hand and turn palm up or down; older animations don't use it.
- Moves are drawn with the left foot forward, ending on the finished pose (held until the next tap). The right side is the mirror: the game can flip the sprite and use the mirrored direction row.

## Kata moves: Jay's notes on the art draft (2026-11-21)
- **Inside Block goes outside to inside** (Action Zone's way): the fist starts out by the same-side ear and the forearm swings across to stop just past the other cheek, out in front of the face. Same for Reverse Inside Block.
- **High Block** (Jay's drawing, second round): the forearm slopes up across the front of the face, the elbow out and lower by the cheek (where the backfist stops), the fist higher, just above the opposite eyebrow.
- **"Knife Hand Blocks" is gone: that pose is Break the Hold** (David and Goliath step 2). David and Goliath step 12 is Break the Hold too, with its own motion: the arms go up above the head and drop, the hands crossing in front of the face, to finish palms down outside the hips (striking down on the tops of the reaching arms). In the game data both steps use the one Break the Hold button; when the art goes in, step 2 plays `kata_break_hold` and step 12 `kata_break_hold_finish`.
- **Backfist** loads up at the opposite shoulder and swings out to stop just outside the hero's own cheek, the arm nearly straight (a slight bend at most).
- **Palm Down / Spear Hand:** the palm-down hand stays under the spear hand's elbow and tucks back a little closer.
- **Open Leg Stance:** the fists sit a little further out from the body. **Horse stance:** a touch wider.
- **Rear Leg Front Kick, no wasted movement:** the standing foot stays planted the whole time; the back leg chambers in front, kicks, and lands one step ahead as the new front stance. The hero travels forward one stance length (0.56 tiles) during the move; the sprite is drawn centred (starts 0.28 behind the usual spot, ends 0.28 ahead), recorded as `travel` in its JSON for the game wiring. The preview still shows the kick at full extension.
- **Front kick variations (Jay, Nov 21):** a stacked-hands front kick: the legs move exactly the same, but both fists stack one over the other at the hip on the kicking side. Real left-leg renders exist for both kicks (`kata_rear_leg_front_kick_left`, `kata_front_kick_stacked_left`), made from the same poses mirrored in Blender, so the left leg doesn't rely on flipping the picture.

## Kata moves are in the game (2026-11-21, Jay: "Yes, wire them in")
- **Kata practice plays the real moves.** `content/dojo/kata-moves.json` points each button at its Blender animation (no more stand-ins); the hero takes the Open Leg Stance after bowing in and holds each move's finished pose until the next tap.
- **The art loads only when Practice Kata is tapped** (packs `player-<body>-kata`, `-kata-faces`, `-kata-hair-NN` in `tools/art-import/approved.json`, about 3.8 MB for one look), so the Action Zone opens as fast as before.
- **Which foot is forward** comes from the school sheet: every stepping beat in `content/katas/*.json` has `lead` (L or R). The art is drawn left foot forward; a right-foot-forward beat shows the mirror image (the hero is drawn flipped with the mirrored direction's art). A right-foot-forward kick uses the left-leg kick art instead.
- **Kicks:** where the sheet says "catch" (one fist on top of the other at the hip: Basic Form 2 steps 3 and 6, Keon 7-8, David and Goliath 10-11) the beat plays the stacked-hands kick (`anim` on the beat); the others the regular kick. A kick moves the hero forward one full stance (0.56 tiles) with no jump: half when it starts, half when the next move starts.
- **Keon step 3's punch** is thrown with the rear hand without a step (sheet), so it plays the reverse punch art. David and Goliath step 12 plays the Break the Hold finish.

## Basic Forms 1 and 2: steps 3 and 6 go up and down the floor (2026-11-21, Jay's video)
- **Jay filmed Basic Form 1 from behind** (the same view as the game: the hero starts with its back to the camera). The floor pattern is an "I": steps 1–2 left then right; **step 3 goes up the middle, away from the camera (F)**; steps 4–5 left then right at the top; **step 6 comes back down the middle, toward the camera (B)**; steps 7–8 left then right at the bottom; then back to the start, facing the front, to bow out.
- The school sheet's "R" on steps 3 and 6 was read as "right" before; it isn't. Steps 3 and 6 now face F and B in `content/katas/basic-form-1.json` and `basic-form-2.json` (every beat of the step), and in the drafts. Which foot is forward on each beat is unchanged.
- **Basic Form 2 faces the same way as Basic Form 1 (Jay).** Jay's Form 2 video starts partway through, so Form 1's directions are used for it; the video's second half (down the middle, then left, then right) matches.
- **Jay's arrows (Nov 21): ← → ↑ → ← ↓ ← →.** Steps 4 and 5 face right, then left (the three-quarter turn after the step 3 kiai ends facing right). The kata card's arrow line reads the same (test updated).

## The special turn after each kiai in Basic Forms 1 and 2 (2026-11-21, Jay)
- **Jay:** after the kiai (end of step 3, facing the front), the hero reaches the back leg to the rear right and turns a three-quarter turn (left, toward the camera, right) into step 4. The same turn follows the step 6 kiai into step 7 (Jay: "Yes, that's correct"), in both forms.
- **Jay's note on the first draft ("a bit stiff"): the leg reaches first, then the rest turns.** Draft 2: the left leg reaches behind to the rear right while the body still faces the kiai, then the body spins on the balls of the feet and the right foot swings round; then the Low Block (1.5 s in all).
- **In the game it is the first beat's animation** (`anim: kata_special_turn` on the Low Block beat of steps 4 and 7): the student still taps the arrow (→, then ← for step 7), then Low Block; there is no extra button. It is a real render that turns the whole hero, never mirrored, played from the direction the hero faced before the turn; `turn` offsets in its art keep the hero's spot under the picture (like the front kicks' `travel`). If the art isn't loaded the beat plays the plain Low Block.
- **Jay on draft 2: "a deeper reach with the back leg and it's complete. The turn speed is good."** Final: the left leg reaches deep behind to the rear right (a long, low step back), then the spin and the Low Block; 1.5 s. Rendered for both bodies and imported into the kata packs (approved).

## Playthrough fixes (2026-11-22, Claude, overnight; Jay asked for the work list to be done while he slept)
- Touch: a quick tap (0.25 s, under 14 px of movement) in the stick area walks to that spot; holding and dragging is still the stick (the stick area itself, Jay-approved, is unchanged).
- Tutorial: the stones' safe spot avoids the bottom-right quarter (the buttons); reaching the Tower door brings the bow as well as the mat; being level with the glowing spot or past it counts as reaching it.
- Kata practice: arrows never re-face the hero around a special turn; moves tapped during the turn wait in order (260 ms apart) and the bow out waits for them.
- Tower: "Open the chest!" (the treasure room's existing line) shows after a fight when the room's doors wait for its chest.
- Town tour: the door pointer uses a shorter arrow under the "My Dojo" sign. Character screen: "a"/"an" by the belt name ("{aBelt}" in screens.json), Surprise me! at least 130 px, "Hair color".

## Visual overhaul: hero, skins, shop, pets, auras, bosses, decorations (2026-11-22, Claude; Jay away, waiting on his OK)
Jay's request: compete with Archero 2, ABC Mouse, Brawl Stars, Albion Online and Survivor.io (reference pictures in `Art Samples/`); (1) a hero overhaul, (2) skins bought with in-game currency, (3) shop cosmetics and effects, (4) bosses with a total visual change in phase 2 (and phase 3 for the last boss), (5) dojo decorations to buy or unlock with achievements. All on branch `claude/visual-overhaul`; nothing is on `main`. Every name, price and picture below is Claude's pick for Jay to OK or change.
- **"In-game currency" = the coins earned in play (OV-P6).** No real money, no paid currency, no loot boxes, no timers. Rarity (Common/Rare/Epic/Legendary) is only a card frame colour; every price is fixed and nothing is random. Looks never give power; the belt is never covered, tinted or sold.
- **Hero v2** (`incoming-art/claude-hero-v2/`, `upgrade_hero.py`): the approved model, rig and every animation, with a chibi head (1.3x), bigger glossy eyes (iris glow, two shines), bigger hands, soft three-tone shading with coloured shadows, a rim light and a bolder outline. Tints still multiply cleanly. All animations (base, run, kata, stance idles) re-rendered for both bodies.
- **Skins are hero art layers** in three new pick-one groups: outfit (10), hat (9), back (5) (`build_skins.py`). Outfits sit over the gi; the belt is a base layer so it always cuts through in front. Hoods and helmets hide the hair (`hidesHair`). Each skin is its own small pack, loaded only when worn or previewed. Skins aren't in the kata art: kata practice is done in the plain gi. The full-detail promotion art has no skins, so a hero wearing one is drawn from the room packs.
- **Draw order of skin layers:** outfits and back pieces just before the faces, hats on top (`layerRank` in art.ts).
- **Auras** (10, drawn in code, `fx/aura.ts`): a glowing ring under the feet with motes (flames, frost, leaves, sparks, smoke, gold, petals, rainbow, ripples, stars), at the shop effects' depth, so always under danger marks. Reduced motion: a still ring.
- **Pets** (6, Blender, `incoming-art/claude-pets/`): red panda, baby dragon, spirit fox, lucky koi, wise owl, little turtle. They trot after the hero in the dojo, the town and the Tower; in a fight a pet is drawn under every danger mark (FX_DEPTH) so it can never hide a warning. Pets never fight.
- **The Shop is redesigned** (`ui/shop.ts`): tabs Skins, Colors, Effects, Pets, Dojo; a lit stage with the hero wearing the pick (and its aura or pet); glossy rarity cards with price chips; shelves scroll by drag or mouse wheel; one tap buys; a small sparkle (smaller than any real celebration).
- **Decorations** (26, `incoming-art/claude-decor-v2/`): 16 sold in the Shop's Dojo tab (source `shop`, bought once, delivered to storage the next time the dojo opens) and 10 achievement trophies (source `achievement`) given once when an in-game stat reaches its goal: combo 30, 10 Great Counters in a run, 25 floors, 3 clean katas, Star Wall 20, 8 kinds beaten, 100 runs, 2 floor Guardians, level 20, 10 runs. **Real-life trophies (stripes, promotions, class days) are not here:** they stay certified and dated from DojoForge (milestone 12). "Every decoration is earned" now means earned in the Tower, by real achievements, or bought with coins earned in play.
- **Bosses** (`incoming-art/claude-guardians/`, a copy of the Hearth Cook builder so every move, timing, telegraph layer and the lid still work): the **Hearth Cook becomes INFERNO HEARTH** from phase 2 (66%): a cast-iron stove giant with a fire crown, molten cracks, a grate belly, steam vents and iron gauntlets (hotter in phase 3). The **Floor Keeper becomes WARDEN UNBOUND** at half health (cracked mask over a face of light, crown of shards, full halo, wings of light-blades); fight rules unchanged. The **final Guardian (the Lost Lightbearer)** has three forms: the hooded Lightbearer with a lantern staff, the SHADOW COLOSSUS (armoured, crystal shards and horns, stone fists) and the ECLIPSE HEART (a dark core in a gold corona, a ring of crystals, wings of light). Its belt 10 rooms don't exist yet, so its forms are rendered and ready but not in a fight. No red on any boss (red stays for danger marks).
- **The transformation moment:** when a Guardian's form changes, a white flash, a ring of embers and a short shake (only the flash with reduced motion). The Hearth Cook's existing 1-second phase pause covers it. **Open for Jay:** the Nov 18 rule "the boss can't be hurt during its transformation" exists for the Hearth Cook's phase pause, but not yet for the Floor Keeper (that changes its fight, so it waits for Jay's OK).
- **Shop in town too (Jay, Nov 22: "the shop is not able to be accessed from town"):** a Shop button at the top right of the town opens the same looks shop as the Path screen. Closing it after changing what's worn reloads the town at the same spot so the new art loads.
- **Night light keeps a character's colours (Nov 22, Jay saw the hero turn white in town):** characters are coloured by tinting each layer, so the night tint is now multiplied into those colours (`LayeredSprite.setShade`) instead of replacing them.
- **The shop's preview has its own sharp art (Nov 22, Jay: "everything looks too pixelated from the previews, especially the pets"):** one pose (idle, facing the camera; pets facing down-left) rendered at twice the game's resolution, loaded only by the shop. The in-game art stays the same size, so downloads for play don't grow.
- **No Shop button during Sensei's town tour (Nov 22):** one thing at a time; it shows on the next visit to town.
- **Jay's OK (Nov 23: "looks good", "make sure everything is pushed to the live link"):** the visual overhaul goes onto `main`: hero v2, skins, the shop redesign with auras and pets, the boss forms, the shop and achievement decorations, the town Shop button, the night light fix and the sharp shop preview. Still open: whether the Floor Keeper pauses (can't be hurt) while it transforms; it keeps fighting through for now.

## The pro shop, staff, selling, the social town and the coin economy (Nov 23, branch `claude/shop-hub`; Jay: "you don't have to ask" for the sell choice)

- **The shop lives at the Action Zone's pro shop counter.** Standing in front of the counter shows the big Shop button (like the punching bags). The town's Shop button stays as a shortcut.
- **Miss Hannah stands behind the counter** (`content/dojo/action-zone/staff.json`, draft name and lines waiting on Jay's OK): she waves and says hello when you walk up, says goodbye with a bow, and has her own lines after you buy or sell. The space behind the counter is blocked so players can't walk into her. At the counter the camera looks up a little so she and her words are on screen.
- **New staff art (Jay, Nov 23: "rework if needed"):** the Grok-era NPCs of Jay, Hannah and Michael were the old blocky style and didn't match hero v2, so they were rebuilt on the hero v2 model (`incoming-art/claude-staff/source/build_staff.py`): grown-up proportions, a smile, and details from Jay's photos (Jay: short light-brown swept-up hair, bold black glasses, moustache and chin beard, black gi; Hannah: long dark hair with purple ends, freckles, grey-blue eyes, blue gi; Michael: dark wavy hair going grey, grey moustache, warm tan skin, white gi; all black belts). Actions: relaxed idle, wave, bow; 8 directions; one flattened layer (no tints). Preview: `incoming-art/claude-staff/preview/staff-new.png`. **Waiting on Jay's OK.** Jay and Michael aren't placed in the game yet.
- **Selling happens at Hannah's counter too (decided by Claude, as Jay asked):** one place for every trade keeps it simple for kids and makes the real dojo the heart of the town. The shop has a **Sell** tab: tap a piece of Tower gear and sell it for a fixed price by rarity (5 / 15 / 40 / 100 / 250). Worn gear is never shown or sold; two taps to sell ("Sure?"); "Sell all Commons" for a full bag. The equipment screen's "Let go" (0 coins) is unchanged.
- **Tap-to-move stays (decided by Claude, as Jay asked).** It doesn't clash with the social features: a tap on a classmate opens their card instead of walking, a tap anywhere else walks, and the stick's corner (bottom left) always steers. The Party menu also lists classmates nearby, so stick players can invite without tapping anyone.
- **Phrases (draft list of 15, waiting on Jay's OK, `content/social/phrases.json`):** Hello!, Goodbye!, Good job!, Thank you!, You're welcome!, Want to team up?, Follow me!, Wait for me!, Let's train!, Ready!, Great kata!, Nice look!, Good game!, Be right back!, See you in class!. A Say button (bottom right) opens them; the pick shows in a white bubble with dark bold text over the speaker's head for 3 seconds (yours is cream). One phrase every 3 seconds. No free text, ever.
- **Parties:** up to 4. Tap a classmate (or use the Party menu) to invite; they get "{name} wants to team up!" with Join / Not now; invites wait 30 seconds; the same player can't be re-invited for 10 seconds; anyone can turn invites off; leaving passes the lead to the next member. A small party list shows at the top left; party members' names turn green. The rules are in `packages/sim/src/social.ts`, pure and serializable, so the future game server runs the same ones.
- **Real multiplayer isn't connected yet:** it needs the game server and player logins (Nic's DojoForge connection). Until then the town's other players are the pretend classmates of the test link `?crowd=N`, which answer like simple bots (reply to hello, accept most invites, ask you to team up back) so the whole flow can be tried. The launch plan lists the live town as "after launch"; building its pieces now is Jay's call (Nov 23).
- **Coin economy (`docs/economy.md`, numbers in `EARN`):** real training pays the most (promotion 1,000, the biggest coin gift in the game; stripe 300; approved to test 250; sign-off 150), shown on a "Hard work pays off!" card after the real celebration. Clean kata pays 40 (a one-time +150 for each kata's first clean run), Street Smarts pays 100 + 40 per star the first time and 40 for every new star. Repeats of the same kata pay full the first 3 times a day, Tower runs the first 6 times, then less. Nothing is taken away; no streaks, no deadlines. The very first look at real training only notes what was already earned.
- **The Wish:** one look at a time can be starred in the shop; a bar under the coins fills as coins come in. Buying it clears the Wish.

## Jay's Nov 23 notes, round 2
- **Hannah's lines and the 15 phrases are approved** (Jay, Nov 23).
- **Kata coins (Jay):** 250 once for each kata's first run with no mistakes, then 30 for every clean run, 3 for a run with mistakes. No daily limit on kata (the Tower keeps its "full pay for the first 6 runs a day").
- **The chest circle is gone:** the round skin patch inside the gi's collar (`chest_v`) is removed from every hero model (`add_hairs.py`), so the collar meets cleanly; the staff are built from the same models.
- **Six new hairstyles (13-18) for balance** (Jay: many styles looked made for darker skin): spiky, side-swept, long straight with bangs, high ponytail, pigtails, bob. Now 11 straight or wavy and 7 textured. Same build as the Batch 6 hairs (soft shapes, the tinted hair material, inverted-hull outlines), placed on the hero v2 head; the hairline stays above the brows.
- **Character screen:** drag the hero (or tap the arrows) to turn them; the turn-around art is a small pack (idle, 8 directions, every face and hair, 1 MB a body) loaded only on that screen.
- **Hannah** now wears the long straight style with purple ends (one connected piece); **Michael** has broader shoulders and arms (kept subtle).
- **The market is the Street Smarts House (Jay picked it):** a door in town labelled "Street Smarts"; inside, Grandmaster Michael at his desk by the story board (Lessons: every Street Smarts scene with its stars), the Safety Tips poster and the badge wall (one badge per lesson, gold with every star). Michael's name and lines and the five safety tips are Claude's drafts (`content/dojo/action-zone/staff.json`, `content/street-smarts/house.json`), waiting on Jay's OK. Benches for parties to sit together are left for later.
- **Opening cutscene (storyboard approved by Jay):** played in the real town before the tutorial floor, about 25 seconds, Skip at any time: kids training and petals, the Tower's light flickers and breaks into a dim cracked orb, small Shades slip into the Tower, the colours fade grey-blue, the hero steps out of the dojo and walks to the Tower, the title, then the tutorial floor (the old story text cards are skipped after it). Words in `content/tutorial/intro-cutscene.json`. Test link `?room=intro`.
- **Jay's OK (Nov 23: "everything is working good", "Yes, go live"):** the pro shop, selling, phrases and parties, the coin economy, the staff art, 18 hairstyles, the drag-to-turn character screen (now full detail), the opening cutscene and the Street Smarts House go onto `main`. Michael's lines, the safety tips and the cutscene words stay as written until Jay changes them.

## Grok playtest fixes, batch 1 (2026-11-24, branch `claude/playtest-fixes`)
Grok's three-persona playtest and hand-off report (`docs/reviews/grok-playtest-2026-11-23.md`); Jay OK'd batch 1 (safety and quick fixes).
- **The live link is player-safe:** Cloudflare builds `main` with `WORKERS_CI_BRANCH=main`, and `apps/client/vite.config.ts` then builds in beta mode (no Testing button or screen, no test links). Preview links (other branches) and local runs keep them for testing.
- **Grown-up check:** "type the answer to forty-seven plus twenty-six" on a number pad (two two-digit numbers in words, 21-49 each; no choices to guess). Wrong answer or Back leaves, as before.
- **Party invites start Off;** the player's choice is kept on the phone (`dojo-ascent-invites-on`, cleared by Erase progress).
- **Taps:** the tutorial's door arrow walks to its door (and closes Sensei's tip); Got it ignores taps for 0.25 s after it closes; arriving on the TOWN mat, a push or tap toward the door leaves at once; Sensei's tour box keeps room for three lines so Next stays put; Street Smarts buttons answer only a press that started on them and not in their first 0.35 s; the Bow line bounces with the button when something else is tapped (the Bow still comes first).
- **Shop decorations reach storage on any dojo entry,** not only with a bow (the lantern bug). The Welcome home card lets a tap through to the Board's tabs. Sensei's waiting tour line hides while decorating. The Monster Journal opens on the first page with a met card. A kata sign-off now reads "Kata" (no "later update").
- **Street Smarts "Back" from the house** reads "Back to the house" (it returns there by design, Nov 23).
- **Checked, not bugs:** kata practice counts right moves (no per-step hint by design: the student knows the form from class); the Decorate move choice is remembered; the run timer stops in menus; the Blessing counts down per counted run; Michael's desk is the wall Grok hit. Grok's profile switching on the Testing screen likely caused several of its reports.
- **Waiting on Jay:** the defeat screen (keep the kind words but always pay a little?), the beginner Mash guard (Guided only, or end sooner?), the town Home button and map (batch 2), and whether kata should offer a beginner hint.

## Jay's answers on the Grok playtest (2026-11-24)
- **Defeat screen: no change.** The kind knock-out flow (B-MASHER-d1) stays as it is.
- **No automatic blocking (Jay: "shouldn't be a feature").** The Mash guard (a hit during the hero's own swing counted as a Block until the room's 3rd Perfect Counter, B-MASHER-b/2) is to be removed. Blocks come only from pressing Counter. The wind-up "!" stays Guided-only plus the tutorial floor (already so since Nov 18).
- **Town:** Jay likes a mini map and door signs/labels; asked why a Home button (explained; waits on his pick).
- **Kata:** yes to a guided "watch it first" mode that says each move aloud (the phone's own voice) while lighting the arrow and move buttons, so a new belt gets a refresher before trying. Yes to a "show me the next move" hint; a run that uses it pays like a run with mistakes (3 coins), never the clean-run coins.
- **No Home button (Jay, Nov 24):** walking through town is part of the fun ("grindy"): players pass each other on the way to the pro shop and home, see classmates and skins they didn't know about. The mini map only shows where things are and where you are; it never moves the player. Door signs get a picture and a label.

## Built from Jay's answers (2026-11-24, branch `claude/playtest-fixes`)
- **No automatic blocking:** `COMBAT.counter.mashGuardPerfects` is 0, so a hit during the hero's own swing is a full hit. To keep the white-belt Guided target (kid bot wins at least 75%), Guided enemies now hit at 0.7 of their Power (was 0.75). Without the guard a pure masher no longer reaches the Orange boss on Standard; that old target is dropped. Belt-1 Standard coins per run re-measured (kid 67, masher 61; the rest of the table needs a BALANCE=1 re-measure). The golden fight file was re-recorded.
- **Kata Watch first:** a Watch button on each kata in the menu. The pad plays the kata itself: the arrow lights and the phone's voice says the direction (Left, Right, Front, Back), then the move lights and its name is said while the hero does it (Kiai! on kiai beats); about 55 s for Basic Form 1. It ends with "Your turn!" (Try it / Done). Watching pays nothing. Words in `content/dojo/kata-voice.json` (drafts for Jay); the voice is the device's own (`apps/client/src/audio/voice.ts`), no library.
- **Kata Hint:** a Hint button (and the H key) lights and says the next arrow, or the move once the arrow is tapped. A run that used it pays 3 coins (as with mistakes), never the clean or first-clean coins, counts as played and sets no bests; the result says "Done with a hint." The free glow after two misses on a beat is unchanged.
- **Town mini map:** top left, about 17% of the screen width: the walkable streets, a picture for My Dojo (gold house), the Action Zone (red belt), the Street Smarts House (green shield) and the Tower (purple pagoda), classmates as small dots and you as a bright one. Tapping it does nothing.
- **Door signs:** each town door's name sits on a dark rounded sign with the same picture as on the map, in the place's colour. The pictures are drawn in code as placeholders, for Jay's OK.

## Street Smarts as a cut scene (2026-11-24, branch `claude/street-cutscene`)
Jay: the first lesson ("Lost in the store") was too long (about 35 lines, about 30 Next taps) and needed to show what's happening like a cut scene, stopping only when the player has to decide or do something. Design: `docs/superpowers/specs/2026-11-24-street-smarts-cutscene-design.md`.
- **Art (Jay picked A, a Blender store):** the store (toy shelf, two shelf islands, checkout counter and register, a display, a stack of boxes, carts, the front door, a speaker on the wall) in the Street Smarts House's look, pack `street-store`; six people on the hero v2 model with everyday clothes (no belt): Mom, Dad, a store worker and a cashier in the store's blue vest with a white name tag, a shopper and a stranger. Scripts: `incoming-art/claude-store/source/` (the people reuse `build_staff.py`). Previews: `incoming-art/claude-store/preview/`. Waiting on Jay's OK of the art.
- **Script round 2 (Jay's changes, approved Nov 24):** the kid picks up a toy and Mom walks on; the first answer is "Go to the front and find someone who can help me" (staying put fails at the back of a store with no workers); the helper is picked by tapping a person in the store, and only the worker and cashier are right (grown-ups with kids are no longer a right answer; "a stranger" and "hide behind the boxes" are not); "Say nothing. The worker looks kinda scary." with Sensei's "It's okay to feel shy."; the shopper's offer reworded ("{grownup} is waiting outside. Come with me!" / "{player} doesn't know this person. They didn't say your family's secret word."); Mom's and Sensei's last lines are Jay's own words. Lines over 12 words are split in two, the same words.
- **How it plays:** stage cues in the script (place, walk, face, emote, anim, hide, show, camera, pause) play when a line starts; the words show and are read with them, or after them (`say: after`). Lines move on by themselves once the words are said (or read, with sound off); a tap finishes the moves and goes on. A retry branch never moves anyone (checked when loading), so a not-best answer is talked over, never acted out. Replays show Skip, which jumps to the next question with everyone in place.
- **Sensei is clearly Sensei:** a chime, his portrait rises from behind the caption box in a gold glow with a gold "Sensei" tab and a gold edge on the box, and the phone reads his lines in a lower voice (each speaker has their own pitch). **Claude's call:** Sensei's portrait is Jay's staff character (the head instructor); easy to swap.
- The debug test `packages/sim/test/zz-dbg.test.ts` (a leftover that broke the sim type check) was removed.
- **Aisles (Jay, Nov 24: "kids can be knit picky", add 3-4 aisles):** the store floor now has four shelf units with hanging aisle numbers 1-4: a taller back row (1 west, 2 east) and a lower front row (3 and 4, west only, so the checkout keeps its space and people in the aisles stay in view), split by the middle walkway. The stranger stands in the aisle between 3 and 4. Jay: "everything else is good to go."
## The Tool Belt replaces Seals (2026-11-24, Jay)
- **Design approved:** `docs/superpowers/specs/2026-11-24-tool-belt-design.md`. Every self-defense sign-off gives a tool (a visible move with a cooldown that fires from something the player does); pockets limit tools per run (3, +1 per kata, at most 10); every kata gives a signature move on a Kata button plus a pocket; every kick combo gives a kick with its own job, and a second kick button from green belt. Built in two stages: white to orange first, then green to brown. Plan: `docs/superpowers/plans/2026-11-24-tool-belt-stage-1.md`.
- **Stage 1 words and effects approved** ("Draft is OK"): `drafts/content/tool-belt-stage-1.md` (tools #1–15, Kiai! / Four Corners / Iron Wall, lessons, Tool Belt screen words).
- **Damage shift (Jay):** auto attack 1.0 → 0.6x Power, Great Counter hit 2x → 3.5x Power. Bot measurement before the change (40 runs, Standard): typical kid about -8% damage, skilled +13%, button-masher -21%.
- **Guided counter window 10 → 14 ticks (Claude's call, to keep the white-belt Guided target):** with the weaker auto attack the novice kid bot won only 9 of 20 white-belt runs on Guided (target 15). Hitting softer didn't help (12 at 0.6 or 0.55 enemy Power); a wider window did (13 at 12 ticks, 16 at 14), since countering is now where the damage is. Easy to undo in `DIFFICULTY.guided`.
- The golden fight was re-recorded, and the step-out-vs-Counter pattern check now asks for 1.5x more matched wins (31 vs 16; the total gap grew to -8.9%).
- **Stage 1 built (Nov 24), choices made while building:**
  - Every tool fires only from something the player does (Great Counter, Block, kick, Dash, crowded while fighting, getting hit), then waits its cooldown. The callout ("#7 Palm Heel!") shows one at a time in the top-right corner, under small tool icons with refill rings.
  - **Sensei's Pick fills empty slots:** with Sensei's Pick on, an empty Tool Belt gets the newest earned tools and an empty Kata slot the newest kata move, quietly. Students who already had sign-offs see their tools from the first fight. (Found while testing in the browser: their pockets were empty.)
  - **KATA button:** purple, left of STRIKE, key I on a computer. The move plays even when no one is close (and recharges). Kiai! / Four Corners / Iron Wall use the counter or kick motion until new art.
  - **Seals are gone for players:** the Fighting Style screen's Seal cards are now Tool Belt pockets (cards say "Tool"; one more locked pocket says "Learn a kata!"). The New tool card follows a self-defense sign-off and is smaller than the sign-off card. Sign-off lists say "New tool for your Tool Belt" and "Kata move + a Tool Belt pocket". The Book names each technique's tool. Seal stages and evolution cards no longer show (the rules stay for old saves).
  - **Words Claude wrote that Jay hasn't seen yet:** the three Fighting Style help lines ("Tap a slot, then pick a tool." / "Every move you learn in class is a new tool." / "Pockets full? Pick a tool to swap."), "Learn a kata!", and the two sign-off list labels above.
  - The practice bots now press KATA (a kid or masher when one enemy is close; a smart player for two or more).

## Story Chapters: the tutorial overhaul (2026-11-24, branch `claude/tutorial-overhaul`)
Jay: explain every system through the tutorial so nothing is hidden, with a story, a strong hook and cut scenes, in digestible pieces. Design: `docs/superpowers/specs/2026-11-24-tutorial-overhaul-design.md`; plan: `docs/superpowers/plans/2026-11-24-story-chapters-stage-1.md`.
- **Six chapters (Jay approved):** 1 The Broken Light, 2 Home, Sweet Dojo, 3 Tools of the Trade, 4 The Real Dojo, 5 The Path Up, 6 Friends in Town. About 5 minutes each, each ending on a hook.
- **Play-paced (Jay picked A):** a chapter opens after one Tower climb of the player's own since the last chapter (tutorial floors and test links don't count). This **overrides the "one new system per session/day" rule for story chapters**; Welcome Week and the first-time lessons keep their own rules.
- **The story hook:** one piece of the broken light falls to the hero ("The light chose you."); the **Masked Shade** (draft name) leads the Shades and wants it. Long mystery for later: he wears a faded white belt (a student who quit). He is a **code stand-in** until a Blender model is made for Jay's OK.
- **Saved on the profile** as `story` (chapters done, climbs since the last one, the open chapter's step), so a chapter resumes after the app closes. Saves that already played start with Chapter 1 done.
- **The Home Tour is replaced:** after the tutorial floor, Sensei welcomes the student home and sends them to the Training Station ("Climb once on your own."); the town walk moves to Chapter 4.
- **Chapter card:** when a chapter is ready, the Home Dojo shows "Chapter n: Title" with Start and Later; Later keeps it waiting.
- **Chapter 2's mess is scripted and looks-only:** dust up to 60% of the normal cap, cleaned like any dust (and earns Calm Mind like any clean). Nothing is removed or blocked.
- Sensei lines with no button now keep only their own height (all walk-there stops), so they cover less of the room.
- All chapter words are Claude's drafts in `content/tutorial/chapters.json` (`placeholder: true`), 8 words or fewer each, waiting on Jay's OK.
## Street Smarts lessons 2-5 (2026-11-24, branch `claude/street-lessons`)
- **Jay picked the four topics and approved the scripts** (Nov 24: "Yes, these four"; "Yes, build them"). Design: `docs/superpowers/specs/2026-11-24-street-smarts-lessons-2-5-design.md`.
  - 2, park (6-9): candy from a grown-up you don't know.
  - 3, bus stop (10-13): a car offers a ride.
  - 4, playground (6-9): a kid picks on you at recess.
  - 5, home (10-13): someone online asks where you go to school.
- **Jay asked Claude to do all the Blender work and put the lessons on the live link without waiting for him.** So the new art (four places, a crossing guard, a teacher, three kids, a car) went live without his separate OK. It stays open to his changes.
- **Claude's calls:**
  - Six short connecting lines (listed in the design).
  - The park stranger is played by the store's shopper art.
  - The driver never leaves the car.
  - The ball changes hands as one pop-up.
  - Lines may be up to 14 words for ages 10-13. The store and the 6-9 lessons stay at 12.
  - The Mom/Dad question asks about each place, and the playground (with no grown-up) skips it.
- **Unanswered check questions,** kept as written until Jay says otherwise:
  - the line "Don't tell your parents. It's our secret." (online lesson);
  - "Push them" as a wrong answer;
  - Sensei's end lines.

## Nov 25: the Bible and the prayer menu (Jay)

- **Jay asked for a Bible on the red box at the edge of the mat,** in the exact middle, that opens a prayer menu: a gentle note on top about what prayer is and is not, then 5-7 short prayers for kids or adults who have not prayed before.
- **Jay approved the plan and every word (Nov 25: "Yes, build it"):** the note ("What is prayer?", "Prayer is not", the Amen line) and seven prayers (My first prayer, Thank you, Before class, When I'm scared, I'm sorry, For someone else, Bedtime). The words live in `content/faith/action-zone-prayers.json` and are not to be reworded without him.
- **Not added:** the Lord's Prayer. Claude asked whether to add it and which wording Action Zone uses; Jay did not answer, so it is left out until he asks.
- **Claude's calls** (Jay can change any of them):
  - The hero reaches the Bible from the mat side, because the parent seats are right against the lobby side of the box. Tapping the Bible walks the hero there.
  - A "Read to me" button says the note or a prayer aloud with the phone's own voice.
  - A soft gold glow under the Bible so it reads as something to walk up to.
  - The Bible picture was made in Blender with the dojo's toon look (`incoming-art/claude-az-inside/source/make_bible.py`). **New art: waits for Jay's OK.**
  - Reading a prayer gives nothing in the game and nothing is saved or counted. It is never a lock, a quiz or a reward.
- **Live (Nov 25):** Jay asked for it on the live game after the preview was up, so the Bible picture went live with it.
- **The Lord's Prayer (Nov 25, Jay: "add the Lord's Prayer too"):** added as the eighth prayer, in the King James wording of Matthew 6:9-13, word for word (the faith pack's reference translation). **Claude's call on the wording; it is on the preview only and waits for Jay to confirm the wording before it goes live.**
- **Lord's Prayer wording (Jay, Nov 25: "Trespasses wording"):** the game shows the traditional wording ("who art in heaven", "on earth", "forgive us our trespasses, as we forgive those who trespass against us", "for ever and ever"). This replaces the King James wording Claude first used. Jay asked for it on the live game.

## Nov 25: automatic block back on Guided only (Jay)

- Jay: "Yes, add it", after the coin re-measure showed a button-masher losing almost every climb even on Guided.
- The Mash guard is now a difficulty setting (`DIFFICULTY.*.mashGuardPerfects`): **Guided 3** (a hit during the hero's own attack swing counts as a Block until the room's 3rd Great Counter, then it switches off for that room, as before Nov 24), **Standard and Challenge 0** (no automatic blocking, Jay's Nov 24 rule stands there).
- Guided monsters hit at **0.75** of their Power again (Claude's call). The 0.7 from Nov 24 was only there to make up for losing the block. With both back, Guided plays as it did before Nov 24.
- Measured on Guided (coins per climb, 101 = a full win): kid bot 96–100, button-masher 82–89 (was about 61 without the block). Standard and Challenge are unchanged.
## The Story of the Light, version 2 (2026-11-25, Jay)

- **Draft:** `docs/story-of-the-light-v2.md` patches holes in Jay's Nov 25 story (how the light broke into pieces, the timeline, why Sensei can't bring Eli home, the confessions, Guardians never being people) and adds Mara, three mysteries and Eli's notebook pages.
- **Jay's answers:** add Mara (Eli's old training partner); Eli was one step from black belt; Mara forgives Eli in the town square (Claude's reading: still at Red/Black, after walking away at Red); the Part 7 safety line on secrets is OK; write the notebook pages (30 drafted); the hero's scripted pride at Yellow is OK.
- **Sensei's three new lines approved (Jay, Nov 25).**
- **Whole story approved (Jay, Nov 25):** the 30 notebook pages as written, and the version 1 questions: keep "Eli"; only the ten wall verses; name Jesus only in a few big moments; keep Sensei taking the hit at Blue; Sensei is a made-up character; Claude suggests Yellow Guardian ideas when that belt is built; nothing missing.

- **Nov 25 (Jay): Basic Form 1 has 20 steps,** one per move. Moves 5 and 13 pass through a Cat Stance before the Low Block steps out into the front stance.

## Nov 25: Story v2 words in the game (Claude, from Jay's approved story)

- The opening, the Chapter 1 ending and the start of Chapter 2 now use the approved lines word for word: "God gave this town a light." / "Last winter, it broke." / Sensei: "The light found you. It wasn't luck." / Eli: "I have to fix this myself." / Sensei: "That was Eli. He was my student." / "We're going to bring him home." / Sensei: "When the light is missing, a room gets dark fast."
- Kid lines stay 8 words or fewer, so Sensei's 10-word Chapter 2 line shows as two bubbles ("When the light is missing," / "a room gets dark fast.").
- Lines the story doesn't give were left as they were: "Shadows slipped into the Tower.", "One small piece fell to a student.", "But one student wasn't afraid." (Jay may want this one changed: in v2 the hero did nothing special to deserve the light), "The Keeper dropped a piece of light!", "Who's that?". The replay story cards use the same three opening lines.
- Pictures are unchanged: Eli is still drawn as the Masked Shade code stand-in (SC-4), and in Chapter 2 the little Shadows still bounce and leave by the door.
## Nov 25: the Yellow Guardian is the Loom Keeper (Jay)

- Jay picked the Loom Keeper from Claude's three ideas (`docs/yellow-guardian-ideas.md`): darkness over the tailor's shop. Freeing it reopens her shop, which is where the blanket the hero gives Eli at the Yellow Gate comes from.
- Claude's full version for Jay's OK: `docs/yellow-guardian-loom-keeper.md`. The Yellow floors keep the Sunrise Garden art (the tailor's dye garden), the boss room is a weaving loft, three moves (Spool Drop, Thread Line, Big Cloth), and the lines. Nothing is built until Jay OKs it.

## Nov 25: the Loom Keeper is built (Jay: "Yes, build it")

- **Two new kinds of attack** (`"area"` on an enemy attack): `"line"`, a thread wall to wall through where the player stands (`lineAxis`: across, down or both, taking turns), and `"cloth"`, a cloth over the player's side of the room (split down the middle) reaching `areaRadius` past the player. Both are dash-only and placed when the wind-up starts. They keep their size when a Guardian is drawn 1.5x bigger.
- **Claude's calls while building:** the cloth reaches 1.8 tiles past the player (not half the room) so one Dash always clears it, the existing GUARD-SCALE-01 rule. Health is 490, not 520: 520 broke the 80-hit boss limit for a strong Yellow belt. Two small Swarmer waves in the Weaving Loft, as in the other Guardian rooms. The boss calls no helpers itself.
- **Yellow floors:** the `sunrise-garden` set is on: 8 rooms (Dye Beds, Cotton Rows, Trellis Walk, Spinning Shed, Sunrise Race as the 90-second challenge, Seed Shed, Garden Well, The Weaving Loft) with swarmers, shields, Boppers and a Brute in later rooms. The room names are Claude's drafts. Yellow belts no longer meet the Floor Keeper again.
- **Stand-in look until the Blender model:** the Floor Keeper's two forms recoloured grey-lilac; the second form ("the coat tears") at a third of its health.
- **New boss lines field:** `senseiAtDoor` (said when the Guardian's room starts) and `senseiAfterWin` (after the faith line, if any). Only the Loom Keeper has them.
- **Not built yet:** the Monster Journal entry (needs a trophy picture), the tailor in town and her shop reopening (with the story chapters), and the Blender model.
- **Blender art (Claude, Nov 25, waiting on Jay's OK):** built from the Floor Keeper's rig and animations (`incoming-art/claude-guardians/source/build_loom_keeper.py`, `render_loom_keeper.sh`), so animation names and timings match the game. Coat form: a hooded coat of grey cloth, two soft glowing eyes, a giant wooden spool for a right hand, gold stitches and spool buttons, trailing threads. Torn form (from a third of its health): ragged strips, the stitches split into light, the spool glows gold, loose gold threads circle it. It replaces the grey-lilac stand-in in the game (`enemy-loom-keeper` and `enemy-loom-keeper-f2` packs, about 8–9 MB each, packed like the Floor Keeper's second form). Review sheet: `incoming-art/claude-guardians/loom-keeper/review-sheet.png`.

## Nov 25: the Loom Keeper redesigned (Jay: "this definitely should not feel like the same fight")

- Jay OK'd Claude's redesign (the list in `docs/yellow-guardian-loom-keeper.md`, "Redesign"): it fights from a distance, the Spool Toss yo-yo (a Great Counter on the return knocks it dizzy), sticky threads that slow walking for 4 s (never a Dash, never hurt), a loom phase from half health (three Spool Pegs around the room, it can't be hurt until they break, then it tumbles down dizzy for 3.5 s), the torn form with the Big Cloth, no Swarmers, and its own animations.
- **New rules in the game engine** (data fields, so later bosses can use them): `keepAway`, the `spot` area (a counterable circle thrown onto the player), `followUp` on normal attacks with `dizzyTicks`, `sticky` threads, `summon.around: "room"`, `stillWhileHelpers`, `dizzyAfterHelpers`. A second hit that lands on the player is never dropped for starting off screen.
- **Balance:** typical Yellow bots beat it 40 out of 40 times on Guided and Standard, taking little damage; the kid-style bot beats it every time it gets there. It is the longest boss fight so far (about 20 s for a typical player, against 12–14 s for the White and Orange bosses), because of the loom phase.
- **Bots** now go for called helpers while a lidded boss can't be hurt (this also applies to the Hearth Cook; its tests still pass).
- **Draft for Jay's OK:** the loom-phase Sensei line "Break the three spools. Then it falls!" The Spool Pegs are the gold practice dummy until they get Blender art.
- **Jay OK'd the loom-phase line (Nov 25):** Sensei: "Break the three spools. Then it falls!"
- **Spool Peg Blender art (Claude, Nov 25, Jay asked for it; waiting on his OK):** a short wooden stake on a round foot with a big spool wound in glowing gold thread, a loose gold thread curling to the floor, a soft gold glow and a few sparkles. Idle: a slow bob while the spool turns; hit: a wobble; defeat: bursts into light and sparkles. `incoming-art/claude-guardians/source/build_spool_peg.py`, house standard (80 px per tile), 0.3 MB. It replaces the gold practice dummy. Review sheet: `incoming-art/claude-guardians/spool-peg/review-sheet.png`.
- **Jay OK'd the Spool Peg art (Nov 25):** "Looks good to me."

## Nov 25: all of today's work is live (Jay)

- Jay: "Go ahead and push everything through to live ... anything we don't like we will tweak." The Story Chapters (SC-1) words, the Loom Keeper's redesigned look and fight, and the Guided automatic block went live without a separate phone check first, by Jay's choice. Tweaks come from the Grok bot's playthrough report and Jay's play.

## Round 3 playtest: a lost run pays a little (Jay, Nov 25)
- **Jay: "Small reward on loss."** This replaces the Nov 24 "Defeat screen: no change." The kind words stay exactly as they are.
- **XP:** every lost run pays a flat `PROGRESSION.xpLoss` = 6 XP (half a battle room), on top of any rooms it cleared. New players' catch-up doubles it, so a new white belt sees +12. A rest before the first room, a win, and a test-link run get none of it.
- **Coins:** lost runs already paid 60 coins (`COINS.run`), but the Last climb scroll never showed coins, so kids saw "+0 XP" and a wall of zeros. The scroll now has a gold **Coins** tile (any run that paid coins). Tile order: Rooms, Great, Combo, Coins, XP, Time. Narrow scrolls show the first 4 (XP is the fill bar), up to 600 wide show 5, and wider ones show all 6.

## Grok Orange belt report fixes (Jay, Nov 26)
- **Jay approved fixes 1-10 from the report, except 5 (KATA).** KATA waits for a talk with Jay about what each kata's signature move gives.
- **The losing screen stays as Jay already changed it** (a little XP and coins on every run); the report's "say you lost" idea is not taken.
- **Bow keys:** E, Space or Enter bow at the door, besides tapping Bow.
- **Last climb after a new belt:** a climb from a lower belt isn't shown; the scroll says "New belt! Your {belt} climb starts here." (draft words, Jay can change them).
- **Promotion coins** are part of the ceremony wherever it plays (the Board or the dojo), saved at once so nothing pays twice.
- **Work split (Jay, Nov 26: two more sessions):** each session has its own files and branch; only this session writes the logs.

## Opening cutscene polish (Jay, Nov 27)
- The Shades enter at the bottom of the Tower's door (tile y 0.15). The old point (y -1.6) sat on the Tower wall.
- The light piece is caught and tucked into the hero's gi (Jay chose option A; replaces carrying it at the hands, which looked strange). It's Blender art: the hero's `tuck` animation with a `prop-shard` layer, facing the camera only. It's held and tucked at chest height, never near the mouth (Jay: "it looks like they are eating it").
- The catch is the moment the colour comes back (Jay, Nov 27): the light blooms around the hero, the grey fades out of the town, and a soft glow stays on the hero. The colour stays restored for the rest of the scene.
- When a tip or menu pauses the Tower (not a door fade), everyone's last movement is cleared, so the hero and monsters play idle instead of running on the spot.

## Hero v3: sharper hero and a natural jog (Jay, Nov 27)
- **Jay approved hero v3** ("Yes, use it") after round 2. In round 1 he liked the sharpness, the sway and the head bob, but the arms "look crazy" and the head was pushed forward "like a bird running". He wants it to look like a real athletic person jogging.
- **The jog:** much less forward lean (the old run leaned about 23°, now about 11°), face level, arms a bit calmer than the old run and out at the sides, more shoulder sway and bounce, and a small head bob a beat behind. Settings are the defaults in `incoming-art/claude-hero-v3/source/hero_v3.py`.
- **Uniform detail:** darker cuffs at the sleeve ends and trouser hems, and a clearer crossed collar. The belt tails sway a little (clamped so crouched moves stay calm).
- **Sharpness: 1.5x, not 2x.** The hero is rendered at 192 x 240 (was 128 x 160) and drawn at 1/1.5 (`"res": 1.5` on the hero packs in `tools/art-import/approved.json`, read by `characterArt` / `LayeredSprite`). This matches the Brute's sharpness on screen (about 1.6 picture pixels per game pixel). 2x looked almost the same but made the hero's files about 2.75 times bigger, against 1.8 times at 1.5x. The hero's art was already 157 MB of the 252 MB total.
- Built on the intro session's blends, so the `tuck` animation and the `prop-shard` layer are kept.

## Dec 3: falling stones and tutorial loot (Jay)

- **Falling stones fall smoothly** ("the rocks falling feels boxy"): the drop is counted between the rules' ticks with the screen's clock, starts slow and speeds up, a shadow grows under it, and dust and a small shake mark the landing. The warning circle and timing are unchanged.
- **Tutorial chests hold set rarities, never random ones:** the vault gives 1 Everyday + 1 Special, the boss chest 1 Special; no two are the same piece. Enemies and grades drop nothing in the tutorial. So the first Rare is found in the real Tower (`TUTORIAL_FLOOR.chestItems` in `packages/sim/src/run.ts`).
- **Everyday items never shine gold** (gold is the Legendary colour, so they looked Legendary): their reveal uses a warm white.

## Dec 10: smooth hero motion comes from Jay's own movement

- **Jay picked "option C" (Dec 10):** follow his joints in his reference videos with a free tracking tool, then clean the result by hand rules (curved paths, hips before hands, no sliding feet). He approved installing the tool (MediaPipe Pose) on his PC; it lives outside the repository in `C:\Users\Muth3\dojo-mocap-venv`.
- **Jay's videos never go into the repository** or the game's files. Review pages that show the video stay in a `build/` folder that is not committed.
- **The videos are the reference for correcting the drill moves** made in the earlier sessions (self-defense #1-15 and the kick combos). First correction found, #1: left open-hand parry across with a crossing step, RIGHT-arm outside block, turn to the right, left then right punch.
- **Claude's calls, waiting on Jay:** 30 pictures a second for the new moves (was 20); the sample plays at about 1.6 times Jay's slow demonstration with the pauses cut to a fifth.
- **Jay (Dec 10): go ahead and map all 15 from the videos.** He does not need to re-record at full force: striking power is tuned in the script (slow start, fast landing, a short stop at full reach, fist from the hip). The head must stay steady and the body upright in strikes.

## Dec 12: kick combos from video

- **Combo 3 is combo 2 plus the round kick and butterfly kick** filmed on their own (Jay, Dec 12).
- **Combo 1 was made from the first five kicks of the combo 2 video** because its own file arrived empty (Claude; Jay to confirm or re-send).
- **Jumps and front kicks in the combos are drawn by rule** on top of Jay's tracked motion (Claude; Jay to judge in the viewer).

## Dec 14: strike names stay the real ones in self-defense practice (Jay)

- Jay, Dec 14, on the step buttons for #17-30: "keep it thumbs to eyes. at this point of training we have deep talks about the difference between levels of damage to a person. so the names on the strikes can stay what they are. 18 should be ridge hand to throat".
- So the step buttons in Action Zone practice use the curriculum's real names (Ridge Hand to Throat, Thumbs to Eyes). This overrides the kid-safe wording rule in `docs/self-defense.md` for these button names only. The pictures stay non-graphic: no injury is ever drawn (Claude's reading; the icons show a hand shape and an arrow, no target).
- Pinned hair is approved ("the hair is smooth now"): hair is drawn once per head angle and blended, for every filmed move.

## Dec 13: download as needed, draw shared parts once, no phone-only picture format (Jay)

- Jay: make "download art as needed" happen (its own job, after hair); "do the draw shared parts once"; phone-native picture formats are out because people will play on desktop too.
- Hair pinned to the head is built as a test on self-defense #16 for Jay to judge against the old hair (`?hair=baked`). Not approved yet.

## Dec 13: size budget for the whole game (Jay)

- **Raised the same day (Jay): the limit is 1.2-1.4 GB.** Another branch is doing more visual passes that will keep adding size. Compression, and how premium games keep nice art without filling the phone, is to be worked out later.
- Jay: "i would like to keep the entire game under 500-700mb"; 1.2-1.4 GB "would not be horrible". He is not stressing the size of the filmed techniques. So no sharpness cut is needed for them; keep counting the total as art is added.

## Dec 13 (after the phone test): Jay played self-defense #16 on the preview link and said "Looks good"

- Taken as his OK for #16 as built: his motion cut into tap steps, facing the camera, the step names Strike Low and Strike High, and the renders. Not yet on `main`; the other 29 techniques are not rendered yet.

## Dec 13 (latest): how a filmed technique goes into the game (Claude, for the #16 test; Jay to confirm)

- A technique from Jay's video is cut into its tap steps; each step plays its own part of the video and holds its last picture. It is drawn one way only, the way it was filmed (toward the camera), not side-on like the older drill art.
- A drill counts as ready for players when every step has its own filmed art, even if its buttons are also used by drills that still wait.
- Draft, waiting on Jay: #16's steps (Double Knifehand Block, Grab the Arm, Strike Low, Strike High) and the two new button names.

## Dec 13 (late): Jay approved the smooth motion for all of self-defense #1-30 ("1-30 are approved") and OK'd taking #16 all the way into the game as a test (tap steps, real renders, hook-up, phone preview) before the other 29 are rendered. Real renders still need his OK.

Dec 13 (night): Jay approved the self-defense motion for #16-30 as shown in the review page ("the self defense look good and are approved"). This approves the motion only; it is not in the game until the real renders are made and approved. Kick combos 1-3: side view good, front view not; Jay will re-record them at a slightly faster, even pace without pauses.

Dec 13 (evening): in kick combos the hero's hands hold a guard drawn by rule, not traced from the video (Jay: the traced arms were distracting). Awaiting Jay's look.

Dec 13: kick combos re-filmed

- **Kick combos 1-4 come from the dojo videos of Dec 13** (side-on, first take of each); the kitchen takes are no longer used (Claude, following Jay's re-filming).
- **Kick combos are shown from the side as well** in the review page, because a kick aimed at the game's camera is hard to judge (Claude).
- **Partner filming for self-defense** (Claude's advice, Jay to try): three short takes per technique (together, defender alone, attacker alone "shadowing"), different coloured tops, side by side to the phone; try #11 and one joint lock first.
## Dec 3: Three Powers replace the Tool Belt (Jay; branch `claude/three-powers-5f961e`)

- **Jay: the Tool Belt is too confusing for kids** (15 tools that fire by themselves, 7 on the same trigger). Jay approved the replacement design `docs/superpowers/specs/2026-12-03-three-powers-design.md`: **three pressed power buttons** in the Tower: the kick power (today's STRIKE), the kata power (today's KATA) and a **new self-defense power**. `docs/superpowers/specs/2026-11-24-tool-belt-design.md` is replaced.
- **Self-defense powers:** one power per family of five techniques (white #1-5 **Lightning Slip**, yellow #6-10 **Iron Grip**, orange #11-15 **Thunder Throw**). It unlocks at the first sign-off in its family, is the same move at every level, and each further sign-off makes it stronger (levels 1 to 5, five pips on the button). Data: `content/abilities/self-defense-powers.json`.
- **Kata powers:** Kiai! stays; **Kick Rush** replaces Four Corners; Iron Wall is renamed **Breaker Punch** (and guards for 10 ticks). Old saves keep their pick (four-corners → kick-rush, iron-wall → breaker-punch).
- **Practice gives looks only:** clean kata runs in Action Zone (no mistakes, no hint) count toward a power's **Polished** look (5 runs, gold edge) and **Mastered** look (20 runs, sparkle and a star on the button). Never strength (rule 10), never lost. Numbers in `POWER_LOOKS` (config.ts). Self-defense and kick looks switch on with project 2 (Action Zone practice for them).
- **Sign-off cards:** "New power: …" (first sign-off in a family), "… grew stronger (N of 5)" (one card at the final level), "New kata power: …". All smaller than the sign-off card; real promotions keep the biggest celebration.
- **Gone:** the Tool Belt's tools, pockets, the tool row in fights, the Seal-to-tool conversion, `kata-powers.json`, the "New tool" card and the Tool Belt lesson. Old saves drop their tools quietly. Seals stay hidden.
- **Calls Claude made (from the spec; Jay can change any):** (1) self-defense powers cost no Focus and only recharge; the kick power keeps its Focus cost for now; (2) bosses and elites are never held or thrown, they only take the hit; (3) three looks per power at 5 and 20 clean runs; (4) green belt and up use the white to orange powers until a later project; (5) all names and card words are drafts.
- **Builder's calls (this branch):** an old save gets the newest earned self-defense power once, even with Sensei's Pick off; Lightning Slip and Kick Rush slide in small steps and stop at walls; Breaker Punch's guard and punch both start on the press (the effect shows guard, then punch); the KATA press no longer flashes the whole screen (it would cover attack warnings); Thunder Throw's short shake ignores the "brown belt and up" shake rule but respects Reduced motion; the self-defense key on a computer is **U**.
- **Waiting for Jay's OK (drafts):**
  - Names: Lightning Slip, Iron Grip, Thunder Throw, Kick Rush, Breaker Punch.
  - Power texts in `content/abilities/self-defense-powers.json` and the Kick Rush / Breaker Punch texts in `kata-signatures.json`.
  - Cards: "New power: {name}", "New kata power: {name}", "You learned it in class. Tap its button in the Tower!", "{name} grew stronger ({level} of 5)", "Every sign-off makes it stronger."
  - Fighting Style: card name "Self-Defense", "Pick a self-defense power to bring along.", "Learn a self-defense move in class!", help line "Self-defense in class gives you a power.", "Tap a slot, then pick a move.", the slot note "Sensei set up your moves. Tap a card to change them.", trophy line "Power: {name}".
  - Lessons: "You learned self-defense. It gave you a power!" / "In trouble? Tap it to get out."; kata lesson line 2 "Tap it when enemies are close."
  - Because the kick button now shows "SPIN KICK" (never "Strike"): "Your kick button is glowing.", "Kick the practice bag.", "Focus is full! Tap the glowing kick button!", "What a kick!", "Take your time. Tap the glowing kick button!", practice room "Try your kick, COUNTER and DASH."
  - Looks (all drawn in code, placeholders): the six power effects, the level pips, the Mastered star, the teal self-defense button. Screenshots: `docs/superpowers/screens/2026-12-03-three-powers/`.

## Dec 9: Jay's review of the unreleased branches, and the combined beta branch

- **Accepted (Jay, Dec 9, from the review page with play links and pictures):** 1 hero v3 and the livelier motion (`claude/motion-test`), 2 visual polish (`claude/visual-polish-cbf969`), 3 art alive, the rendered title and new Tower ("much better", `claude/art-alive-9e5b6e`), 4 Three Powers (`claude/three-powers-5f961e`). The power effects' art gets its own pass later, one move at a time.
- **Action Zone practice (`claude/az-practice-game-562b1f`):** the menus and setup are right ("it will work great as a training tool"). The animations and directions need work; Jay will record reference videos of every technique. Drills stay hidden from players until the real animations are in.
- **Drill animations (`claude/az-practice-art-df04af`), Jay's notes:** #1 the parry goes across the body, pushing to the attacker's outside, and the double punch goes to the side (kidneys and ribs); footwork video to come. #3 the inside block is with the right hand across the body, then the spin completes and the back fist is thrown with the left hand. #6 and #12: videos to come. Kick combo 1: the second front kick is on the left leg; before the spin kick the leg retracts behind to the hero's rear-left diagonal and plants, then the spin kick. Kick combo 3: the round kick lands across the centreline on the hero's left side, he rotates the opposite way to the spin kicks, chambers the left knee toward the opponent, then jumps into the inside (butterfly) kick with the right leg. A separate session works on these (Jay: "pass the animation work off to another session").
- **Combined branch `claude/beta-combined`:** art-alive (which holds motion-test and visual-polish) + three-powers + az-practice-game + phone-ready (the beta web link). Merge fixes: one clean-practice reader kept; kata clean runs counted once (in `kataCoins`; the practice branch also counted them in `InsideScene`); `senseiCallsBest` kept; the celebration light no longer checks the removed `newTool` card; the art loader keeps both the half-loaded-scene fix and the weak-signal reload. Not merged: `unified-ui` (Nov 23, too far behind; the menus changed since), `green-floors` (after the beta), and the older branches whose work landed another way.

## Dec 12: the rendered title is the real title (Jay)

- Jay: the code-drawn title "is not the proper title screen". The rendered Blender title (art alive, accepted Dec 9) is now on for everyone, beta builds included (`fx/artAlive.ts`). The old title only shows with the test link `?art=old`.

## Dec 12: Blender icons and stage approved (Jay)

- Jay approved the B1 icons and B2 stage ("icons look good, put them in and keep going"). They replace code drawings and emoji across Path, Shop, Create, Board, Equipment, practice and the knock-out card; the drawings stay only as fallbacks while art loads.
- The Action Zone entrance is added to the art list (Jay: "looks very drawn still ... needs to be animated"), ahead of the Path Tower.

## Dec 12: Path Tower and Action Zone entrance approved (Jay)

- Jay approved the Blender Path Tower and the rebuilt Action Zone entrance ("Yes, put both in"). The entrance keeps ribbed metal walls and roof (the real building) and blank notice boards. The old entrance only shows with `?art=old`.

## Dec 13: all overnight art approved and in the game (Jay)

- Jay looked at all 12 batches of overnight art (`docs/art-polish-2026-12-13.md`): "all good, put them in." The open choices keep the defaults as delivered: Star Wall targets stay body-shaped, the Seal medallion rings are bronze, the Advancing slot is cyan. On the town map the small Path Tower icon is used, not the B4 tower (it read as stacked trays).
- The town pack is now lossy WebP at quality 90 (1.2 MB instead of 5.2 MB lossless). Tower floor tiles are imported with edge padding (`"extrude": true`) so no grid lines show between seamless tiles.
- The sharper hero loads only the hair and outfit the player wears (one pack per hair and per skin). The normal hero shows until it arrives. It adds about 48 MB to the repository, but a player only downloads a few MB.
- The sharp test (`?sharp=1`) is still undecided. It needs a check on Jay's phone.
- Fable takes over after this (Jay, Dec 13).

## Dec 13 (later): effects v2, pets v2 and the Home Dojo list (Jay)

- Jay on the new auras: "YES those visual effects are much better... the lighting is amazing. Please redo all of the effects in the game to this standard." Shadow Smoke was "a bit too dramatic, almost evil feeling", so it was made smaller, more violet than black, with twinkles. All ten shop auras are now the v2 painted loops (32 frames, four layers; the glow layers are drawn as added light).
- Aura layers over the hero are drawn at 70% in the Tower, so every warning stays easy to read.
- The six power effects (Lightning Slip, Iron Grip, Thunder Throw, Kiai!, Kick Rush, Breaker Punch) play painted light from the new `power-fx` pack. The glow is tinted the belt colour and drawn normally (so the colour stays true on a pale floor); only the white core is added light. Polished adds a gold edge, Mastered ends with gold twinkles, as before. The old code drawing stays as the fallback. Jay has not yet seen these in the game.
- Pets v2: pets are rebuilt as real models at hero sharpness with sit, happy jump and a trick. Six new pets are planned: panda cub, tiger cub, shiba pup, crane, moon rabbit and a rare phoenix chick, all bought with earned coins. Only the Spirit Fox is rebuilt so far (preview only, not in the game).
- Home Dojo trophies and decorations (`docs/dojo-trophies-decor-ideas.md`): any order, all of it gets made. Board breaking, tournament team, demo team, summer camp and Student of the Month are real at Action Zone (their trophies wait on Nic's feed). Seasons are OK and return every year. No Dojo Cat walking around the room. The Nunchaku Stand stays.
- Jay (Dec 13, after seeing the previews): the power effects "look cool", the layered auras are "great", and he loves the rebuilt Spirit Fox, so the other pets are built the same way.
- **Tapping your pet makes it do its trick** (Jay). No menu for now; a tap is enough.
- Seasons (Jay): seasonal items come back each season, and each season also brings new items. A player who missed something can catch it the next time that season comes round.
- **Pets v2, all twelve (Dec 13):** the six first pets are rebuilt and six new ones added, each a real model at the hero's sharpness with five animations (stand, walk, sit, happy jump, trick). Tricks: Spirit Fox floats with flaring foxfire; Red Panda rears up "ta-da"; Baby Dragon breathes a puff of fire; Lucky Koi leaps a loop; Wise Owl turns its head right round and winks; Little Turtle tucks in and spins; Panda Cub does a forward roll; Tiger Cub wiggles and pounces; Shiba Pup chases its tail; Crane holds the crane stance; Moon Rabbit backflips among its stars; Phoenix Chick rises in a swirl of fire.
- In the game a pet sits down after standing still for 6 seconds, jumps for joy when the hero wins a room, does its trick when tapped, and does it by itself now and then (not with Reduced motion). The shop's big preview shows the trick.
- **Waiting on Jay:** the six new pets' names, prices and belts are my proposal: Shiba Pup 1,500 (White), Panda Cub 2,000 (belt 2), Tiger Cub 2,500 (belt 3), Moon Rabbit 3,000 (belt 3), Crane 3,500 (belt 4), Phoenix Chick 6,000 (belt 5, the rare one). All bought with earned coins.
- Each pet is 0.9 to 2.3 MB and only the worn pet is downloaded during play (the shop loads one shared 2.4 MB preview pack). All twelve add about 19 MB to the app itself; if that is too much, the sit, jump and trick can be stored in fewer directions.
- **Jay on the pets (Dec 13):** Spirit Fox, Red Panda, Wise Owl, Little Turtle and Shiba Pup are good as they are. The six new pets' prices and belts are approved as proposed ("the game logic is up to you"). New tricks he asked for: Baby Dragon, a bigger fire that lasts longer; Lucky Koi, a small winding river appears and it slides down it; Panda Cub pulls out bamboo and sits back eating (a kung fu panda comes later); Tiger Cub bats a ball of yarn about until it rolls away, then wiggles and pounces; Crane ends its stance with a chambered jumping front kick; Moon Rabbit jumps over a full moon that appears; Phoenix Chick burns up, then bursts from its ashes with its spin and flare.
- A trick can now be its own length (2 to 3.7 seconds).
- **Home Dojo decorations v3, batch 1 (Claude, Dec 13; **Jay OK Dec 13: "Yes, keep them"**, art, names and lines):** 24 new pieces from the ideas list. Three Tower find sets of six (Tower Path on White floors, Sunrise Garden on Yellow, Ember Kitchens on Orange) and six pieces of training gear (heavy bag, speed bag, kicking shield, bo staff rack, breaking board stack, foam nunchaku stand).
  - **Where they come from (Claude's call):** a set's pieces are found only in chests on that belt's floors, and a floor gives its own set's missing pieces before anything else, so a set fills up while the student is on that belt. The older surprise pieces are still found on every floor. The training gear comes from Class Chests, after the 13 earlier class pieces (so it rewards real classes).
  - **Sharp art:** the new pack is stored three times sharper than the room's older art (new "mul" option in the art import). The older decorations and the room itself are still on the blurry list.
  - **Not built yet:** the small sparkle for a finished set, and using the gear (punching the bag, and so on).
- **Home Dojo decorations v3, batch 2 (Claude, Dec 13; **Jay OK Dec 13: "yes keep them all"**, art, names, lines and prices):** 24 pieces for the Shop's Dojo tab, bought with coins earned in play, once each. Furniture (8), walls and windows (8), garden and friends (8). Prices 300 to 1,800 coins and belts 1 to 3, in line with the 16 shop decorations already there (Claude's call; Jay said earlier that prices and belts are up to me).
- **Jay's overnight brief (Dec 13):** spend the time making the game look better, starting with combat and the Tower climbs ("this is the video game part ... should be visually appealing and have plenty of aspects that keep kids coming back"), then other areas. After that, more Home Dojo objects with a martial arts focus: a full set of the weapons the school teaches as decorations: bo, sai, tonfa, kama, Chinese double-edged straight sword, nunchaku and escrima sticks.
- **Combat hits use the painted light (Claude, Dec 13 overnight; waits on Jay's look):** ordinary hits, heavy hits and the Perfect Counter now also play the painted pieces made for the power effects (a burst where a hit lands, a sweep across the enemy, a ring of light on a Perfect Counter). No new download: the art was already in the game. A beaten enemy now lets its light go in a warm ring and a burst with a few glints (bigger for Guardians and other bosses) before its light flies to the hero. When the last enemy of a room falls, two wide rings of warm light sweep out from the hero and a few glints twinkle (about half a second; kept smaller than any real-achievement celebration). When the doors open, each gets a ring of painted light and a few glints in its own colour. The older code-drawn sparks stay underneath and as the fallback, and reduced motion still skips all of it.
- **Decorations v3, batch 3: the dojo weapons (Claude, Dec 13 overnight; art, names, lines and prices wait on Jay's OK):** seven display pieces, set "Dojo weapons", sold in the shop once each: Bo Staff Display (800, belt 1), Escrima Sticks (900, belt 1), Nunchaku Display (1,100, belt 2), Tonfa Stand (1,200, belt 2), Sai Display (1,400, belt 3), Kama Display (1,600, belt 3), Straight Sword Stand (2,400, belt 4, two tiles wide). They are decorations only; nothing in the game uses them as weapons.
- **Decorations v3, batch 4: more training gear (Claude, Dec 13 overnight; art, names, lines and prices wait on Jay's OK):** six pieces, set "Training hall", sold in the shop once each: Target Paddles (500, belt 1), Sparring Gloves (600, belt 1), Striking Post (700, belt 1), Strength Stones (900, belt 2), Gi Stand (1,000, belt 2), Balance Beam (1,300, belt 3, two tiles wide). The gi on the stand wears a plain white belt so it never suggests a rank.
- **Decorations v3, batch 5: kung fu hall (Claude, Dec 13 overnight; art, names, lines and prices wait on Jay's OK):** five pieces, set "Kung fu hall", sold in the shop once each: Training Rings (600, belt 1), Broken Board Stand (800, belt 1), Plum Blossom Poles (900, belt 2), Quiet Corner (1,000, belt 2), Lion Dance Head (2,200, belt 3).
- **Decorations v3, batch 6: class gear (Claude, Dec 13 overnight; art, names, lines and prices wait on Jay's OK):** four pieces, set "Class gear", sold in the shop once each: Jump Rope (400, belt 1), Agility Ladder (500, belt 1, two tiles wide, can be walked over), Sparring Chest Guard (900, belt 2), Kung Fu Fan (1,200, belt 2).
- **Jay's notes on the Dec 13 preview (Dec 14):** (1) The Creed is signed **Shinan Lowery** (was misspelled "Shihan"), and the line "Which line do you like best?" under it is removed. (2) A basic strike must look like blunt force, not a cut: it is now a chunky "pow" star with soft puffs; only the bigger moves keep the sweep of light. (3) Beaten-enemy light: Jay likes it. (4) The Perfect Counter effect was distracting: turned down (softer screen flash, smaller ring, one faint painted ring, fewer and shorter streaks). (5) The grey end steps on both sides of the parent seats are removed. (6) The school looked low quality on a computer: the inside, the outside and the three staff are now stored at their full render size (80 pixels per tile instead of 48; the inside room's four big layers stop at 71 so each fits one page). This is a first step: sharper than that needs the school re-rendered larger and the room cut into tiles.
- **Jay, Dec 14 (second look at the preview):** the 22 new Home Dojo pieces (weapons, training hall, kung fu hall, class gear: batches 3 to 6) are **accepted** as built: looks, names and prices. The new basic hit (pow with puffs) is loved and stays. The beaten-enemy effect is turned down about a fifth (smaller, fainter, one glint fewer). The bigger re-render of the school is **put off** to another time (Jay's call).
- **Jay, Dec 14 (evening): go live.** "Enough polish on artwork. The game goes live for the beta tomorrow." Everything on `claude/pets-auras` (auras, pets, decorations v3, the new combat and Tower effects, the sharper school, Jay's notes) is copied onto `main`, the live link. The visual pass stops here; Jay is moving to a different area of the project.
- **Beta list (Jay, Dec 14 night; branch `claude/beta-tutorial`):**
  - **One tutorial.** The tutorial is one guide of about 10 to 15 minutes: Tower Path (3 stone waves, was 5), the fights, the treasure room, the Floor Keeper and the Eli scene, then Sensei's walk: your dojo (sweep one pile, place the trophy), the town (Action Zone, the Pro Shop inside it, the Street Smarts house), the Training Board (Gear, Wear best, My Path and the Gate, Fighting Style, Enter the Tower) and a small "Tutorial complete!". **Chapter 2 is story only** (the dark room, the little Shadows, Sensei lights the lamp); Chapters 3 to 6 are not lessons any more and nothing offers them.
  - **No practice dummies.** The first fight room has real Shadows (2, then 3). Tutorial enemies hit at half strength.
  - **Opening words:** "A light once shone over our town." / "It was a gift, meant to be shared." / "Last winter, it broke." (Jay: "God gave this town a light" felt close to blasphemous). The opening shows the light flare, a small hooded figure at the top of the Tower for about a second, a white flash and pieces falling like stars.
  - **Setup screen:** first name and last initial, then real belt and stripes. No grown-up check: the testers are 13 and older (Jay). A Name button in Settings changes it.
  - **Tracking, option C (Jay):** our own play notes to our own small server (no outside tools, never the name) plus a Send feedback box. Details: `docs/beta-tracking.md`. The "Saved on this phone" card no longer says "no tracking tools".
  - **Spin kick:** the Spin Kick plays the filmed `spinkick` animation as soon as that art is in the game (it is on `claude/drill-anim-fixes-4b598a`, waiting on Jay's OK); until then it stays the old punch.
  - **Street Smarts:** answers show in a fixed mixed order, so the best answer is not always on top.
  - **Treasure cards** show one at a time, and the Chapter 1 ending waits for them.
  - **Words that still need Jay's OK (drafts):** Sensei's guide lines and Chapter 2's two lines (`content/tutorial/chapters.json`), the setup screen (`content/settings/setup.json`), the feedback box (`content/settings/feedback.json`), the saved-on-this-phone card (`content/settings/safety.json`), the tester note (`drafts/planning/BETA-tester-note.md`).
- **Jay, Dec 14 (afternoon): "yes everything is approved."** The beta list above went onto `main` for the Dec 15 beta: all its draft words are approved as written (guide lines, Chapter 2 lines, setup screen, feedback box, saved-on-this-phone card, tester note), and so is the spin kick's look.

## Dec 15: smoother combat and a gentle first room (Jay's OK: "Yes, build all four")

- **Gentle first room:** a player's first 3 climbs after the tutorial start with at most 2 waves and one attacker at a time (`FIRST_CLIMBS` in the tuning file).
- **Smooth combat (`COMBAT.smooth`):** (1) enemies keep 0.35 tile of personal space past their bodies; (2) a second red circle only starts from an enemy at least 90 degrees around the player from the first attacker; (3) a second attack waits until the first circle is half full, and two attacks never land within 6 ticks of each other; (4) after an attack lands or is countered, no new attack starts for 7 ticks (8 on Guided). Bosses keep their own rhythm. **Challenge keeps its old attack timing** (only the personal space applies there), because its patterns were tuned around it.
- **Measured (150 computer-played white-belt climbs, Standard, before and after):** time with two red circles up fell from 4-23% of a fight to 2-8%; two attackers on the same side fell from 23-99% of those moments to 0% (19% at the boss, who is exempt, down from 46%); attacks starting within 3 ticks of each other fell from 2-19% to 0-5%; time with no red circle rose from about 34% to about 40%. Damage taken, room time and knock-outs stayed about the same, so the game is not easier, only clearer.
- The recorded reference fight (`fixtures/golden/p-menu2-d-default-run.json`) was re-recorded, because fights now play differently on purpose.

## Dec 15: tutorial notes from Jay's own play-through (Jay's OK on the words: "Words OK, go together")

- **Cleaning pause:** the hero stands still for one second while sweeping, wiping a mat or straightening the rack (everywhere, not only in the tutorial). In the guide, Sensei's line waits for that second.
- **New line after the first sweep:** "A clean space promotes a healthy mind." (replaces "Dust is only for looks. It never hurts.").
- **The guide goes inside.** In town Sensei starts the hero walking to each door himself (the door can be across town; the player's own touch still wins). Outside Action Zone: "This is Action Zone, your real dojo." and the Pro Shop line. Inside: Miss Hannah and the Heavy Bag are each shown as he names them. Then the Street Smarts house: "Street Smarts teaches you to stay safe." and, inside, "Meet Grandmaster Michael. He founded our school." The home door stays shut until those two visits are done. Where the guide has got to is saved (`story.step`: `town-az`, `town-street`, `town-home`).
- **The board guide opens each screen as it is named:** Gear (the Equipment screen), My Path, Fighting Style, the Book, then the board.
- **The old Shop button is gone** from the My Path top bar (the Pro Shop is in town).
- **Two short direction lines were added by Claude and not shown to Jay first:** "Walk in the door." and "Now walk back outside." (`walkIn`, `walkOut` in `content/tutorial/chapters.json`). Jay to confirm or reword.

## Dec 17: Pinon 1-3 and Nahanchi in Practice Kata; one high block for every kata (Jay)

- **Jay approved the motion of Pinon 1, Pinon 2, Pinon 3 and Nahanchi** (mapped from his own videos, with Toni Kennerson's written steps). They are in Practice Kata at their belts: Pinon 1 Blue, Pinon 2 Red, Pinon 3 Red/Black, Nahanchi Brown (each belt also keeps every earlier kata).
- **High blocks are drawn with a longer arm** (1.8 times) so the forearm slants with the fist in front of the brow, one shape for every kata (Jay: "uniform across all katas"). Keon and David and Goliath were re-rendered so theirs match (Jay: "yes, re-render keon and david and goliath too").
- **The kata import goes straight into the live game without a preview link** (Jay: "skip the preview link and throw it right into the live game").
- **Taps (Claude, waiting on Jay's check):** each step is the sheet's count; each tap is one technique. Positions with no button (wind-ups, catches, hands to the hip, feet together, sweeps, chambers, the salutation and close) play inside the next tap's motion (Nahanchi's close inside the last). A count with no technique (Pinon 1 counts 1 and 6, Pinon 3 counts 7 and 10, Nahanchi 1-3 and 14) has no tap. A 45-degree line is tapped as its front or back arrow; where the technique goes to the side of the body (horse stance), the arrow is the way it goes (Nahanchi's `look`).
- **Fourteen new technique buttons (Claude, from the sheets; waiting on Jay):** Outside Block, Knife Hand Block, Reinforced Block, Double Block, Wing Block, Ridge Hand, Hammer Fist, Cross Punch, Double Punch, Elbow Strike, Elbow and Cross Punch, Low Spear Hand, High Spear Hand, Kick and Backfist. Pinon 2's "punch to the face" uses the Punch button.

## Dec 17 (later): Pinon 1 buttons in Jay's terms; 45-degree arrows (Jay, after playing Pinon 1)

- **Diagonal arrows.** A 45-degree line has its own arrow: front-left, front-right, back-left, back-right (`FL`, `FR`, `BL`, `BR` in the kata files), in the corners of the arrow pad (keys Q, E, Z, C). Only a kata that uses one shows them; the others keep the four-arrow cross. The view is unchanged: the hero starts with his back to us, front is up.
- **Pinon 1's taps are Jay's list (27 taps):** High Block / Outside Block, Trap, Punch Across to the left, then the same to the right; Step Up; Front Kick / Outside Block; Knife Hand Block three times; Palm Down / Spear Hand (kiai); Knife Hand Block right (special turn), back-right, left, back-left; Outside Block, Rear Leg Front Kick, Reverse Punch, twice; Push Block back-left; Low Block and High Block front-left, then front-right. (The request said 28; his list has 27.)
- **Buttons:** new High Block / Outside Block, Trap, Punch Across and Step Up; Kick and Backfist is now Front Kick / Outside Block; Reinforced Block is now Push Block. Trap and Step Up neither block nor strike, so no training partner attack comes with them.
- **The motion did not change;** only where the taps fall. Trap and Step Up are now taps with their own clips.
- **Pinon 2, Pinon 3 and Nahanchi** get the same treatment (his terms, diagonal arrows) after Jay approves this pattern.
- **Dec 19 (Jay, after the preview):** Step Up (count 6) goes back-right (the 45-degree arrow), not straight back. Otherwise Jay: "it was right and good to go".

## Dec 19: Pinon 2, Pinon 3 and Nahanchi in Jay's terms, the same way as Pinon 1 (Jay)

- **Jay: "do pinon 2, pinon 3 and nahanchi the same way."** Asked first where Pinon 1 gave no answer; Jay's choices: Pinon 3's turns are taps of their own, the double block names both hands, the cross-body punch is Punch Across.
- **Pinon 2's 45-degree lines get the corner arrows:** low block and face punch back-right (count 4), then back-left (count 5); the spear hands front-left (counts 7-8), then front-right (counts 9-10). In a horse stance the arrow is the way the spear hand goes (the side of the body), as Nahanchi's arrows already are. Taps and clips unchanged (21 taps).
- **Pinon 3 (21 taps, was 19):** count 7, the turn to the rear with the open right hand to the small of the back, is a tap, Hand to Back (back arrow); count 10, the turn to the rear with fists on the hips, is a tap, Fists on Hips (back arrow). Like Step Up, neither blocks nor strikes, so no training partner attack comes with them. Its clips are re-cut for both bodies; the motion is unchanged.
- **Buttons:** Double Block is now **Outside Block / Low Block** (Pinon 3 and Nahanchi); Nahanchi's cross-body punch uses **Punch Across** (the Cross Punch button is gone); Elbow and Cross Punch is now **Elbow / Punch Across** (Pinon 3).
- **Nahanchi:** only the two button names changed; no 45-degree lines, taps and clips unchanged (20 taps).
## U-KIT: one look for every menu (2026-11-23, Jay: "inconsistent artwork through menus... get this on one unified art scheme")
Jay's playthrough: the Training Board (violet glass), Practice Kata (purple with a gold frame) and the Shop (royal blue) looked like three games. References: the pictures in `Art Samples/` (Archero 2, Survivor.io, Brawl Stars, Monster Legends); "premium, sharp, and visually appealing". Jay approved the mockup with no changes, OK'd the two fonts, and asked for **all** menus.
- **One style kit, `apps/client/src/ui/kit.ts`.** Every menu takes its backdrop, panels, ribbon titles, tabs, tiles, chips, medals, bars, pedestals and close buttons from here. Change the look there, never screen by screen.
- **The look:** a royal-blue sky with a faint diamond pattern; navy panels with one thick dark outline (`0x0d1233`), a light inner rim and a shine; gold ribbon banner titles; folder tabs (gold = picked, dark blue = not); rarity tiles (common grey-blue, uncommon green, rare blue, epic purple, legendary gold); a round red ✕ to close; white words with a dark outline.
- **Buttons have one job per colour:** gold = the main action (Enter the Tower, Buy, Wear best), blue = back / secondary, green = go / yes, red = danger, purple = the Book, dim navy = quiet. The shared `button()` maps any older colour onto the kit tone that means the same thing (`toneOf`), so every button in the game changed at once. `buttonFace()` draws just the face for screens that run their own taps.
- **Fonts (Jay's OK, Nov 23):** Lilita One for titles, buttons, tabs and numbers; Nunito (the 700 file for normal, 800 for bold) for everyday words. Both free (SIL Open Font License), bundled in `src/fonts/` (about 43 KB together), no outside service; the game waits up to 2 s for them before it starts. Every `add.text` goes through `kitStyle`: the old Georgia titles become Lilita One and light words get a thin dark outline.
- **Retired looks:** the Training Board's violet glass (`boardTheme.ts` now draws the kit), the mood-A wood and paper frames, the wood button art (`woodSkin` is a no-op while `KIT_ONLY` is on; the art stays packed), the cream-paper detail cards (`BOARD_PAPER` is now an ice-blue card with navy words), the Book's plank backdrop and wood tabs, the Trophy Case's wood cubbies (earned = gold tile, to earn = navy tile, the next one ringed in gold).
- **On the kit:** Training Board, My Path, the Book (Moves, Monsters, Faith, Trophies), Fighting Style, Last climb, Equipment and its item card, Practice Kata (menu, pad buttons, finish card), the Shop (sharper cards baked at screen resolution), the Insight picker (Archero's skill cards), the ceremonies, the run-over and choice cards, the Look screen, the title screen, Street Smarts, the Home Dojo pop-ups, the Star Wall result, volume buttons, the practice room's ◀ Home and the staff Testing screen.
- **Not changed on purpose:** the in-fight action buttons (STRIKE, COUNTER, DASH; their colours and contrast were tuned in Q-PREM-F9), the game world, and drawings inside menus (the chest icon, the gate doors, the training-board station, the shoji wall preview).
- Phaser's own gradient fill streaks on rounded shapes, so the kit fades colours with stacked bands (`fade`).
- Tests: `packages/sim/test/u-kit.test.ts`; older tests that pinned the retired colours now check the kit.

## Dec 16: the one menu look brought onto today's game and upgraded (Jay: "make it look visually appealing and upgrade it from what it was")
- The Nov 23 menu look (U-KIT, above) was never on `main`. It is now merged onto today's game on branch `claude/menu-look`. Where it clashed with newer work, today's features were kept and the look was put on top: the living title picture, the Blender icons and stages, the Shop's Sell tab and Wish bar, the grown-up keypad, the name step and the town signs all stay.
- Upgrades, all in the shared kit so every menu gets them: smooth panel shading (the old stripes are gone), soft layered shadows and a light top edge so panels look raised, a calmer background with a soft light, darker edges and a few slow drifting lights (still with Reduced motion on), small pictures on the Training Board tabs, the Tower standing in the empty Last climb panel, Shop locked tiles that still show the look with a padlock badge, the name and belt screens in the menu look, and glossy buttons in Street Smarts.
- Left as they are: Practice Kata keeps its newer card (made after the kit), and the in-fight buttons and the game world are untouched. No words were changed.
- Not on `main` until Jay OKs the pictures.
- **Later Dec 16 (Jay: "make practice kata match the new menu look"):** the practice menus share one card and one row, so all of them changed together: the navy panel with a gold rim and the gold ribbon title, blue kit rows (Watch and Make it real as dark wells with gold rims), and the Practice chooser's tiles as kit tiles in their own colours (purple Kata, blue Self-Defense, gold Kicks, green Sensei Calls). No words changed.
- **Dec 17 (Jay: no "mystery" features in the Action Zone dojo):** every spot that offers a button has a gold "stand here" ring with two footprints on the floor: the Pro Shop counter, the star wall, the two creed boards, each Heavy Bag, the practice spot on the logo and the Bible. The rings come from the room's data, so a new spot gets one by itself. The guide's Action Zone stop gained two lines after the Heavy Bag: "Stand on the logo to practice your moves." (shown on the logo) and "Gold rings mark every spot to try." (words by Claude; Jay OK'd them Dec 17). During the guide the camera now looks a little below each spot, so it shows above Sensei's words. The bow lines at the mat's edge have no ring (the game already stops the hero there and says to bow).

## Dec 20: the tutorial is the same for every belt; a keep-moving step; Nahanchi in Jay's 20 taps (Jay, after playing as a black belt)
- **Same tutorial for everyone (Jay: "can we balance it so a tutorial play through is uniform for everyone?").** In the tutorial every hero has a brand-new white belt's numbers and fights the white belt's monsters, whatever the real belt. The belt drawn on the hero stays the real one. Real strength and real monsters are back from the first real climb. The Guided / Standard setting still applies (it is the player's own setting, not the belt).
- **Only the moves the tutorial teaches (Jay: a student starting at black belt "dont know what those moves are").** In the tutorial there is no kata power (Breaker Punch...), no self-defense power (Thunder Throw...), no Virtue, no extra Stance and no gear or Charm effect: only COUNTER, DASH and Spin Kick. After the tutorial they appear as before, each with its own short lesson. Code: `tutorialSetup` in `packages/sim/src/progression.ts`.
- **New step: keep moving (Jay: "stay moving just like with the rocks... it ties into life very well").** At the first Shadows, before "walk close": "Shadows! Keep moving, like with the stones." / "Circle them. They can't hit you!"; done when 3 Shadow swings miss ("They missed! Moving keeps you safe."). Each miss shows "1 / 3", "2 / 3", "3 / 3". A swing that lands shows "Oops! Keep moving. Try again." and takes nothing away. The old first line became "Now walk close. You strike by yourself!". **Jay approved the three main lines (Dec 20); the retry line and the reworded "Now walk close" line are Claude's drafts and wait on his OK.**
- **Measured (20 computer-played fights each):** circling wide (2 tiles or more from the Shadows) took no hits at all, but the hero was then too far to strike. Circling tight (about 1 tile) beat both Shadows and was hit by about 1 swing in 7 (2 small hits a fight). So "keep moving" is safe when wide and nearly safe when close; nothing in the fight rules was changed for it.
- **Opening scene:** the fourth yard kid stood inside the wooden stack; moved to open grass. Hair styles 13-18 had no pictures for the catch-the-light animation (the pictures existed but were never packed), so the hair vanished until the hero walked; packed now for both bodies.
- **Nahanchi in Jay's 20 taps** (his list, Dec 20): R Check the Kick, R Ridge Hand / Trap, L Low Block, L Punch Across, L Outside Block, F Outside Block / Low Block, F Backfist / Trap, L Double Strike, R Inside Block, L Double Strike, L Ridge Hand, L Elbow / Trap, R Low Block, R Punch Across, R Outside Block, F Outside Block / Low Block, F Backfist / Trap, R Double Strike, L Inside Block, R Double Strike. New buttons: Check the Kick, Ridge Hand / Trap, Backfist / Trap, Elbow / Trap, Double Strike (Double Punch and Elbow Strike are gone from kata practice). The motion Jay approved on Dec 17 is unchanged; only the first two clips are cut differently (the salutation and the hands pushing down are tap 1; the step, hike, ridge hand and elbow into the hand are tap 2).
- **Claude's readings of Jay's list, for him to confirm:** the hands lowering in front of the belt is Check the Kick; the foot sweep is the "leg hike"; the first half's Ridge Hand and Trap are one tap while the second half's are two (as he listed them); where he gave no arrow (Outside Block / Low Block, Backfist / Trap) the arrow stays forward; Double Strike is a new name on the same hand motion.
## Dec 20: self-defense plays as a full set of the belt's techniques; one technique can still be practised alone (Jay)
- Jay: "the self defense techniques currently play 1 at a time. they should play with all 5 at a time. so the full set for white belt, the full set for yellow, etc. ... there should also be a way to practice just one self defense technique too though. that way if one particular technique is giving a student a hard time, it can be isolated."
- **Full Set:** each belt's tab in Practice Self-Defense has a wide **Full Set** row on top. It plays that belt's techniques in number order as one practice: one bow in, the number of each technique shown and said as it comes up with its own buttons, one bow out and one finish card. Watch on that row shows the whole set.
- **Just one:** the single-technique rows stay under the set, unchanged.
- **A mistake keeps going (Jay, Dec 20: "Keep going"):** a wrong tap counts, the right button lights after two misses, and the set carries on. It never restarts.
- **Counting and coins (Claude's calls, in the plan Jay OK'd):** inside a set each technique counts and pays exactly as it does alone (its own clean-run count, first-clean coins and daily limit), so a set never pays extra. A set with every technique clean also gets its own clean run (`practiceClean['defenseSet:<belt>']`) and a star on its row.
- **Which techniques make a set comes from the data** (the belt each technique is learned at), not a fixed 5. A belt gets a set only when every one of its techniques is ready to play (white to red today; brown has none yet).
- **Words OK'd by Jay with the plan:** "Full Set", "#1–5 · all in a row", "Technique 2 of 5", "Set complete!", "4 of 5 clean", "Every one clean!" (`content/dojo/practice-words.json`).
- Not decided: whether clean full sets should switch on the Polished and Mastered looks of the self-defense powers (TP-2).

## Dec 20: beta tracking gaps closed before the first beta link (branch `claude/beta-tracking-gaps`)
- Jay asked Claude to check the trackers before sending the link to 5-7 testers, then said "Add the gaps". Five additions; none collects a name or anything new about the player.
- **Tester number shown in Settings** ("Tester T-xxxxxx", the same short number as the report), so a parent can tell Jay which tester is theirs. The match between a number and a child lives only with Jay, never in the game or the database.
- **Send feedback** also on the Home Dojo screen and on the knocked-out / rest card (it was only inside Settings).
- **New notes:** `cutscene` (watched or skipped), `setting` (difficulty, less motion, music, sound), `set_done` (a full self-defense set, which used to be counted as its last technique), `feedback_open` (where the box was opened).
- **New word, waits on Jay's OK:** the label "Tester" (`content/settings/feedback.json`). The buttons reuse the approved "Send feedback".
- Not added on purpose: which tester is which child (Jay keeps that list himself), and anything typed outside the feedback box.
- **Saves during the beta (Jay asked how testers keep progress; then "Add it"):** progress stays in the browser on the device, no accounts. The game now asks the browser to keep the save (`navigator.storage.persist`, in `main.ts`; skipped in Firefox, which would show a permission question, and in the phone apps). Jay's note to parents says: add the game to the Home Screen and always play from that icon. Saves that follow the child to any device need accounts and Nic's feed; not for this beta.
## Dec 20 (later): Nahanchi's opening, corrected by Jay

- **The salutation is the ready position, not a tap** (Jay: "I messed up on wording"). The hands meeting plays by itself after the bow, then the pad shows. In the kata file this is `ready` (the motion steps of the ready position); its clip is numbered 0.
- **Then three taps, all with the right arrow:** Check the Kick as the hero steps right (the hands push down and the left foot crosses over), Ridge Hand (the leg hikes into it), Elbow / Trap. The Ridge Hand / Trap button is gone. Nahanchi is now 21 taps.
- This replaces two of Claude's earlier readings: the first half's Ridge Hand and Elbow / Trap are two taps, the same as the second half; and the cross-over step belongs to Check the Kick (`into` on that tap).
- Still Claude's readings, for Jay to confirm: the forward arrow where he gave none (Outside Block / Low Block, Backfist / Trap); Double Strike is a new name on the same hand motion.
- **Approved by Jay (Dec 20):** the two tutorial lines ("Oops! Keep moving. Try again." and "Now walk close. You strike by yourself!") and the copy to `main`.

## Dec 20 (evening): self-defense #27, #29, #30 (Jay)

- **Jay confirmed** Nahanchi's forward arrows (Outside Block / Low Block, Backfist / Trap) and the Double Strike name.
- **#29 and #30: no Hands Up step.** It is implied at this level and would throw mature students off. Its motion still plays, as the start of the first tapped step (Chin and Head; Palms to the Head). Both are now 2 steps. The Hands Up button is gone.
- **#27: Leg Sweep and Slam are one step**, the button "Leg Sweep / Slam" (Claude's name, following Jay's "/" pattern; waiting on his OK). #27 is now 5 steps. The separate Slam button is gone; #22's wrong-answer button that was Slam is now Leg Sweep / Slam.
- The pictures were joined side by side, not drawn again (`join_steps.py`): the motion is the same one Jay approved.
- **Approved by Jay (Dec 20):** the name "Leg Sweep / Slam" and the copy to `main`.
