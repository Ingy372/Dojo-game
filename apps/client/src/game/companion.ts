// Visual overhaul (Nov 22): the shop's pet and aura, worn by the hero in the dojo, the town and the Tower.
// The pet trots after the hero (it never blocks, never fights, never changes a fight) and the aura glows under the
// hero's feet at the shop effects' depth, so it stays under every danger mark.
import Phaser from 'phaser';
import { wornExtras, type AuraRecipe } from '@dojo/sim';
import { characterArt } from '../art/art';
import { LayeredSprite } from '../art/LayeredSprite';
import { addShadow } from '../art/player';
import { reducedMotion } from './motion';
import { AuraFx, auraArtPack, type AuraPlace } from '../fx/aura';
import { loadSave } from './save';
import { SHOP } from './shop';

/** What the hero wears now (read fresh, so a purchase shows in the next scene). */
export function wornCompanions(): { aura: AuraRecipe | null; pet: string | null; auraId: string | null } {
  const worn = wornExtras(loadSave(), SHOP);
  // B15: the worn aura's shop item, for its Blender art.
  const auraId = worn.aura ? SHOP.items.find((i) => i.aura === worn.aura)?.id ?? null : null;
  return { ...worn, auraId };
}

/** The art pack a pet needs (each pet is its own small pack). */
export const petPack = (pet: string) => pet;

/** Packs to load for what the hero wears. */
export function companionPacks(): string[] {
  const { pet, auraId } = wornCompanions();
  const aura = auraArtPack(auraId);
  return [...(pet ? [petPack(pet)] : []), ...(aura ? [aura] : [])];
}

/** Every pet in full detail, idle and facing down-left: the shop's cards and big preview only (Nov 22). */
export const PETS_BIG_PACK = 'pets-big';

/**
 * A pet sprite standing on its own (the shop), or null if its art isn't loaded. `big` uses the full-detail pack,
 * which only has the idle facing down-left (direction 5).
 */
export function makePetSprite(scene: Phaser.Scene, pet: string, big = false): LayeredSprite | null {
  const art = big ? characterArt(scene, PETS_BIG_PACK, pet) : characterArt(scene, petPack(pet), 'pet');
  if (!art) return null;
  const s = new LayeredSprite(scene, art);
  // Pets v2 frames are 1.6 tiles wide and the pet stands in the middle third, so the shadow is 0.28 of the frame.
  s.container.addAt(addShadow(scene, art.frameWidth * 0.28), 0);
  s.autoUpdate();
  return s;
}

/** The shop's big preview: the pet shows its trick soon after it appears, then every few seconds. */
export function petShowOff(scene: Phaser.Scene, pet: LayeredSprite): Phaser.Time.TimerEvent {
  let waitMs = 1200;
  return scene.time.addEvent({
    delay: 200,
    loop: true,
    callback: () => {
      if (pet.current === 'trick') {
        if (pet.finished) pet.play('idle');
        return;
      }
      waitMs -= 200;
      if (waitMs <= 0 && pet.has('trick') && !reducedMotion()) {
        waitMs = 4500;
        pet.play('trick', { restart: true });
      }
    },
  });
}

export class Companions {
  readonly pet: LayeredSprite | null;
  readonly aura: AuraFx | null;
  private px: number;
  private py: number;
  /** Pets v2 (Dec 13): how long the pet has stood still (it sits down after a while), and its next trick by itself. */
  private stillMs = 0;
  private nextTrickMs = 20000 + Math.random() * 20000;
  /** A one-shot animation being played (happy jump or trick), until it ends. */
  private oneShot: string | null = null;

  /**
   * @param tile pixels per tile in this scene
   * @param scale the hero sprite's scale (pets are drawn at the same scale)
   */
  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    private readonly tile: number,
    scale: number,
    place: AuraPlace,
    addToWorld?: (o: Phaser.GameObjects.GameObject) => void,
  ) {
    const worn = wornCompanions();
    this.px = x + tile * 0.6;
    this.py = y + tile * 0.2;
    this.aura = worn.aura ? new AuraFx(scene, worn.aura, { addFront: addToWorld, ...place }, worn.auraId) : null;
    this.pet = worn.pet ? makePetSprite(scene, worn.pet) : null;
    if (this.pet) {
      this.pet.container.setScale(scale).setPosition(this.px, this.py);
      addToWorld?.(this.pet.container);
      // Jay, Dec 13: tapping your pet makes it do its trick.
      const art = this.pet.art;
      this.pet.container.setInteractive(new Phaser.Geom.Circle(0, -art.frameWidth * 0.14, art.frameWidth * 0.26), Phaser.Geom.Circle.Contains);
      this.pet.container.on('pointerdown', () => this.trick());
    }
  }

  /** The pet's own trick (a tap, or now and then by itself). Nothing happens if this pet has no trick. */
  trick(): void {
    this.playOnce('trick');
  }

  /** The pet's happy jump (the hero won a room). */
  cheer(): void {
    this.playOnce('happy');
  }

  private playOnce(name: string): void {
    if (!this.pet || !this.pet.has(name) || this.oneShot) return;
    this.oneShot = name;
    this.pet.play(name, { restart: true });
  }

  /** Call every frame with the hero's feet (pixels); depthOf gives the depth a thing standing at y should have. */
  update(x: number, y: number, dtMs: number, depthOf?: (y: number) => number, heroDepth?: number): void {
    // The aura's front layer sits just over the hero.
    this.aura?.draw(x, y, undefined, heroDepth !== undefined ? heroDepth + 0.01 : undefined);
    const pet = this.pet;
    if (!pet) return;
    // Stay about 0.7 tiles from the hero, a little behind; ease toward that spot.
    const dx = x - this.px;
    const dy = y - this.py;
    const d = Math.hypot(dx, dy);
    const want = this.tile * 0.7;
    let moving = false;
    if (d > want) {
      const k = Math.min(1, (dtMs / 1000) * 5.5 * ((d - want) / this.tile + 0.4));
      this.px += dx * k * ((d - want) / d);
      this.py += dy * k * ((d - want) / d);
      moving = d - want > this.tile * 0.08;
      pet.face(dx, dy);
    }
    if (d > this.tile * 6) {
      // left far behind (a door, a jump): pop next to the hero
      this.px = x + this.tile * 0.6;
      this.py = y + this.tile * 0.2;
    }
    if (this.oneShot && (pet.finished || pet.current !== this.oneShot)) {
      this.oneShot = null;
      this.stillMs = 0;
    }
    this.stillMs = moving ? 0 : this.stillMs + dtMs;
    if (!this.oneShot) {
      // Standing still for a while: it sits down. Now and then it does its trick by itself.
      pet.play(moving ? 'walk' : this.stillMs > 6000 && pet.has('sit') ? 'sit' : 'idle');
      this.nextTrickMs -= moving ? 0 : dtMs;
      if (this.nextTrickMs <= 0) {
        this.nextTrickMs = 25000 + Math.random() * 25000;
        if (!reducedMotion()) this.trick();
      }
    }
    pet.container.setPosition(this.px, this.py);
    if (depthOf) pet.container.setDepth(depthOf(this.py));
  }

  destroy(): void {
    this.aura?.destroy();
    this.pet?.container.destroy();
  }
}
