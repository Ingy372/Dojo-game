// Art audit B4/B9/B11/B14 (Jay OK Dec 13: "all good, put them in"): town place icons, Home screen icons, creator
// tabs and small extras, modelled in Blender (incoming-art/claude-icons-b4). Drawn with addPackIcon (art/uiIcons.ts),
// which returns null when the pack isn't loaded, so every caller keeps its old code drawing or emoji as a fallback.

/** The B4 icon pack (128 x 128, anchor in the centre; some have an "-anim" loop). */
export const ICONS_B4_PACK = 'ui-icons-b4';

export type IconB4Id =
  | 'place-home'
  | 'place-dojo'
  | 'place-street'
  | 'sundial'
  | 'seal-lit'
  | 'seal-dim'
  | 'defense'
  | 'defense-slip'
  | 'defense-grip'
  | 'defense-throw'
  | 'kata-trophy'
  | 'kata-trophy-grey'
  | 'slot-hands'
  | 'slot-gi'
  | 'slot-charm'
  | 'tab-body'
  | 'tab-eyes'
  | 'tab-hair'
  | 'tab-skin'
  | 'tab-haircolor'
  | 'tab-gi'
  | 'book'
  | 'wish-star'
  | 'wish-star-empty'
  | 'chapter-badge'
  | 'cross';
