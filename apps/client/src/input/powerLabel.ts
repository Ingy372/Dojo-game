// Three Powers: a power button shows the equipped power's name (never "Kata" or "Strike").
// No Phaser here, so Vitest can check it.

/** The name in capitals on at most two lines, split between words so the two lines are as even as possible. */
export function powerLabel(name: string): string {
  const words = name.trim().toUpperCase().split(/\s+/).filter(Boolean);
  if (words.length <= 1) return words[0] ?? '';
  let best = 1;
  let bestGap = Infinity;
  for (let i = 1; i < words.length; i++) {
    const gap = Math.abs(words.slice(0, i).join(' ').length - words.slice(i).join(' ').length);
    if (gap < bestGap) {
      best = i;
      bestGap = gap;
    }
  }
  return `${words.slice(0, best).join(' ')}
${words.slice(best).join(' ')}`;
}
