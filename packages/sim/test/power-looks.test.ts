// Three Powers, Task 7: practice in Action Zone earns a power's look (Polished, Mastered), never strength.
import { describe, expect, it } from 'vitest';
import { POWER_LOOKS, kataCoins, kataPowerLook, loadProfile, newProfile, powerLook } from '../src';
import { testContent } from './load-content';

const keon = testContent().abilities.kataSignatures.find((k) => k.kata === 'keon')!;

describe('powerLook', () => {
  it('plain under 5 clean runs, polished from 5, mastered from 20', () => {
    expect(POWER_LOOKS).toEqual({ polished: 5, mastered: 20 });
    expect(powerLook(0)).toBe('plain');
    expect(powerLook(4)).toBe('plain');
    expect(powerLook(5)).toBe('polished');
    expect(powerLook(19)).toBe('polished');
    expect(powerLook(20)).toBe('mastered');
    expect(powerLook(500)).toBe('mastered');
  });
});

describe('counting clean kata runs', () => {
  it('a clean run with no hint adds 1', () => {
    const p = newProfile();
    kataCoins(p, 'keon', 0);
    expect(p.practiceClean['kata:keon']).toBe(1);
    kataCoins(p, 'keon', 0);
    expect(p.practiceClean['kata:keon']).toBe(2);
  });

  it('a run with mistakes or a hint adds nothing', () => {
    const p = newProfile();
    kataCoins(p, 'keon', 2);
    kataCoins(p, 'keon', 0, true);
    expect(p.practiceClean['kata:keon'] ?? 0).toBe(0);
  });

  it('the kata power look follows its kata', () => {
    const p = newProfile();
    for (let i = 0; i < 5; i++) kataCoins(p, 'keon', 0);
    expect(kataPowerLook(p, keon)).toBe('polished');
  });
});

describe('saves', () => {
  it('an old save without the field reads as empty', () => {
    const raw = JSON.parse(JSON.stringify(newProfile()));
    delete raw.practiceClean;
    expect(loadProfile(raw).practiceClean).toEqual({});
  });

  it('keeps counts through a save, dropping bad values', () => {
    const p = newProfile();
    p.practiceClean = { 'kata:keon': 7 };
    const raw = JSON.parse(JSON.stringify(p));
    raw.practiceClean.bad = -3;
    raw.practiceClean.odd = 'x';
    expect(loadProfile(raw).practiceClean).toEqual({ 'kata:keon': 7 });
  });

  it('the count never goes down, whatever the run', () => {
    const p = newProfile();
    let last = 0;
    for (const [wrong, hint] of [[0, false], [3, false], [0, true], [0, false], [1, true]] as const) {
      kataCoins(p, 'keon', wrong, hint);
      const now = p.practiceClean['kata:keon'] ?? 0;
      expect(now).toBeGreaterThanOrEqual(last);
      last = now;
    }
    expect(last).toBe(2);
  });
});
