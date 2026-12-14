// Three Powers, Task 9: a power button shows its power's name, never "Kata" or "Strike".
import { describe, expect, it } from 'vitest';
import { powerLabel } from '../../../apps/client/src/input/powerLabel';
import { testContent } from './load-content';

describe('powerLabel', () => {
  it('puts a two-word name on two lines in capitals', () => {
    expect(powerLabel('Lightning Slip')).toBe('LIGHTNING\nSLIP');
    expect(powerLabel('Spin Kick')).toBe('SPIN\nKICK');
  });

  it('keeps a one-word name on one line', () => {
    expect(powerLabel('Kiai!')).toBe('KIAI!');
  });

  it('splits a longer name where the two lines are most even', () => {
    expect(powerLabel('Kick Rush Now Please')).toBe('KICK RUSH\nNOW PLEASE');
  });

  it('never says Kata or Strike for any power in the game', () => {
    const { abilities } = testContent();
    const names = [...abilities.kataSignatures, ...abilities.defensePowers, ...abilities.strikeDefs].map((p) => powerLabel(p.name));
    for (const n of names) expect(n).not.toMatch(/^(KATA|STRIKE)$/);
    for (const n of names) expect(n.split('\n').length).toBeLessThanOrEqual(2);
  });
});
