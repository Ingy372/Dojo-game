import { testFlags } from '../game/beta';

/**
 * ART ALIVE (Jay, Dec 3: "anything in the game that is flat and lifeless ... redone"): the new rendered, moving art
 * shows only with the test link `?art=alive` until Jay approves it on his phone. Off in beta builds, like every
 * test link. See docs/art-alive/plan.md.
 */
export function artAlive(): boolean {
  return testFlags().get('art') === 'alive';
}
