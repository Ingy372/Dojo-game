# Action Zone practice: notes for Jay (Dec 3, 2026)

Branch `claude/az-practice-game-562b1f`. Built from the plan `docs/superpowers/plans/2026-12-03-action-zone-practice.md`
(Part G, the game side). Not on `main` and not pushed yet.

## What you can try

Players see **nothing new yet**: every self-defense technique and kick combo is waiting on its real animations, and
a drill stays hidden until all its moves have them. Until then, kata practice looks and works exactly as before.

To see everything, add `?drills=all` to the test link (it only works on preview links, never on the live game).
Then, in the Action Zone, stand on the school logo and tap **Practice**:

1. **The Practice menu**: Kata, Self-Defense, Kick Combos and Sensei Calls.
2. **Self-Defense**: pick #3. Tap the steps in order (Inside Block, Spin, Back Fist). Tap a wrong one twice and the
   right button glows. Try **Hint** and **Watch** too. A first clean run pays 60 coins.
   An orange belt sees tabs for White, Yellow and Orange, so each page shows five techniques.
3. **Kick Combos**: pick Combo 1 and tap Watch: the hero shows it and says each kick.
4. **Sensei Calls**: Sensei calls a number ("Number 12!"), with no name and no steps. Tap that technique's steps.
   Five calls make a round; the card shows how many were clean and your best round.
5. **Make it real**: after one clean run of a kata or a self-defense technique, its row gets a **Real** switch.
   Turn it on, then play:
   - **#3 or #12**: a training partner in a plain white gi steps in and slowly throws the attack. It never lands.
     Each of your steps gets a reaction (a stagger, or for #12 a fall on the mat). Then they get up and bow.
   - **Basic Form 1**: an attacker steps in from the left and kicks, you block and punch, and they fly off spinning
     (or vanish in a puff). The next one appears where the kata turns.
   - Before your first clean run the switch shows a padlock and says "Do it clean once to unlock Make it real".

Screenshots from the browser at phone size are in `docs/action-zone-practice-shots/` (01 to 21).

**Right now the hero uses kata moves as stand-ins** (a kick shows the kata front kick, and so on), and partners use
kata moves for their attacks. So the motions are not the real techniques yet. That is why all of this is hidden.

## Waiting for your check

Everything below is a draft. Tell me what to change.

### The step lists

Steps that happen by themselves (stepping across the center line, stepping out) are not tapped. "Decoys" are extra
buttons from similar techniques, so a short technique still tests memory.

| Drill | Belt | Steps the student taps, in order | Decoy buttons |
| --- | --- | --- | --- |
| Kick Combo 1 | White | Front Kick (right leg), Front Kick (left leg), Inside Kick, Outside Kick, Spin Kick | Round Kick, Side Kick |
| Kick Combo 2 | Yellow | Combo 1, then Jumping Spin Kick x3 | Round Kick, Side Kick |
| Kick Combo 3 | Orange | Combo 2, then Round Kick, Butterfly Kick | Side Kick |
| #1 | White | Parry, Outside Block, Step to the Side, Double Punch | Back Fist, Inside Block |
| #2 | White | The same as #1, to the other side | Back Fist, Inside Block |
| #3 | White | Inside Block, Spin, Back Fist | Spin Elbow, Outside Block |
| #4 | White | Outside Block, Double Punch Low, Punch High | Double Punch, Inside Block |
| #5 | White | Inside Block, Spin Elbow, Back Fist | Spin, Outside Block |
| #6 | Yellow | Outside Block, Arm Wrap, Chin Strike, Hook Punch, Elbow | Palm Heel, Back Fist |
| #7 | Yellow | Outside Block, Arm Wrap, Palm Heel | Chin Strike, Elbow |
| #8 | Yellow | Block and Strike Low | Block and Strike High, Outside Block |
| #9 | Yellow | Block and Strike High | Block and Strike Low, Outside Block |
| #10 | Yellow | Step to the Side, Double Knifehand Block, Grab the Arm, Back Fist | Arm Wrap, Palm Heel |
| #11 | Orange | Outside Block, Osotogari, Punch to the Ribs | Stomp, Arm Wrap |
| #12 | Orange | Outside Block, Osotogari, Punch to the Ribs, Stomp | Arm Wrap, Palm Heel |
| #13 | Orange | Jump to Fighting Stance, Inside Kick, Spin, Side Kick | Spin Kick, Outside Kick |
| #14 | Orange | Jump to Fighting Stance, Inside Kick, Spin, Spin Kick | Side Kick, Outside Kick |
| #15 | Orange | Step to the Side, Parry, Outside Block, Double Punch | Inside Block, Back Fist |

Questions in the lists:
- **#1 and #2:** the block is an Outside Block (Jay, Dec 3).
- **Kick Combos:** the first front kick is the right leg, the second the left (Jay, Dec 3). It's the same Front Kick
  button tapped twice; the hero kicks with the other leg the second time.
- **#8 and #9** are one tap each (block and strike at the same moment). The two decoys keep them from being too easy.

### How partners react (Make it real)

Blocks, parries and steps: no reaction (the attack is turned aside). Strikes: a small flinch, and the last strike a
stagger. Osotogari: a fall. Punch to the Ribs and Stomp after the throw: the partner stays down. Then they get up and
bow. #13 and #14 use a padded training stick. All in `content/drills/self-defense.json`.

### New words (all drafts, in `content/dojo/practice-words.json`)

- Menu: "Practice", "What will you practice today?", "Kata: Your forms, step by step",
  "Self-Defense: Your techniques, in order", "Kick Combos: Your kicks, in order",
  "Sensei Calls: Sensei calls a number. Show it!"
- Lists: "Practice Self-Defense", "Practice Kick Combos", "Tap the steps in order.", "#3", "Combo 1",
  "3 steps", "1 step", "Not tried yet", "2 clean"
- Pad: "A hint pays fewer coins.", "Step 2 of 3", "Watch first: step 2 of 3", "Misses: 1", "Getting ready..."
- Finish: "Technique complete!", "Combo complete!", "No misses. Clean!", "Done with a hint.", "Clean runs: 3",
  "First clean run! +60 coins", "+8 coins", "+1 coin", "Great practice! Coins again tomorrow."
- Sensei Calls: "Sensei", "Number 7!", "Call 2 of 5", "Clean: 3", "A hint: not clean.", "Round complete!",
  "4 of 5 clean", "Perfect round! Every one clean!", "Best round yet!", "Best round: 4 of 5"
- Make it real: "Real ON", "Real OFF", "Do it clean once to unlock Make it real"
- Button names for the steps (as in the table above), in `content/dojo/drill-moves.json`.

## Calls I made (you can change any of them)

1. **Coins** (Jay left these to me, Dec 3): set so a minute of drills pays about the same as a minute of kata. Self-defense
   60 for the first clean run, then 8 a clean run, 1 with mistakes or a hint; kick combos 120 / 10 / 1 (were 15 / 2);
   Sensei Calls 5 per clean technique plus 15 for a perfect round (were 8 and 40). Kata stays 250 / 30 / 3.
2. **A daily limit so short drills never beat a Tower run:** each technique or combo pays its first 3 clean runs a day
   (and up to 3 runs with mistakes, counted separately, so messy tries never use up the clean pay). The one-time
   first-clean amount is always paid. Sensei Calls pays its first 3 rounds a day that had at least one clean
   technique. After that the card says "Great practice! Coins again tomorrow." Kata keeps no limit, as before.
3. A clean technique inside a Sensei Calls round also counts as a clean run of that technique (for the Polished and
   Mastered looks). Hint is allowed in Sensei Calls but that technique isn't clean.
4. Players see the old "Practice Kata" button and menu until at least one drill is ready.
5. Drills face side-on (to the right) so kicks and strikes are easy to see; the buttons sit on both sides of the hero.
6. More than six techniques get belt tabs (newest belt first), so an orange belt's 15 fit on a phone.
7. The Real switch is remembered on the phone, like the Time Trial switch.
8. Partners are the hero's own model with a different face, skin and hair colour, in a white gi and white belt.
9. Kata attackers come from the kata's own blocks: Low Block answers a low kick, High Block an overhead strike, the
   inside blocks a hook punch, Break the Hold a reach. Each punch drives the attacker back a step, so the hero's
   forward steps never close in. Every other attacker vanishes in a puff; the rest spin off screen.
10. Sensei's face in Sensei Calls is a small code-drawn badge (a placeholder; there's no Sensei art in the dojo).
11. The step buttons got new code-drawn icons (placeholders, like the kata ones).

## The review

One full review of the branch against the design was done at the end. It found nothing critical. Fixed:
the daily limit counted messy runs (so a clean run could pay nothing), partners fell out of step when tapping fast,
the hint line said "1 coin" for kick combos, and a few words were still in the code instead of the words file.

Small things left for later: Sensei Calls' glow rule is written twice in the code; if a kata step ever uses the
"keep the attacker" option, the code that picks which attacker leaves needs a look; a drill is hidden or shown by the
`standIn` flag alone, so don't switch a flag off before its animation pack is listed (see below).

Still for you to judge: should partners also appear during Watch? Do the comic fly-off and the throw look friendly on
your phone?

## How long until 2 outfits and a pet?

A white or yellow belt saving for two 1,500-coin outfits and a 2,000-coin pet (5,000 coins), playing every day and
going to class twice a week:

| Plays a day | About how long |
| --- | --- |
| 15 minutes | about 2 weeks |
| 30 minutes | about 8 days |
| 1 hour | about 4 days |

New students get there a few days sooner, because each kata, technique and combo pays a big amount the first time it's
done clean.

How I worked it out: a Tower run takes about 6 minutes and pays about 100 coins with gear sold; practice (kata and
drills) pays about 27 coins a minute when it's done clean; two classes a week pay 300. The 1-hour player hits the daily
drill limits and the Tower's half pay after 6 runs, so doubling the time doesn't quite halve the wait.

Drills pay about the same per minute as kata, so they don't change these times: they give kids more to practise, not
more coins. If outfits come too fast (the economy notes aimed for about 2 weeks per outfit), the place to change it is
the shop prices or the Tower's pay, not the drills.

## What still waits on animations (the art session, branch `claude/az-practice-art-df04af`)

- The hero's drill moves (`drill_*`) and the partner moves (`partner_*`), made in Blender and waiting for your OK.
- When you approve them and they are imported: in `content/dojo/drill-moves.json` set each approved move's `anim` to
  its `art` name and `standIn` to false; list the packs in `drillPacks()` (`apps/client/src/game/look.ts`:
  `player-<body>-drill`, `-drill-faces`, `-drill-<hair>`). A drill appears for players as soon as all its moves are real.
- Then the partner code should use the art's numbers: the partner stands 0.9 tiles away (now 1.35), plays
  `partner_flinch`, `partner_stagger`, `partner_fall` and `partner_get_up` instead of code tweens, holds the stick prop
  for #13 and #14, and follows the "ribs ahead" spacing for the floor moves. The side step's sideways slide also needs
  wiring.

## For the merge with Three Powers

Both branches add `practiceClean` to the save (same name and type). When they are merged, keep one copy.
Clean kata runs are counted here (key `kata:<kata id>`).
