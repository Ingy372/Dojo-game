import { describe, expect, it } from 'vitest';
import { applyNameEntry, buildTraining, cleanFirstName, cleanInitial, loadFeed, loadProfile, makeNameEntry, newProfile, NAME_MAX } from '../src';
import { testContent } from './load-content';

const files = import.meta.glob('../../../fixtures/*.json', { eager: true, import: 'default' });
const white = loadFeed(files['../../../fixtures/1-white-belt-new.json']);
const abilities = testContent().abilities;
const now = { ms: Date.parse('2027-06-01T12:00:00Z'), weekday: 2 };

describe('Beta setup: the player types their first name and last initial', () => {
  it('tidies a typed first name', () => {
    expect(cleanFirstName('  ava ')).toBe('Ava');
    expect(cleanFirstName('mary-jane')).toBe('Mary-jane');
    expect(cleanFirstName("d'angelo")).toBe("D'angelo");
    expect(cleanFirstName('José')).toBe('José');
    expect(cleanFirstName('x9_!<b>')).toBe('Xb');
    expect(cleanFirstName('a  --  b')).toBe('A b');
    expect(cleanFirstName('123')).toBe('');
    expect(Array.from(cleanFirstName('abcdefghijklmnopqrstuvwxyz')).length).toBe(NAME_MAX);
  });

  it('keeps one capital letter as the last initial', () => {
    expect(cleanInitial('lindemuth')).toBe('L');
    expect(cleanInitial(' 7q')).toBe('Q');
    expect(cleanInitial('')).toBe('');
  });

  it('no usable first name means no entry', () => {
    expect(makeNameEntry('  ', 'L')).toBeNull();
    expect(makeNameEntry('ava', 'lee')).toEqual({ firstName: 'Ava', lastInitial: 'L' });
  });

  it('the typed name replaces the feed name everywhere the game reads it', () => {
    const t = buildTraining(applyNameEntry(white, { firstName: 'Ava', lastInitial: 'L' }), abilities, now);
    expect(t.firstName).toBe('Ava');
    expect(t.displayName).toBe('Ava L.');
    const noInitial = buildTraining(applyNameEntry(white, { firstName: 'Ava', lastInitial: '' }), abilities, now);
    expect(noInitial.displayName).toBe('Ava');
    expect(applyNameEntry(white, null)).toBe(white);
  });

  it('is saved on the profile and survives a reload; a broken one is dropped', () => {
    const p = newProfile();
    expect(p.nameEntry).toBeNull();
    p.nameEntry = { firstName: 'Ava', lastInitial: 'L' };
    expect(loadProfile(JSON.parse(JSON.stringify(p))).nameEntry).toEqual({ firstName: 'Ava', lastInitial: 'L' });
    expect(loadProfile({ ...JSON.parse(JSON.stringify(p)), nameEntry: { firstName: 42 } }).nameEntry).toBeNull();
  });
});
