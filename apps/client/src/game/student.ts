// The student's real progress. Until Nic's DojoForge feed exists (milestone 9), it comes
// from the fake profiles in fixtures/, picked on the hidden testing screen. Their dates
// are moved so each profile looks "fresh" (its last update is now).

import { applyBeltEntry, buildTraining, earnedPicks, earnedTools, loadFeed, seedInputFor, seedLoadoutV2, seedDefenseSlot, seedStrikeSlot, seedToolBelt, shiftFeedDates, toolPockets, type StudentFeed, type TrainingState } from '@dojo/sim';
import { CONTENT } from './content';
import { loadSave, writeSave } from './save';

const files = import.meta.glob('../../../../fixtures/*.json', { eager: true, import: 'default' });

export interface FakeProfile {
  key: string;
  label: string;
  feed: StudentFeed;
}

export const FAKE_PROFILES: FakeProfile[] = Object.keys(files)
  .sort()
  .map((path) => {
    const feed = loadFeed(files[path]);
    const key = path.split('/').pop()!.replace('.json', '');
    const belt = feed.school.belts.find((b) => b.id === feed.rank.currentBelt)!.name;
    const signed = feed.requirements.filter((r) => r.signedOff).length;
    const stripes = feed.stripes.filter((s) => s.belt === feed.rank.currentBelt).length;
    const label = `${belt}: ${signed} of ${feed.requirements.length} signed off${stripes ? `, ${stripes} stripe${stripes > 1 ? 's' : ''}` : ''}`;
    return { key, label, feed };
  });

const KEY = 'dojo-ascent-test-student';

export function selectedProfileKey(): string {
  try {
    const k = localStorage.getItem(KEY);
    if (k && FAKE_PROFILES.some((p) => p.key === k)) return k;
  } catch {
    // Storage blocked: use the first profile.
  }
  return FAKE_PROFILES[0].key;
}

export function selectProfile(key: string): void {
  try {
    localStorage.setItem(KEY, key);
  } catch {
    // The choice lasts only until the page reloads.
  }
}

/** The student's progress right now, worked out from the selected fake profile. */
/** The fake profile's feed, before any grown-up belt entry. */
export function baseFeed(): StudentFeed {
  return FAKE_PROFILES.find((p) => p.key === selectedProfileKey())!.feed;
}

export function currentTraining(): TrainingState {
  const fake = FAKE_PROFILES.find((p) => p.key === selectedProfileKey())!;
  const now = new Date();
  // Shift by whole days, so the dates (and the last class) stay the same all day and a
  // celebration isn't replayed on every visit (M7-P4: nothing plays twice).
  const DAY = 24 * 60 * 60 * 1000;
  const asOf = Date.parse(fake.feed.asOf);
  const feed = shiftFeedDates(fake.feed, new Date(asOf + Math.floor((now.getTime() - asOf) / DAY) * DAY).toISOString());
  // B-BELT: the grown-up's belt entry, when it is above the feed (it never lowers anything).
  return buildTraining(applyBeltEntry(feed, loadSave().beltEntry), CONTENT.abilities, { ms: now.getTime(), weekday: now.getDay() });
}

/**
 * PB-02: gives an old save (loadoutV2 false) the Seal slots filled from what the student has
 * earned, once. PB-03: that seed also fills the Strike slot, and a save PB-02 already seeded (when
 * no Strike could be earned yet) gets its Strike slot filled once more by `seedStrikeSlot`. Safe to
 * call again: it does nothing after the first time. Returns true if it ran.
 */
export function seedLoadout(): boolean {
  const profile = loadSave();
  if (profile.loadoutV2 && profile.strikeSeeded && profile.toolBeltSeeded && profile.defenseSeeded) return false;
  const training = currentTraining();
  if (!profile.loadoutV2) seedLoadoutV2(profile, seedInputFor(training, CONTENT.abilities));
  else if (!profile.strikeSeeded) seedStrikeSlot(profile, CONTENT.abilities, earnedPicks(training, CONTENT.abilities).strikes);
  // Tool Belt: an older save's Seals become tools, once.
  seedToolBelt(profile, earnedTools(training, CONTENT.abilities.tools), toolPockets(training), CONTENT.abilities.families);
  // Three Powers: an older save's self-defense button gets the newest earned power, once.
  seedDefenseSlot(profile, earnedPicks(training, CONTENT.abilities).defensePowers);
  writeSave(profile);
  return true;
}

/** "Sat, Mar 27" for a "YYYY-MM-DD" date. */
export function shortDate(iso: string): string {
  const d = /^\d{4}-\d{2}-\d{2}$/.test(iso) ? new Date(`${iso}T12:00:00`) : new Date(iso);
  return d.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
}
