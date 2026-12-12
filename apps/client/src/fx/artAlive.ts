import { testFlags } from '../game/beta';

/**
 * ART ALIVE (Jay, Dec 3: "anything in the game that is flat and lifeless ... redone"): the rendered, moving title.
 * Jay accepted it on Dec 9 ("much better"), and on Dec 12 asked for it to be the real title screen, so it is on for
 * everyone. The old code-drawn title is kept only behind the test link `?art=old` (off in beta builds).
 * See docs/art-alive/plan.md.
 */
export function artAlive(): boolean {
  return testFlags().get('art') !== 'old';
}
