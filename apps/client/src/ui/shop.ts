// The Shop (LP-B4, redesigned Nov 22 for the visual overhaul). Looks only, earned coins only: no real money, no
// timers, no random prizes, nothing that changes a fight. Tabs: Skins (outfits, hats, back pieces), Colors (gi and
// hair dyes), Effects (auras, trails, puffs, pops, win bursts), Pets, Dojo (wall paint, decorations).
// Left: the hero on a lit stage wearing what's picked, its name, rarity and one big button. Right: glossy cards,
// framed by rarity, in a shelf that scrolls by drag or mouse wheel.
import Phaser from 'phaser';
import {
  buyLook,
  describeItem,
  rarityRank,
  sellGear,
  sellValue,
  sellable,
  shelf,
  wishProgress,
  slotOf,
  wearLook,
  SKIN_SLOTS,
  type GearItem,
  type LookRarity,
  type Profile,
  type Rarity,
  type ShopItem,
  type ShopSlot,
  type SkinSlot,
  type TrainingState,
} from '@dojo/sim';
import { addGearIcon, loadGearIcons } from '../art/gearIcons';
import { sfx } from '../audio/Sfx';
import { addStatic, loadArt, staticArt } from '../art/art';
import { STAGE_PACK, UI_ICON_PACK, addPackIcon, addStage, addUiIcon, playUiIcon } from '../art/uiIcons';
import { ICONS_B4_PACK } from '../art/iconsB4';
import { makeStandingCharacter, ownColor } from '../art/player';
import { AuraFx, auraArtPack } from '../fx/aura';
import { FX_SHAPES_PACK } from '../fx/shopFx';
import { drawShape, playFx } from '../fx/shopFx';
import { PETS_BIG_PACK, makePetSprite, petShowOff } from '../game/companion';
import { loadLook, skinPack, stagePack, stageSkinPack, type PlayerLook } from '../game/look';
import { reducedMotion } from '../game/motion';
import { writeSave } from '../game/save';
import { track } from '../game/track';
import { SHOP, SHOP_WORDS as W } from '../game/shop';
import { button, buttonIcon } from './button';
import { fill } from './pathScreen';
import { DPR, FONT, crisp } from './theme';
import { KIT, KIT_COLOR, drawPanel, kitBackdrop, kitCoin, kitPanel, kitRibbon, kitTabs, kitTitle, kitWell } from './kit';
import { GREEN, MIN_TAP, S1, S2, S3, TYPE } from './tokens';

const GAP = 8;
const OWN = (slot: ShopSlot) => `own-${slot}`;
const TABS = [...new Set(SHOP.groups.map((g) => g.tab))];
const WOOD = 0x8a5a35;
const PAPER = 0xede3c0;
/** Decorations sold here are drawn from this art pack (content/dojo/decorations.json). */
const DECOR_PACKS = ['decor-v2', 'decor-v3'] as const;
/** The art pack a shop decoration is drawn from (decor v3 pieces from Dec 13 have their own, sharper pack). */
const decorPack = (id: string) => (id.startsWith('decor-v3-') ? 'decor-v3' : 'decor-v2');
/** Skin card icons (rendered from the skins); a card falls back to a colour swatch until the pack is in. */
const ICON_PACK = 'shop-icons';
const TRIED = new Set<string>();

/** Rarity frames: top and bottom of the card's gradient, the rim, and the ribbon text colour. */
const RARITY: Record<LookRarity, { top: number; bottom: number; rim: number; text: string }> = {
  // U-KIT: the kit's rarity faces (the same colours as gear tiles everywhere).
  common: { ...KIT.rarity.common, text: '#ffffff' },
  rare: { ...KIT.rarity.rare, text: '#ffffff' },
  epic: { ...KIT.rarity.epic, text: '#ffffff' },
  legendary: { ...KIT.rarity.legendary, text: '#ffffff' },
};
const OWN_RARITY = { ...KIT.rarity.locked, text: '#ffffff' };
/** Tower gear frames on the Sell tab (gear has an Uncommon rarity, looks don't). */
const GEAR_RARITY: Record<Rarity, { top: number; bottom: number; rim: number; text: string }> = {
  common: RARITY.common,
  uncommon: { top: 0x4fbf6a, bottom: 0x23743a, rim: 0xb4f0c0, text: '#c8f5d2' },
  rare: RARITY.rare,
  epic: RARITY.epic,
  legendary: RARITY.legendary,
};

const hex = (s: string) => Phaser.Display.Color.HexStringToColor(s).color;
const multiply = (a: number, b: number) =>
  (((((a >> 16) & 255) * ((b >> 16) & 255)) / 255) << 16) | (((((a >> 8) & 255) * ((b >> 8) & 255)) / 255) << 8) | (((a & 255) * (b & 255)) / 255);

export interface ShopScreen {
  layer: Phaser.GameObjects.Container;
  /** Shows a tile as picked (the shot scripts use this). */
  pick(id: string): void;
  /** Taps the action button of the picked tile, if it has one (the shot scripts use this). */
  act(): void;
}

/**
 * U-KIT: a rarity card face baked once per size and rarity at the screen's full sharpness (a canvas with real
 * gradients): the dark kit outline, the rarity face, an inner rim, a shine, and a darker well for the icon.
 * Shown with setScale(1 / CARD_RES).
 */
const CARD_RES = Math.max(1, Math.min(3, Math.ceil(DPR)));
function cardTexture(scene: Phaser.Scene, w: number, h: number, key: string, c: { top: number; bottom: number; rim: number }): string {
  const tex = `shopcardK:${key}:${w}x${h}@${CARD_RES}`;
  if (scene.textures.exists(tex)) return tex;
  const k = CARD_RES;
  const ct = scene.textures.createCanvas(tex, Math.ceil(w * k), Math.ceil(h * k));
  if (!ct) return tex;
  const ctx = ct.getContext();
  const css = (n: number, a = 1) => `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  const rr = (x: number, y: number, ww: number, hh: number, r: number) => {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + ww, y, x + ww, y + hh, r);
    ctx.arcTo(x + ww, y + hh, x, y + hh, r);
    ctx.arcTo(x, y + hh, x, y, r);
    ctx.arcTo(x, y, x + ww, y, r);
    ctx.closePath();
  };
  const W = (w - 2) * k;
  const H = (h - 4) * k;
  const r = 12 * k;
  const o = 3 * k;
  ctx.fillStyle = 'rgba(5,8,30,0.55)';
  rr(0, 4 * k, W, H, r);
  ctx.fill();
  ctx.fillStyle = css(KIT.ink);
  rr(0, 0, W, H, r);
  ctx.fill();
  const grad = ctx.createLinearGradient(0, o, 0, H - o);
  grad.addColorStop(0, css(c.top));
  grad.addColorStop(1, css(c.bottom));
  ctx.fillStyle = grad;
  rr(o, o, W - 2 * o, H - 2 * o, r - o);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.16)';
  rr(o + 3 * k, o + 2 * k, W - 2 * o - 6 * k, (H - 2 * o) * 0.34, r - o - 2 * k);
  ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.18)';
  rr(6 * k, 7 * k, W - 12 * k, H - 30 * k, 7 * k);
  ctx.fill();
  ctx.strokeStyle = css(c.rim);
  ctx.lineWidth = 2.5 * k;
  rr(o + 1.5 * k, o + 1.5 * k, W - 2 * o - 3 * k, H - 2 * o - 3 * k, r - o - k);
  ctx.stroke();
  ct.refresh();
  return tex;
}

/** What happened in the shop, for the shopkeeper's last word (Hannah, Nov 23). */
export type ShopEvent = 'bought' | 'sold';

export function openShop(
  scene: Phaser.Scene,
  width: number,
  height: number,
  profile: Profile,
  t: TrainingState,
  onClose: () => void,
  onEvent: (e: ShopEvent) => void = () => {},
): ShopScreen {
  const layer = scene.add.container(0, 0).setDepth(60);
  const tier = t.belt.tier;
  const onShelf = new Set(shelf(SHOP, tier).map((i) => i.id));
  let picked = SHOP.items.find((i) => i.group === SHOP.groups[0].id)?.id ?? OWN('gi');
  // Nov 23: the Sell tab (Hannah buys unwanted Tower gear). The gear picked, and a two-tap "Sure?" for selling.
  let selling = false;
  let pickedGear: string | null = null;
  let askSell: string | null = null;
  let askAll = false;
  let toast = '';
  let action: (() => void) | null = null;
  const loops: Array<{ remove(): void }> = [];
  const scrollOf = new Map<string, number>();
  let auraFx: AuraFx | null = null;
  const body = profileBody();
  /** Art packs already asked for (shared by every shop opened in this game). */
  const tried = TRIED;

  function profileBody(): 'a' | 'b' {
    return loadLook().body;
  }

  // Everything the cards and the stage can show: pets, skin icons, decorations. Fetched once, in the background.
  // Nov 22 (Jay: the big preview looked pixelated): the stage draws skins and pets from full-detail packs.
  const wanted = [ICON_PACK, UI_ICON_PACK, ICONS_B4_PACK, FX_SHAPES_PACK, STAGE_PACK, ...DECOR_PACKS, PETS_BIG_PACK, stagePack(body), stageSkinPack(body)];
  const missing = wanted.filter((p) => !scene.cache.json.exists(`art:${p}`) && !TRIED.has(p));
  for (const p of missing) TRIED.add(p);
  if (missing.length) {
    loadArt(scene, missing);
    scene.load.once(Phaser.Loader.Events.COMPLETE, () => layer.active && draw());
    scene.load.start();
  }

  loadGearIcons(scene);
  if (scene.load.list.size > 0) {
    scene.load.once(Phaser.Loader.Events.COMPLETE, () => layer.active && draw());
    scene.load.start();
  }

  const itemOf = (id: string) => SHOP.items.find((i) => i.id === id) ?? null;
  const slotOfId = (id: string): ShopSlot => {
    const it = itemOf(id);
    return it ? slotOf(SHOP, it) : (id.slice(4) as ShopSlot);
  };
  const tabOf = (id: string) => SHOP.groups.find((g) => g.slot === slotOfId(id))!.tab;
  const isSkin = (slot: ShopSlot): slot is SkinSlot => (SKIN_SLOTS as readonly string[]).includes(slot);
  /** "No outfit" and friends exist for slots you can take off; colours have "my colour"; decorations have none. */
  const hasOwnTile = (slot: ShopSlot) => slot !== 'decor';

  const text = (x: number, y: number, s: string, size: number, color: string, bold = false, wrap?: number, parent: Phaser.GameObjects.Container = layer) => {
    const o = scene.add
      .text(x, y, s, { fontFamily: FONT, fontStyle: bold ? 'bold' : 'normal', fontSize: `${size}px`, color, align: 'center', wordWrap: wrap ? { width: wrap, useAdvancedWrap: true } : undefined })
      .setResolution(crisp())
      .setOrigin(0.5, 0)
      .setStroke('#0d1233', bold ? 3 : 0);
    parent.add(o);
    return o;
  };

  /** The look with the picked thing on it (for the stage). */
  const previewLook = (look: PlayerLook, slot: ShopSlot, item: ShopItem | null): PlayerLook => {
    if (slot === 'gi' || slot === 'hair') return { ...look, dye: { ...(look.dye ?? { gi: null, hair: null }), [slot]: item?.color ?? null } };
    if (isSkin(slot)) {
      const wear = { ...(look.wear ?? { outfit: null, hat: null, back: null, hidesHair: false }) };
      wear[slot] = item?.layer ?? null;
      if (slot === 'hat') wear.hidesHair = !!item?.hidesHair;
      return { ...look, wear };
    }
    return look;
  };

  /** Loads a skin's art for the stage the first time it's picked, then redraws. */
  const ensureSkin = (item: ShopItem | null): boolean => {
    if (!item?.layer) return true;
    if (scene.cache.json.exists(`art:${stageSkinPack(body)}`) && scene.textures.exists(`art:${stageSkinPack(body)}:0`)) return true;
    const pack = skinPack(body, item.layer);
    if (scene.cache.json.exists(`art:${pack}`) && scene.textures.exists(`art:${pack}:0`)) return true;
    // Only ask once: a pack that isn't there (or failed) is never fetched again, so the shop can't loop.
    if (tried.has(pack)) return false;
    tried.add(pack);
    loadArt(scene, [pack]);
    scene.load.once(Phaser.Loader.Events.COMPLETE, () => layer.active && draw());
    scene.load.start();
    return false;
  };

  const clearLoops = () => {
    for (const l of loops.splice(0)) l.remove();
    auraFx?.destroy();
    auraFx = null;
  };

  const draw = () => {
    clearLoops();
    layer.removeAll(true);
    action = null;
    const look = loadLook();
    // Backdrop: a deep blue-violet gradient like the reference games' menus.
    // U-KIT: the kit sky.
    layer.add(kitBackdrop(scene, width, height));
    layer.add(scene.add.zone(0, 0, width, height).setOrigin(0).setInteractive());
    const pad = height < 400 ? S2 : 12;
    button(scene, { x: pad, y: pad, w: 96, h: MIN_TAP, label: W.back, color: 0x2e6ae0, size: TYPE.body, onTap: close }, layer);
    layer.add(kitRibbon(scene, width / 2, pad + 2, W.title, 22, 150).parts);
    // Coins, top right.
    const coinW = 156;
    const cx0 = width - pad - coinW;
    layer.add(kitWell(scene, cx0, pad + 4, coinW, MIN_TAP - 8));
    layer.add(kitCoin(scene, cx0 + 18, pad + MIN_TAP / 2, 14));
    layer.add(kitTitle(scene, cx0 + 18 + (coinW - 18) / 2, pad + MIN_TAP / 2, profile.coins.toLocaleString('en-US'), TYPE.title + 3).setOrigin(0.5));
    // Nov 23: the Wish (the look being saved up for): a bar under the coins fills as coins come in
    const wishItem = profile.shop.wish ? itemOf(profile.shop.wish) : null;
    const wish = wishProgress(profile, wishItem?.price ?? null);
    if (wish && wishItem) {
      const bar = scene.add.graphics();
      const by = pad + MIN_TAP - 3;
      bar.fillStyle(0x0e0c1c, 0.9).fillRoundedRect(cx0 + 8, by, coinW - 16, 7, 3);
      bar.fillStyle(wish.ready ? 0x7fe0a8 : 0xffd166).fillRoundedRect(cx0 + 8, by, Math.max(4, ((coinW - 16) * wish.have) / wish.need), 7, 3);
      layer.add(bar);
      text(cx0 - 8, pad + 14, wish.ready ? fill(W.wishReady, { name: wishItem.name }) : fill(W.wishBar, { have: wish.have, need: wish.need }), TYPE.label, wish.ready ? '#b8ffcf' : '#ffe8a8', true).setOrigin(1, 0);
    }

    const top = pad + MIN_TAP + S2;
    const bodyH = height - top - pad;
    const leftW = Math.round(Math.min(310, Math.max(210, width * 0.34)));
    if (selling) drawSellStage(pad, top, leftW, bodyH);
    else drawStage(look, pad, top, leftW, bodyH);
    drawShelf(look, pad + leftW + S3, top, width - (pad + leftW + S3) - pad, bodyH);
  };

  /** Art audit B1: the Blender coin (spinning on the big coin chip); the drawn coin if the art isn't loaded. */
  const coinIcon = (parent: Phaser.GameObjects.Container, x: number, y: number, r: number, spin = false) => {
    const img = addUiIcon(scene, spin ? 'coin-spin' : 'coin', x, y, r * 2.6);
    if (img) {
      parent.add(img);
      if (spin) playUiIcon(scene, img, 'coin-spin');
      return;
    }
    const g = scene.add.graphics();
    drawCoin(g, x, y, r);
    parent.add(g);
  };

  const drawCoin = (g: Phaser.GameObjects.Graphics, x: number, y: number, r: number) => {
    g.fillStyle(0xc9862b).fillCircle(x, y + 1.5, r);
    g.fillStyle(0xffd166).fillCircle(x, y, r);
    g.fillStyle(0xfff1b8).fillCircle(x - r * 0.3, y - r * 0.3, r * 0.35);
    g.lineStyle(2, 0xc9862b).strokeCircle(x, y, r * 0.6);
  };

  const drawStage = (look: PlayerLook, x0: number, top: number, leftW: number, bodyH: number) => {
    const item = itemOf(picked);
    const slot = slotOfId(picked);
    const rar = item?.rarity ? RARITY[item.rarity] : OWN_RARITY;
    const panel = scene.add.graphics();
    // U-KIT: a kit panel with a bright sky face behind the hero.
    drawPanel(panel, x0, top, leftW, bodyH, { radius: 16, face: { top: 0x8fd4ff, bottom: 0x3f7ce0, rim: rar.rim } });
    layer.add(panel);
    const cx = x0 + leftW / 2;
    const r = Math.min(34, bodyH * 0.14);
    const feet = top + S2 + r * 3.2;
    // spotlight and podium
    const spot = scene.add.graphics();
    spot.fillStyle(0xffffff, 0.12).fillTriangle(cx - r * 0.4, top, cx + r * 0.4, top, cx + r * 2.2, feet).fillTriangle(cx - r * 0.4, top, cx - r * 2.2, feet, cx + r * 2.2, feet);
    layer.add(spot);
    // Art audit B2: the Blender stage; the drawn grass podium if the art isn't loaded.
    const stage = addStage(scene, cx, feet + 2, r * 3.3);
    if (stage) layer.add(stage);
    else {
      spot.fillStyle(0x2a7a3a).fillEllipse(cx, feet + 6, r * 4.4, r * 1.25);
      spot.fillStyle(0x56c46a).fillEllipse(cx, feet + 2, r * 4.4, r * 1.2);
      spot.fillStyle(0x8ee08a, 0.6).fillEllipse(cx - r * 0.4, feet, r * 2.6, r * 0.6);
    }
    if (slot === 'wall') {
      const wall = scene.add.graphics();
      const wy = top + S2;
      const paper = item?.color ? multiply(PAPER, hex(item.color)) : PAPER;
      wall.fillStyle(WOOD).fillRect(x0 + S2, wy, leftW - 2 * S2, r * 2.4);
      for (let i = 0; i < 3; i++) {
        const pw = (leftW - 2 * S2 - 4 * 6) / 3;
        wall.fillStyle(paper).fillRect(x0 + S2 + 6 + i * (pw + 6), wy + 6, pw, r * 2.4 - 18);
      }
      layer.add(wall);
    }
    if (slot === 'decor' && item?.decor && staticArt(scene, decorPack(item.decor), item.decor)) {
      const st = staticArt(scene, decorPack(item.decor), item.decor)!;
      const s = Math.min((r * 3) / st.frameWidth, (r * 3) / st.frameHeight) * 1.4;
      const c = scene.add.container(cx, feet + 4, addStatic(scene, decorPack(item.decor), item.decor, 0, 0)).setScale(s);
      layer.add(c);
    } else {
      if (item?.aura) {
        // B15: the aura's Blender loop is fetched the first time it's previewed (one small pack per aura).
        const pack = auraArtPack(item.id);
        if (pack && !scene.cache.json.exists(`art:${pack}`) && !TRIED.has(pack)) {
          TRIED.add(pack);
          loadArt(scene, [pack]);
          scene.load.once(Phaser.Loader.Events.COMPLETE, () => layer.active && draw());
          scene.load.start();
        }
        auraFx = new AuraFx(scene, item.aura, { tile: r * 2.4, depth: 0, add: (g) => layer.add(g) }, item.id);
        const fx = auraFx;
        loops.push(scene.time.addEvent({ delay: 16, loop: true, callback: () => fx.draw(cx, feet) }));
        fx.draw(cx, feet);
      }
      const ready = ensureSkin(item);
      const shown = ready ? previewLook(look, slot, item) : look;
      layer.add(makeStandingCharacter(scene, cx, top + S2 + r * 1.55, r * 1.05, t.belt, t.stripesThisBelt, shown, true).container);
      // The aura's front motes go over the hero.
      if (item?.aura && auraFx) auraFx.fronts.forEach((im) => layer.bringToTop(im));
      if (item?.pet) {
        const pet = makePetSprite(scene, item.pet, true);
        if (pet) {
          pet.container.setScale((r * 5.12) / pet.art.frameWidth).setPosition(cx + r * 1.6, feet + 4);
          pet.setDirection(5);
          layer.add(pet.container);
          loops.push(petShowOff(scene, pet));
        }
      }
      if (item?.fx) previewFx(item.fx, slot, cx, feet, r, leftW);
    }
    // name, rarity ribbon, lines and the one big button
    let y = feet + r * 0.9;
    text(cx, y, item?.name ?? ownName(slot), TYPE.title + 2, '#ffffff', true);
    y += TYPE.title + 6;
    if (item?.rarity) {
      const label = (W.rarity as Record<string, string>)[item.rarity] ?? item.rarity;
      const rib = scene.add.graphics();
      rib.fillStyle(KIT.ink, 1).fillRoundedRect(cx - 47, y - 1, 94, 22, 11);
      rib.fillStyle(RARITY[item.rarity].bottom, 1).fillRoundedRect(cx - 44.5, y + 1.5, 89, 17, 8.5);
      rib.fillStyle(RARITY[item.rarity].top, 1).fillRoundedRect(cx - 44.5, y + 1.5, 89, 9, { tl: 8.5, tr: 8.5, bl: 0, br: 0 });
      layer.add(rib);
      text(cx, y + 2, label, TYPE.label, RARITY[item.rarity].text, true);
      y += 26;
    }
    const line = (s: string, color = '#eaf2ff') => {
      const o = text(cx, y, s, TYPE.body, color, false, leftW - 2 * S3);
      y += o.height + S1;
    };
    const btnY = top + bodyH - MIN_TAP - S2;
    const act = (label: string, onTap: (() => void) | null, color = GREEN) => {
      button(scene, { x: x0 + S3, y: btnY, w: leftW - 2 * S3, h: MIN_TAP, label, color, size: TYPE.title, disabled: !onTap, onTap: onTap ?? (() => {}) }, layer);
      action = onTap;
    };
    const worn = () => text(cx, btnY + (MIN_TAP - TYPE.title) / 2 - 2, W.wearing, TYPE.title, '#b8ffcf', true);
    const wear = () => {
      wearLook(profile, SHOP, slot, item?.id ?? null);
      writeSave(profile);
      sfx.tap();
      draw();
    };
    if (toast) line(toast, '#ffd166');
    // Nov 23: tap the star to make this look your Wish (one at a time) and watch the bar fill as you earn coins
    if (item && !profile.shop.owned.includes(item.id)) {
      const wished = profile.shop.wish === item.id;
      const wishB = button(scene, { x: x0 + leftW - 92, y: top + 8, w: 84, h: 32, label: wished ? W.wished : W.wish, color: wished ? 0xd99a1e : 0x4a3a7a, size: TYPE.label + 1, selected: wished, onTap: () => {
        profile.shop.wish = wished ? null : item.id;
        writeSave(profile);
        sfx.tap();
        draw();
      } }, layer);
      buttonIcon(wishB, addPackIcon(scene, ICONS_B4_PACK, wished ? 'wish-star' : 'wish-star-empty', 0, 0, 24), 3);
    }
    if (slot === 'decor' && item) {
      if (profile.shop.owned.includes(item.id)) {
        line(W.decorOwned, '#b8ffcf');
        return;
      }
      if (!onShelf.has(item.id)) return line(W.locked);
      line(W.decorLine);
    }
    const wearing = profile.shop.wearing[slot] === (item?.id ?? null);
    if (!item || profile.shop.owned.includes(item.id)) {
      if (!item) line(ownLine(slot));
      if (wearing) worn();
      else act(item ? W.wear : isSkin(slot) || slot === 'aura' || slot === 'pet' ? W.wearNone : W.wear, wear);
    } else if (!onShelf.has(item.id)) {
      line(W.locked);
    } else {
      const short = item.price - profile.coins;
      line(short > 0 ? fill(W.short, { n: short }) : fill(W.afterLine, { before: profile.coins, after: profile.coins - item.price }));
      act(fill(W.price, { n: item.price }), short > 0 ? null : () => {
        if (!buyLook(profile, SHOP, item.id, tier)) return;
        if (profile.shop.wish === item.id) profile.shop.wish = null;
        writeSave(profile);
        track('shop_buy', { id: item.id, slot, price: item.price });
        onEvent('bought');
        sfx.chest();
        toast = W.got;
        celebrate(cx, feet - r * 1.5, item.rarity ?? 'common');
        draw();
        toast = '';
      }, KIT_COLOR.gold);
    }
  };

  /** A burst of rays and sparkles behind the hero when something is bought (smaller than any real promotion). */
  const celebrate = (x: number, y: number, rarity: LookRarity) => {
    if (reducedMotion()) return;
    const g = scene.add.graphics().setDepth(61);
    const col = RARITY[rarity].rim;
    let k = 0;
    scene.time.addEvent({
      delay: 16,
      repeat: 40,
      callback: () => {
        k++;
        const p = k / 40;
        g.clear();
        for (let i = 0; i < 12; i++) {
          const a = (i / 12) * Math.PI * 2 + p;
          const d = 20 + p * 90;
          g.fillStyle(col, 1 - p).fillCircle(x + Math.cos(a) * d, y + Math.sin(a) * d * 0.8, 4 * (1 - p) + 1);
        }
        if (k >= 40) g.destroy();
      },
    });
  };

  const ownName = (slot: ShopSlot) => (slot === 'wall' ? W.wood : slot === 'gi' || slot === 'hair' ? W.own : W.none);
  const ownLine = (slot: ShopSlot) => (slot === 'wall' ? W.woodLine : slot === 'gi' || slot === 'hair' ? W.ownLine : W.noneLine);

  const drawShelf = (look: PlayerLook, sx: number, top: number, sw: number, bodyH: number) => {
    const tab = selling ? W.sellTab : tabOf(picked);
    // U-KIT: gold-when-picked folder tabs on top of a kit panel that holds the shelf (the Sell tab is the last one).
    const TAB_H = 38;
    layer.add(kitPanel(scene, sx, top + TAB_H - 3, sw, bodyH - TAB_H + 3, { radius: { tl: 0, tr: 16, bl: 16, br: 16 } }));
    layer.add(kitTabs(scene, sx, top, sw, TAB_H, [...TABS, W.sellTab].map((name) => ({ label: name, on: name === tab, onTap: () => {
      if (name === tab) return;
      askSell = null;
      askAll = false;
      if (name === W.sellTab) {
        selling = true;
        pickedGear = sortedGear()[0]?.uid ?? null;
        draw();
        return;
      }
      selling = false;
      const g = SHOP.groups.find((x) => x.tab === name)!;
      picked = profile.shop.wearing[g.slot] ?? SHOP.items.find((it) => it.group === g.id)?.id ?? OWN(g.slot);
      draw();
    } })), S1, 13));
    sx += 12;
    sw -= 24;
    const areaY = top + TAB_H + 10;
    const areaH = bodyH - TAB_H - 20;
    if (selling) {
      drawSellShelf(sx, areaY, sw, areaH);
      return;
    }
    const cardW = Math.max(66, Math.min(92, Math.floor((sw - GAP * 3) / 4)));
    const cardH = Math.round(cardW * 1.22);
    const perRow = Math.max(1, Math.floor((sw + GAP) / (cardW + GAP)));
    const shelfC = scene.add.container(0, 0);
    let gy = areaY;
    for (const g of SHOP.groups.filter((x) => x.tab === tab)) {
      shelfC.add(kitTitle(scene, sx + 2, gy, g.name, TYPE.body + 2, KIT.gold));
      gy += TYPE.body + S2;
      const tiles: (ShopItem | null)[] = [...(hasOwnTile(g.slot) ? [null] : []), ...SHOP.items.filter((i) => i.group === g.id)];
      tiles.forEach((it, i) => {
        cardAt(shelfC, sx + (i % perRow) * (cardW + GAP), gy + Math.floor(i / perRow) * (cardH + GAP), cardW, cardH, g.slot, it, look);
      });
      gy += Math.ceil(tiles.length / perRow) * (cardH + GAP) + S2;
    }
    scrollShelf(shelfC, tab, sx, areaY, sw, areaH, gy - areaY);
  };

  /** Masks a shelf to its area and lets it scroll by drag or mouse wheel when it is taller than the area. */
  const scrollShelf = (shelfC: Phaser.GameObjects.Container, tab: string, sx: number, areaY: number, sw: number, areaH: number, contentH: number) => {
    const maxScroll = Math.max(0, contentH - areaH);
    let scroll = Math.min(scrollOf.get(tab) ?? 0, maxScroll);
    shelfC.y = -scroll;
    const maskG = scene.make.graphics({ x: 0, y: 0 }, false).fillStyle(0xffffff).fillRect(sx - 4, areaY - 2, sw + 8, areaH + 4);
    shelfC.setMask(maskG.createGeometryMask());
    layer.add(shelfC);
    if (maxScroll > 0) {
      // a slim scroll bar, and drag / wheel to scroll
      const bar = scene.add.graphics();
      const drawBar = () => {
        bar.clear();
        const h = Math.max(30, (areaH * areaH) / contentH);
        const y = areaY + ((areaH - h) * scroll) / maxScroll;
        bar.fillStyle(0xffffff, 0.35).fillRoundedRect(sx + sw + 1, y, 4, h, 2);
      };
      drawBar();
      layer.add(bar);
      const zone = scene.add.zone(sx, areaY, sw, areaH).setOrigin(0).setInteractive();
      layer.addAt(zone, layer.getIndex(shelfC));
      let dragFrom: number | null = null;
      let moved = 0;
      const setScroll = (v: number) => {
        scroll = Phaser.Math.Clamp(v, 0, maxScroll);
        scrollOf.set(tab, scroll);
        shelfC.y = -scroll;
        drawBar();
      };
      const down = (p: Phaser.Input.Pointer) => {
        if (p.x >= sx && p.x <= sx + sw && p.y >= areaY && p.y <= areaY + areaH) {
          dragFrom = p.y + scroll;
          moved = 0;
        }
      };
      const move = (p: Phaser.Input.Pointer) => {
        if (dragFrom === null || !p.isDown) return;
        moved = Math.max(moved, Math.abs(p.y + scroll - dragFrom));
        setScroll(dragFrom - p.y);
      };
      const up = () => {
        dragFrom = null;
      };
      const wheel = (_p: unknown, _o: unknown, _dx: number, dy: number) => setScroll(scroll + dy * 0.6);
      scene.input.on('pointerdown', down);
      scene.input.on('pointermove', move);
      scene.input.on('pointerup', up);
      scene.input.on('wheel', wheel);
      loops.push({ remove: () => {
        scene.input.off('pointerdown', down);
        scene.input.off('pointermove', move);
        scene.input.off('pointerup', up);
        scene.input.off('wheel', wheel);
      } });
      shelfC.setData('dragged', () => moved > 8);
    }
  };

  // ---------------------------------------------------------------- the Sell tab (Nov 23)

  /** Gear Hannah can buy (not worn), commons first: those are the ones most often sold. */
  const sortedGear = (): GearItem[] => [...sellable(profile)].sort((a, b) => rarityRank(a.rarity) - rarityRank(b.rarity) || a.slot.localeCompare(b.slot));

  const sold = (paid: number) => {
    writeSave(profile);
    sfx.chest();
    onEvent('sold');
    toast = fill(W.soldLine, { n: paid });
    askSell = null;
    askAll = false;
  };

  const drawSellStage = (x0: number, top: number, leftW: number, bodyH: number) => {
    const gear = sortedGear();
    const item = gear.find((g) => g.uid === pickedGear) ?? null;
    const rar = item ? GEAR_RARITY[item.rarity] : OWN_RARITY;
    const panel = scene.add.graphics();
    panel.fillStyle(0x000000, 0.3).fillRoundedRect(x0 + 2, top + 4, leftW, bodyH, 14);
    panel.fillGradientStyle(0x5fd0a0, 0x5fd0a0, 0x2a5a8a, 0x2a5a8a, 1).fillRoundedRect(x0, top, leftW, bodyH, 14);
    panel.lineStyle(3, rar.rim, 0.9).strokeRoundedRect(x0 + 1.5, top + 1.5, leftW - 3, bodyH - 3, 13);
    layer.add(panel);
    const cx = x0 + leftW / 2;
    let y = top + S2;
    const line = (s: string, color = '#eaf2ff', size: number = TYPE.body, bold = false) => {
      const o = text(cx, y, s, size, color, bold, leftW - 2 * S3);
      y += o.height + S1;
    };
    const btnY = top + bodyH - MIN_TAP - S2;
    const act = (label: string, onTap: (() => void) | null, color = 0xf2a020) => {
      button(scene, { x: x0 + S3, y: btnY, w: leftW - 2 * S3, h: MIN_TAP, label, color, size: TYPE.title, disabled: !onTap, onTap: onTap ?? (() => {}) }, layer);
      action = onTap;
    };
    if (!item) {
      y += S3;
      line(W.sellEmptyTitle, '#ffffff', TYPE.title + 2, true);
      line(W.sellEmpty);
      if (toast) line(toast, '#ffd166', TYPE.body, true);
      return;
    }
    const size = Math.min(96, bodyH * 0.3);
    const glow = scene.add.graphics();
    glow.fillStyle(rar.rim, 0.25).fillCircle(cx, y + size / 2, size * 0.62);
    layer.add(glow);
    const icon = addGearIcon(scene, item, cx, y + size / 2, size);
    if (icon) layer.add(icon);
    y += size + S2;
    line(item.name, '#ffffff', TYPE.title + 2, true);
    const label = (W.gearRarity as Record<string, string>)[item.rarity] ?? item.rarity;
    const rib = scene.add.graphics();
    rib.fillStyle(rar.bottom, 1).fillRoundedRect(cx - 50, y, 100, 20, 10);
    rib.lineStyle(2, rar.rim).strokeRoundedRect(cx - 50, y, 100, 20, 10);
    layer.add(rib);
    text(cx, y + 2, label, TYPE.label, rar.text, true);
    y += 26;
    const about = describeItem(item);
    if (about) line(about, '#dff6ff');
    const n = sellValue(item);
    if (toast) line(toast, '#ffd166', TYPE.body, true);
    else line(fill(W.sellLine, { n }), '#fff1c0');
    if (askSell === item.uid) {
      act(W.sellSure, () => {
        const i = gear.findIndex((g) => g.uid === item.uid);
        const paid = sellGear(profile, [item.uid]);
        if (!paid) return;
        const rest = sortedGear();
        pickedGear = rest[Math.min(i, rest.length - 1)]?.uid ?? null;
        sold(paid);
        draw();
        toast = '';
      }, 0xd8582a);
    } else {
      act(fill(W.sellFor, { n }), () => {
        askSell = item.uid;
        askAll = false;
        sfx.tap();
        draw();
      });
    }
  };

  const drawSellShelf = (sx: number, areaY: number, sw: number, areaH: number) => {
    const gear = sortedGear();
    const commons = gear.filter((g) => g.rarity === 'common');
    let gy = areaY;
    // "Sell all Commons": one tap asks, the second sells (handy when the bag is full of them)
    if (commons.length > 1) {
      const total = commons.reduce((t, g) => t + sellValue(g), 0);
      const bw = Math.min(sw * 0.62, 300);
      button(scene, {
        x: sx + sw - bw,
        y: gy,
        w: bw,
        h: MIN_TAP - 6,
        label: askAll ? fill(W.sellAllSure, { n: total }) : fill(W.sellAll, { count: commons.length, n: total }),
        color: askAll ? 0xd8582a : 0x3a6a8a,
        size: TYPE.label + 1,
        onTap: () => {
          if (!askAll) {
            askAll = true;
            askSell = null;
            sfx.tap();
            draw();
            return;
          }
          const paid = sellGear(profile, commons.map((g) => g.uid));
          pickedGear = sortedGear()[0]?.uid ?? null;
          sold(paid);
          draw();
          toast = '';
        },
      }, layer);
    }
    layer.add(scene.add.text(sx + 2, gy + 8, W.sellShelf, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${TYPE.body + 1}px`, color: '#ffe8a8' }).setResolution(crisp()).setStroke('#140f1c', 3));
    gy += MIN_TAP;
    const cardW = Math.max(62, Math.min(84, Math.floor((sw - GAP * 4) / 5)));
    const cardH = Math.round(cardW * 1.18);
    const perRow = Math.max(1, Math.floor((sw + GAP) / (cardW + GAP)));
    const shelfC = scene.add.container(0, 0);
    gear.forEach((g, i) => {
      const x = sx + (i % perRow) * (cardW + GAP);
      const y = gy + Math.floor(i / perRow) * (cardH + GAP);
      const rar = GEAR_RARITY[g.rarity];
      shelfC.add(scene.add.image(x, y, cardTexture(scene, cardW, cardH, `gear-${g.rarity}`, rar)).setOrigin(0));
      const icon = addGearIcon(scene, g, x + (cardW - 2) / 2, y + 7 + (cardH - 34) / 2, Math.min(cardW, cardH - 34) * 0.8);
      if (icon) shelfC.add(icon);
      coinIcon(shelfC, x + 14, y + cardH - 16, 7);
      shelfC.add(scene.add.text(x + 24, y + cardH - 24, `${sellValue(g)}`, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${TYPE.label}px`, color: '#fff6dc' }).setResolution(crisp()).setStroke('#140f1c', 3));
      if (g.uid === pickedGear) shelfC.add(scene.add.graphics().lineStyle(4, 0xffffff).strokeRoundedRect(x - 2, y - 2, cardW + 2, cardH, 12));
      const hit = scene.add.zone(x + cardW / 2, y + cardH / 2, cardW, cardH).setInteractive({ useHandCursor: true });
      hit.on('pointerup', () => {
        const dragged = shelfC.getData('dragged') as (() => boolean) | undefined;
        if (dragged?.() || pickedGear === g.uid) return;
        pickedGear = g.uid;
        askSell = null;
        askAll = false;
        sfx.tap();
        draw();
      });
      shelfC.add(hit);
    });
    if (gear.length === 0) {
      shelfC.add(scene.add.text(sx + sw / 2, gy + S3, W.sellNone, { fontFamily: FONT, fontSize: `${TYPE.body}px`, color: '#cfd8ff', align: 'center', wordWrap: { width: sw - 20 } }).setResolution(crisp()).setOrigin(0.5, 0));
    }
    const contentH = gy - areaY + Math.ceil(gear.length / perRow) * (cardH + GAP);
    scrollShelf(shelfC, W.sellTab, sx, areaY, sw, areaH, contentH);
  };

  const cardAt = (parent: Phaser.GameObjects.Container, x: number, y: number, w: number, h: number, slot: ShopSlot, it: ShopItem | null, look: PlayerLook) => {
    const id = it?.id ?? OWN(slot);
    const locked = !!it && !onShelf.has(it.id);
    const owned = !it || profile.shop.owned.includes(it.id);
    const worn = slot !== 'decor' && profile.shop.wearing[slot] === (it?.id ?? null);
    const rar = it?.rarity ? RARITY[it.rarity] : OWN_RARITY;
    const face = scene.add.image(x, y, cardTexture(scene, w, h, it?.rarity ?? 'own', rar)).setOrigin(0).setScale(1 / CARD_RES);
    parent.add(face);
    const ix = x + (w - 2) / 2;
    const iy = y + 7 + (h - 34) / 2;
    const ir = Math.min(w, h - 34) * 0.36;
    // the icon
    const g = scene.add.graphics();
    parent.add(g);
    if (it?.fx) {
      g.save();
      g.translateCanvas(ix - ir * 0.3, iy - ir * 0.2);
      drawShape(g, it.fx.shape, ir * 0.55, hex(it.fx.colors[0]));
      g.restore();
      g.save();
      g.translateCanvas(ix + ir * 0.4, iy + ir * 0.35);
      drawShape(g, it.fx.shape, ir * 0.38, hex(it.fx.colors[it.fx.colors.length - 1]));
      g.restore();
    } else if (it?.aura) {
      const cols = it.aura.colors.map(hex);
      g.fillStyle(cols[0], 0.35).fillEllipse(ix, iy + ir * 0.45, ir * 2, ir * 0.8);
      g.lineStyle(3, cols[0]).strokeEllipse(ix, iy + ir * 0.45, ir * 2, ir * 0.8);
      for (let k = 0; k < 5; k++) {
        const a = (k / 5) * Math.PI * 2;
        g.fillStyle(cols[k % cols.length]).fillCircle(ix + Math.cos(a) * ir * 0.7, iy - ir * 0.15 + Math.sin(a) * ir * 0.35 - k * 2, 3.5);
      }
    } else if (it?.pet) {
      const pet = makePetSprite(scene, it.pet, true);
      if (pet) {
        pet.container.setScale((ir * 6.4) / pet.art.frameWidth).setPosition(ix, iy + ir * 0.8);
        pet.setDirection(5);
        parent.add(pet.container);
      } else g.fillStyle(hex(it.color)).fillCircle(ix, iy, ir * 0.7);
    } else if (it?.decor && staticArt(scene, decorPack(it.decor), it.decor)) {
      const st = staticArt(scene, decorPack(it.decor), it.decor)!;
      const s = Math.min((ir * 2.9) / st.frameWidth, (ir * 2.6) / st.frameHeight);
      const c = scene.add.container(ix, iy + ir * 1.0, addStatic(scene, decorPack(it.decor), it.decor, 0, 0)).setScale(s);
      parent.add(c);
    } else if (it?.layer && staticArt(scene, ICON_PACK, it.layer)) {
      const st = staticArt(scene, ICON_PACK, it.layer)!;
      const s = Math.min((ir * 2.2) / st.frameWidth, (ir * 2.2) / st.frameHeight);
      parent.add(scene.add.container(ix, iy + ir * 1.05, addStatic(scene, ICON_PACK, it.layer, 0, 0)).setScale(s));
    } else if (it?.color || slot === 'gi' || slot === 'hair' || slot === 'wall') {
      const color = it?.color ? hex(it.color) : slot === 'wall' ? WOOD : ownColor(scene, look, slot as 'gi' | 'hair');
      g.fillStyle(0x000000, 0.25).fillCircle(ix + 1, iy + 2, ir * 0.72);
      g.fillStyle(color).fillCircle(ix, iy, ir * 0.72);
      g.fillStyle(0xffffff, 0.35).fillCircle(ix - ir * 0.25, iy - ir * 0.25, ir * 0.2);
      if (!it && (slot === 'gi' || slot === 'hair')) g.lineStyle(2, 0xffffff, 0.9).lineBetween(ix - 6, iy + 4, ix + 6, iy + 4).strokeCircle(ix, iy - 3, 3);
    } else {
      g.lineStyle(3, 0xd8d2e8).strokeCircle(ix, iy, ir * 0.55).lineBetween(ix - ir * 0.4, iy + ir * 0.4, ix + ir * 0.4, iy - ir * 0.4);
    }
    // bottom strip: price, owned or worn
    const by = y + h - 25;
    if (it && !owned && !locked) {
      coinIcon(parent, x + 14, by + 9, 7);
      parent.add(scene.add.text(x + 24, by + 1, `${it.price}`, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${TYPE.label}px`, color: '#fff6dc' }).setResolution(crisp()).setStroke('#0d1233', 3));
    } else {
      const label = locked ? '' : worn ? W.wearing : it ? '✓' : (W.none as string);
      parent.add(scene.add.text(x + (w - 2) / 2, by + 1, label, { fontFamily: FONT, fontStyle: 'bold', fontSize: `${TYPE.label}px`, color: worn ? '#b8ffcf' : '#ffffff' }).setResolution(crisp()).setOrigin(0.5, 0).setStroke('#0d1233', 3));
    }
    if (locked) {
      const l = scene.add.graphics();
      // MENU POLISH (Dec 16): a lighter navy veil, so the look and its rarity colour still show, and the padlock
      // on its own round badge at the foot of the tile.
      l.fillStyle(0x0a0f33, 0.4).fillRoundedRect(x, y, w - 2, h - 4, 10);
      const ly = y + h - 24;
      l.fillStyle(0x03051a, 0.4).fillCircle(ix, ly + 2, 17);
      l.fillStyle(KIT.ink, 1).fillCircle(ix, ly, 17);
      l.fillStyle(0x24327f, 1).fillCircle(ix, ly, 14.5);
      l.lineStyle(1.5, 0x7f97ee, 0.9).strokeCircle(ix, ly, 13.5);
      parent.add(l);
      const lock = addUiIcon(scene, 'padlock-locked', ix, ly, 24);
      if (lock) parent.add(lock);
      else l.fillStyle(0xe8e0f8).fillRoundedRect(ix - 6, ly - 1, 12, 9, 2).lineStyle(2.5, 0xe8e0f8).strokeCircle(ix, ly - 4, 4.5);
    }
    if (worn) {
      const k = scene.add.graphics();
      k.lineStyle(3, 0xb8ffcf).strokeRoundedRect(x + 4, y + 4, w - 10, h - 12, 8);
      parent.add(k);
    }
    if (id === picked) {
      const k = scene.add.graphics();
      k.lineStyle(4, 0xffffff).strokeRoundedRect(x - 2, y - 2, w + 2, h, 12);
      parent.add(k);
    }
    if (it && profile.shop.wish === it.id) {
      parent.add(scene.add.text(x + w - 8, y + 4, '★', { fontFamily: FONT, fontStyle: 'bold', fontSize: '18px', color: '#ffd166' }).setOrigin(1, 0).setResolution(crisp()).setStroke('#140f1c', 3));
    }
    const hit = scene.add.zone(x + w / 2, y + h / 2, w, h).setInteractive({ useHandCursor: true });
    hit.on('pointerup', () => {
      const dragged = parent.getData('dragged') as (() => boolean) | undefined;
      if (dragged?.() || picked === id) return;
      picked = id;
      sfx.tap();
      draw();
    });
    parent.add(hit);
  };

  /** Plays the picked effect around the stage hero, again and again, the way it shows in the game. */
  const previewFx = (fx: NonNullable<ShopItem['fx']>, slot: ShopSlot, cx: number, feet: number, r: number, leftW: number) => {
    const tile = slot === 'win' ? Math.min(leftW / 3.4, r / 0.42) : r / 0.42;
    const at = { tile, depth: 0, add: (g: Phaser.GameObjects.GameObject) => layer.add(g) };
    let step = 0;
    const once = () => {
      if (slot === 'trail') playFx(scene, fx, cx + Math.sin(step++ * 0.9) * r * 0.9, feet, at);
      else if (slot === 'hit') playFx(scene, fx, cx + r * 1.4, feet - r, at);
      else playFx(scene, fx, cx, slot === 'win' ? feet - r * 1.2 : feet, at);
    };
    once();
    loops.push(scene.time.addEvent({ delay: slot === 'trail' ? 220 : slot === 'win' ? fx.lifeMs + 400 : 900, loop: true, callback: once }));
  };

  const close = () => {
    clearLoops();
    onClose();
  };

  draw();
  return {
    layer,
    pick: (id) => {
      picked = id;
      draw();
    },
    act: () => action?.(),
  };
}
