# Beta tracking and feedback

Built Dec 14 for the first beta (Jay's "option C"): the game keeps its **own** anonymous play notes and has a **Send feedback** box. Nothing goes to any outside company. There is no analytics tool, no ad tool and no tracking tool in the game.

## What it is, in short

- While someone plays, the game writes small notes such as "opened the Home Dojo", "cleared room 2 in 31 seconds" or "was knocked out in room 4".
- Every 20 seconds, and whenever the game goes to the background, the notes are sent to the game's own small server. It lives at the same web address as the game.
- A tester can open **Settings**, tap **Send feedback**, write what they think (or just tap "Bug", "Too hard", "Too easy", "Confusing" or "Fun!") and send it.
- Jay reads everything on one report page that only opens with his secret report code.

If the phone is offline, notes and feedback wait on the phone (up to 500 notes and 20 feedback notes) and go the next time the game is open and online. Tracking can never stop or slow the game: if the server is missing or down, the game just carries on.

## Who is a "tester"

Each phone or computer makes up a random 16-character tester number the first time the game opens, for example `k3v9x0q2m8a1b7c4`. The report shows only its first six characters, like `T-k3v9x0`. It is **not** the player's name and cannot be turned back into one. "Erase progress" (in the grown-up settings) also erases this number, so the phone gets a new one afterwards.

Because the number belongs to the device, one family playing on a phone and a computer shows up as two testers.

## What is collected

Every note carries: the tester number, the session number (1 = the first time the game was opened on that device), how long into the session it happened, the note's name and its few fields. Each batch also carries the game version (the build time shown on the title screen) and a rough device kind (phone, tablet or computer). The server adds its own clock time.

### Notes the game sends by itself

| Note | When | Fields |
| --- | --- | --- |
| `session_start` | The game opens (or comes back after 30 minutes or more in the background) | `w`, `h` screen size; `touch` yes/no; `device` phone/tablet/computer; `os` ios/android/windows/mac/other; `mode` home-screen or browser; `build` game version; `day` the phone's date; `tier` belt number (1 = white); `diff` difficulty; `level`; `runs` climbs finished so far; `beta` yes/no |
| `scene` | A different screen opens | `name` of the screen (Title, Setup, Create, Dojo, Home, Game, StreetSmarts, and so on) |
| `session_end` | Every time the game goes to the background or closes | `secs` seconds actually played this session (the report uses the last one of each session) |
| `error` | Something broke inside the game | `msg` the browser's error message with the file name and line, 200 characters at most; `scene` the screen it happened on. At most 10 different errors per session |

### Notes about play

| Note | When | Fields |
| --- | --- | --- |
| `run_start` | A Tower climb starts | `tier` belt number, `diff` difficulty, `rooms` rooms on the floor, `tutorial`, `test` (a test link), `blessed` |
| `room` | A room is cleared | `i` room number (0 = first), `room` the room's id, `kind`, `secs`, `dmg` health lost, `perfects` Perfect Counters, `grade`, `tier`, `diff` |
| `ko` | The player is knocked out | `i` room number, `room` the room's id (which tells us the enemies), `tier`, `diff`, `special` a named monster was there, `elites` how many, `tutorial` |
| `run_end` | A climb ends | `result` won / lost / rested, `secs`, `rooms` cleared, `total`, `perfects`, `combo` best combo, `tier`, `diff`, `tutorial`, `test` |
| `level_up` | A climb's experience raised the level | `level` the new level, `gained` |
| `lesson_done` | A Street Smarts lesson is finished | `id` the lesson, `right` first-try right answers, `of` how many questions count, `stars` |
| `shop_buy` | Something is bought with coins in the shop | `id` the item, `slot`, `price` in coins |
| `decor_place` | A decoration is taken out of storage into the dojo | `id` the decoration |
| `kata_done` | A kata practice is finished | `id` the kata, `wrong` misses, `timed`, `secs`, `watch` (Watch first) |
| `drill_done` | A drill practice is finished | `id` the technique, `wrong` misses, `watch`. A round of Sensei's calls counts once, under the first technique called |
| `tut` | A tutorial step is reached | `step` its name, `secs` since the tutorial started. **Not sent yet:** the tutorial session adds these with `trackTutorial('step-name')` |

### Added Dec 15 (Jay: "add what you need to accurately track the play test")

Extra fields on the notes above:

- `run_start` also carries how the player walks in: `level`, `runs` (climbs started), `gear` (pieces worn), `rare` (worn pieces Rare or better), `bag` (pieces owned), the Fighting Style picks (`strike`, `stance`, `virtue`, `kata`, `defense`) and `coins`. Never Power Rating.
- `room` also carries how the room was fought: `taps` (COUNTER taps), `blocks`, `hits` (attacks that landed in full), `strikes` (kicks landed), `refused` (kick taps with no Focus or no target), `dashes`, `powers` (kata, self-defense and Virtue buttons), `stumbles` (tutorial stones), `low` (lowest health, percent), `fps` and `fpsLow` (frames a second: usual and lowest).
- `ko` also carries why: `by` (the kind of enemy that landed the last hit), `wave`, `secs` into the room, `perfects`, the player's `level`, and the same fight counts as a room.
- `run_end` also carries `items` found, `xp` gained, `level`, and how the climb was played: `touch` taps, `mouse` clicks and `keys` pressed (counts only, never which keys). Some testers play on a computer.
- `session_end` also carries where the player was: `scene`, and in a climb `i`, `room`, `roomSecs`, `wave`, `tutorial`. A climb that is simply closed shows here.

New notes:

| Note | When | Fields |
| --- | --- | --- |
| `loaded` | The first screen appears after the game is opened | `ms` milliseconds it took, `scene` |
| `insight` | An Insight is picked | `pick`, the ones offered `a`, `b`, `c`, room number `i`, `tier` |
| `ss_pick` | An answer is tapped in a Street Smarts lesson | `id` lesson, `q` question, `pick` the answer's number in the script (0 = best), `of`, `first` try or not, `stars` |
| `view` | A part of a screen is opened | `name` (board-run, board-gear, board-style, path, book-..., decorate, settings), `scene` |

The report page has new tables for these: every room (cleared, knock-outs, health lost, fight counts, frames a second, by phone and computer), what caused knock-outs, climbs by belt and difficulty, where play stopped, speed on each device, opening time, Insights offered and picked, what players walk in with, level/gear/coins, Street Smarts answers, and parts of the game opened.

Claude can also read the notes without the report code, from the database's Console page in Jay's Cloudflare dashboard (Jay signed in, in the app's browser panel).

### Added Dec 20 (Jay: "Add the gaps", before the first beta link went out)

| Note | When | Fields |
| --- | --- | --- |
| `cutscene` | A story cut scene ends | `name` (intro, ch1-end, ch2-shades), `skipped` yes/no, `secs` how long it was on screen |
| `setting` | A setting is changed in Settings | `name` (difficulty, less-motion, music, sound), `to`, and for difficulty `from`; `scene` |
| `set_done` | A belt's full self-defense set is finished | `belt`, `wrong` misses, `clean` techniques with no miss, `of` techniques in the set, `watch`. (Before this a set was counted as a `drill_done` of its last technique.) |
| `feedback_open` | The feedback box is opened | `from` (settings, home, knocked-out, rested) |
| `storage` | The game opens (not in Firefox) | `kept` yes/no: did the browser agree to keep the save and not clear it by itself |

Also new:

- **The tester number is shown in Settings**, next to Send feedback, as "Tester T-k3v9x0": the same short number the report shows. A parent can read it to Jay, so Jay knows which tester is which child. It is still random and still not a name; the game never asks who it belongs to.
- **Send feedback is in two more places:** on the Home Dojo screen (left side, second row) and on the card shown after a knock-out or a rest ("You kept everything you found!").
- **Where progress is saved:** in the browser on that device, with no account. The game now asks the browser to keep the save (a request the browser may refuse). A save is still lost by clearing the browser's data, playing in a private tab, or opening the link in another browser or device; each of those also makes a new tester number. Testers should add the game to their Home Screen and always play from that icon.
- The report page has four new tables: cut scenes watched or skipped, settings changed, full self-defense sets, and where the feedback box was opened.

### Feedback

A feedback note carries: the tester number, the screen the player was on, the quick buttons tapped, the words they wrote (1,000 characters at most), the game version, the rough device kind and the server's clock time.

## What is never collected

- The player's name (first name, last initial or anything typed on the "Who's playing?" screen).
- Anything from the student's DojoForge record except the belt number.
- Power Rating or Monster Rating numbers.
- Words typed anywhere except the feedback box.
- Internet (IP) addresses, the browser's full description of itself, cookies, location, contacts, photos or anything else on the phone.
- Nothing is shared with or sent to any other company. Cloudflare hosts the game and this database for us, the same as it already hosts the game's files.

The feedback box asks testers not to write their name. If someone does anyway, Jay can see it in the report; nobody else can.

## Where it is stored

In a small database called **dojo-ascent-beta-data** in Jay's own Cloudflare account (Cloudflare calls this kind of database "D1"). It has two tables: `events` (the play notes) and `feedback`. The server makes the tables itself the first time it is used.

Only the live link (the `main` branch) has the database. Preview links from other branches have none, so test play there is never mixed into the beta numbers; on those links the notes are simply turned away.

## The report page

Open, on a phone or computer:

`https://dojo-ascent.jay-lindemuth.workers.dev/api/report?code=YOUR-CODE`

(with your own report code in place of `YOUR-CODE`). Bookmark it. Reload it for the newest numbers. It shows, in plain tables:

- how many testers, play sessions, total and average play time;
- everything testers wrote, newest first;
- each tester: device, belt number, sessions, how many different days they came back, time played;
- the tutorial steps: how many testers reached each one and the middle tester's time to get there;
- Tower climbs started, won, lost and rested, and knock-outs room by room;
- the most visited screens;
- errors, with the same message counted together;
- a count of every kind of note.

Without the right code the page shows nothing. Don't share the address with the code in it: anyone who has it can read the report (they can't change anything).

## What Jay must do in Cloudflare (once)

### 1. Set the report code

1. Go to **dash.cloudflare.com** and sign in.
2. In the left menu choose **Workers & Pages** (it may be under "Compute").
3. Tap the project named **dojo-ascent**.
4. Open the **Settings** tab and find **Variables and Secrets**.
5. Tap **Add**. For **Type** choose **Secret** (not "Text": a Text value is erased by the next update, a Secret stays).
6. **Variable name:** `REPORT_CODE` (exactly, in capitals).
7. **Value:** make up your own code, for example three random words and a number. Use only letters, numbers and dashes. Type it there yourself; never put it in a chat or in the project files.
8. Tap **Deploy** (or **Save and deploy**).

Until this is done the report page says "The report is not set up yet" and shows nothing. Play notes are still being saved in the meantime.

### 2. Check the database was made

The database is made automatically the first time the live link is updated with this change (Cloudflare calls this "automatic provisioning"; it is a newer feature of theirs).

1. After the update to `main` has finished, go to **Workers & Pages → dojo-ascent → Settings → Bindings**. There should be a line **DB** pointing at a D1 database named **dojo-ascent-beta-data**.
2. Open the game on the live link, play for a minute, then open the report page. Your own visit should show as one tester.

### 3. Only if step 2 failed (the update shows a red error about "D1" or "database")

1. In the Cloudflare dashboard's left menu choose **Storage & Databases → D1 SQL Database**.
2. Tap **Create Database**. Name it exactly `dojo-ascent-beta-data`. Leave the other choices as they are. Tap **Create**.
3. On the database's page, find **Database ID** (a long line of letters, numbers and dashes) and copy it.
4. Send that ID to Claude. It is not a secret. Claude adds it to the `wrangler.jsonc` file as `"database_id"` and the next update connects to it.

## Wording for the note to parents and testers

> **About the beta.** While you play, the game sends anonymous play notes to Action Zone's own database: things like which screens were opened, how long a room took and where players got knocked out, plus anything you choose to write in the "Send feedback" box in Settings. This helps us find what is confusing, too hard or broken. The notes carry a random tester number, never your child's name, and no outside companies receive them: there are no ads, no trackers and nothing to buy. Feedback is read only by the people making the game. Please don't put names in the feedback box. If you would like your notes removed, tell Jay and we will delete them.

(These words are a draft by Claude for Jay to change as he likes. The last sentence is a promise: to delete one tester's notes, Jay tells Claude the tester number from the report, e.g. `T-k3v9x0`, and Claude gives him the one step to do it in Cloudflare.)

## For whoever works on the code

- Game side: `apps/client/src/game/track.ts` (the browser part), `trackCore.ts` (the plain rules, tested in `apps/client/test/`), `trackRun.ts` (climb notes), `apps/client/src/ui/feedback.ts` (the box), words in `content/settings/feedback.json`.
- Server side: `apps/server/src/` (`index.ts` the addresses, `validate.ts` what is accepted, `store.ts` the database questions, `report.ts` the page), tested in `apps/server/test/`. Wired up in `wrangler.jsonc`.
- To add a note: one line, `track('short_name', { a_few: 'small fields' })`, then add it to the table above. Never put a name, typed words or a Power Rating in a note.
- To see notes while testing: add `?trackdebug=1` to the address (not in a beta build); every note is printed in the browser's console. While developing on a computer (`npm run dev`) nothing is sent, because there is no server there.
- To run the server on a computer: `npm run build`, then `npx wrangler dev --var REPORT_CODE:anything` and open the address it prints.
- Tracking is on in every built game opened in a browser (the live link and preview links) and off inside the phone apps, which have no server yet.
- Limits: a batch is at most 64 KB and 200 notes; text fields are cut to 200 characters; feedback to 1,000. Requests from other websites are refused.
