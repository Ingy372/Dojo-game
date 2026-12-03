// All game content (rooms, enemies, Insights, loot), loaded from the content folder
// and checked once when the game starts.

import { loadContent, parseDrillMoves, parseDrills, parseKata, parseKataMoves, type DrillDef, type DrillMoveDef, type KataDef, type KataMoveDef } from '@dojo/sim';
import drillMoves from '../../../../content/dojo/drill-moves.json';
import kickCombos from '../../../../content/drills/kick-combos.json';
import selfDefense from '../../../../content/drills/self-defense.json';
import kataMoves from '../../../../content/dojo/kata-moves.json';
import insights from '../../../../content/insights/insights.json';
import gear from '../../../../content/loot/gear.json';
import drops from '../../../../content/loot/drops.json';
import abilities from '../../../../content/abilities/abilities.json';
import sealFamilies from '../../../../content/abilities/seal-families.json';
import strikes from '../../../../content/abilities/strikes.json';
import kataPowers from '../../../../content/abilities/kata-powers.json';
import tools from '../../../../content/abilities/tools.json';
import kataSignatures from '../../../../content/abilities/kata-signatures.json';
import dojoRoom from '../../../../content/dojo/home-dojo.json';
import decorations from '../../../../content/dojo/decorations.json';
import twists from '../../../../content/twists/twists.json';
import elites from '../../../../content/elites/elites.json';
import named from '../../../../content/named/named.json';
import guardianScale from '../../../../content/settings/guardian-scale.json';
import floorSets from '../../../../content/settings/floor-sets.json';

const rooms = import.meta.glob('../../../../content/rooms/*.json', { eager: true, import: 'default' });
const enemies = import.meta.glob('../../../../content/enemies/*.json', { eager: true, import: 'default' });

const sorted = (files: Record<string, unknown>) => Object.keys(files).sort().map((k) => files[k]);

export const CONTENT = loadContent({ rooms: sorted(rooms), enemies: sorted(enemies), insights, gear, drops, abilities, sealFamilies, strikes, kataPowers, tools, kataSignatures, dojoRoom, decorations, twists, elites, named, guardianScale, floorSets });

const katas = import.meta.glob('../../../../content/katas/*.json', { eager: true, import: 'default' });

/** Kata cards for the Abilities tab (S3-P1), keyed by curriculum requirement id. */
export const KATAS: ReadonlyMap<string, KataDef> = new Map(sorted(katas).map((raw) => parseKata(raw)).map((k) => [k.requirement, k]));

/** Nov 20 (Jay): the technique buttons for kata practice. */
export const KATA_MOVES: readonly KataMoveDef[] = parseKataMoves(kataMoves);

/** Dec 3 (Action Zone practice): the step buttons and the drills for self-defense and kick-combo practice. */
export const DRILL_MOVES: readonly DrillMoveDef[] = parseDrillMoves(drillMoves);
export const DRILLS: readonly DrillDef[] = [...parseDrills(kickCombos, DRILL_MOVES), ...parseDrills(selfDefense, DRILL_MOVES)];
