import { describe, expect, it } from 'vitest';
import { choiceOrder, loadScenario } from '../src';

const files = import.meta.glob('../../../content/street-smarts/*.json', { eager: true, import: 'default' }) as Record<string, { scenes?: unknown }>;
const lessons = Object.values(files).filter((d) => Array.isArray(d.scenes)).map((d) => loadScenario(d));
const questions = lessons.flatMap((sc) =>
  sc.scenes
    .flatMap((s) => s.lines)
    .filter((l) => l.choices && !l.tap && l.choices.some((c) => c.stars > 0) && l.choices.some((c) => c.stars === 0))
    .map((l) => ({ sc: sc.id, id: l.id!, n: l.choices!.length, best: l.choices!.findIndex((c) => c.stars > 0) })),
);

describe('Street Smarts: answer buttons are shown in a mixed order (Jay, Dec 14)', () => {
  it('covers every lesson', () => {
    expect(lessons.length).toBeGreaterThanOrEqual(5);
    expect(questions.length).toBeGreaterThanOrEqual(10);
  });

  it('every order holds each choice exactly once, and is the same every time', () => {
    for (const q of questions) {
      const order = choiceOrder(q.sc, q.id, q.n);
      expect([...order].sort()).toEqual(Array.from({ length: q.n }, (_, i) => i));
      expect(choiceOrder(q.sc, q.id, q.n)).toEqual(order);
    }
    expect(choiceOrder('x', 'y', 1)).toEqual([0]);
    expect(choiceOrder('x', 'y', 0)).toEqual([]);
  });

  it('the best answer is not always the top button: in no lesson, and in under half of all questions', () => {
    const top = questions.filter((q) => choiceOrder(q.sc, q.id, q.n)[0] === q.best);
    expect(top.length).toBeLessThan(questions.length / 2);
    for (const sc of lessons) {
      const mine = questions.filter((q) => q.sc === sc.id);
      if (mine.length < 2) continue;
      const slots = new Set(mine.map((q) => choiceOrder(q.sc, q.id, q.n).indexOf(q.best)));
      expect(slots.size, sc.id).toBeGreaterThan(1);
    }
  });
});
