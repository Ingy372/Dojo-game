// Starting a Tower run (from the dojo's door or the training board).

import { firstFloorOfTier, getsTutorialFloor, noteRunDay, runDifficulty, ownedDecorations, startRun, useBlessing, type EliteKind, useCalmMind, type Profile, type RunState, type TrainingState, jumpTutorialRoom } from '@dojo/sim';
import { CONTENT } from './content';
import { ensureDifficulty } from './difficulty';
import { homeDojo, setBowDue } from './dojo';
import { localDay } from './lessons';
import { writeSave } from './save';
import { testFlags } from './beta';
import { testRoom } from './roomParam';
import { trackRunStart } from './trackRun';

/** `replayTutorial`: the Lesson Scroll's "Replay the tutorial floor" (M7-P5). */
export function startTowerRun(profile: Profile, training: TrainingState, opts: { replayTutorial?: boolean } = {}): RunState {
  const params = testFlags();
  const seedParam = Number(params.get('seed'));
  const seed = Number.isFinite(seedParam) && seedParam > 0 ? seedParam : Math.floor(Math.random() * 2147483647) + 1;
  // For testing: ?twist=lantern-dark forces that twist in the next room that can have it.
  const twistParam = params.get('twist');
  const forcedTwist = CONTENT.twists.twists.some((t) => t.id === twistParam) ? (twistParam ?? undefined) : undefined;
  // One difficulty for the whole run (elites and combat): ?difficulty= test link, else the player's setting, else Standard.
  ensureDifficulty(profile, training.ageBand);
  // R-CHALLENGE P6: a Challenge pick below the 4th belt plays as Standard (the choice is kept).
  const difficulty = runDifficulty(profile, params.get('difficulty'), training.belt.tier);
  // For testing: ?elite=swift or ?elite=guarding puts that elite in every battle and challenge room
  // (the run then doesn't count toward the profile).
  const eliteParam = params.get('elite');
  const forcedElite: EliteKind | undefined = eliteParam === 'swift' || eliteParam === 'guarding' ? eliteParam : undefined;
  // For testing: ?named=old-thumper puts that named monster in the first battle room from room 3
  // (with ?room= too, in that first room). The run then doesn't count toward the profile.
  const namedParam = params.get('named');
  const forcedNamed = CONTENT.named.monsters.some((m) => m.id === namedParam) ? (namedParam ?? undefined) : undefined;
  const tier = training.belt.tier;
  // For testing: ?room=X starts in room X. A belt with its own copy of X gets the copy (R-B1-RAMP-2:
  // ?room=brute-and-swarm on a white belt is w-brute-and-swarm); ?room=w-... always gives that copy.
  // An unknown id warns in the console (Q-DOOR-LABELS) and a random room starts.
  const picked = testRoom(CONTENT, params.get('room'), tier);
  if (picked.warning) console.warn(picked.warning);
  const firstRoomId = picked.id;
  // Named monsters skip a profile's first few runs: count every real run started.
  const runsStarted = profile.runsStarted;
  // A brand-new profile's first floor is the tutorial floor (M7-P2); ?tutorial=1 shows it again for testing.
  const tutorial = !firstRoomId && !forcedTwist && !forcedElite && !forcedNamed && (opts.replayTutorial === true || params.get('tutorial') === '1' || getsTutorialFloor(profile));
  // OV-B5: a counted run uses one Blessing run; test-link runs and the tutorial floor use none.
  let blessed = profile.blessing.runs > 0;
  if (!firstRoomId && !forcedTwist && !forcedElite && !forcedNamed) {
    if (!tutorial) blessed = useBlessing(profile.blessing);
    profile.runsStarted++;
    // A session is a calendar day with at least one run (M7-P5, Manager call).
    noteRunDay(profile.lessons, localDay());
  }
  const dojo = homeDojo(profile);
  const calmMind = useCalmMind(dojo);
  writeSave(profile);
  // Coming home from the Tower means bowing into the dojo again.
  setBowDue(true);
  const run = startRun(CONTENT, {
    seed,
    dryRuns: profile.dryRuns,
    firstRoomId,
    forcedTwist,
    blessed,
    calmMind,
    ownedDecorations: ownedDecorations(dojo),
    tier,
    difficulty,
    firstFloorOfTier: firstFloorOfTier(profile, tier),
    forcedElite,
    runsStarted,
    forcedNamed,
    tutorial,
  });
  // For testing: ?tutroom=1 starts the tutorial floor in its second room (2 = third, and so on).
  const tutRoom = Number(params.get('tutroom'));
  if (run.tutorial && Number.isFinite(tutRoom) && tutRoom > 0) jumpTutorialRoom(CONTENT, run, tutRoom);
  trackRunStart(run, profile);
  return run;
}
