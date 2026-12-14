// Sensei Calls (Jay, Dec 3): Sensei calls a self-defense number ("Number seven!", spoken and shown), with no name and
// no steps. The student taps the steps from the drill pad's buttons (the called technique's moves plus a few from
// other techniques). Five calls make a round; the result shows how many were clean and the best round. The rules are
// in packages/sim/src/senseiCalls.ts.

import Phaser from 'phaser';
import { addPackIcon, playPackIcon } from '../art/uiIcons';
import { SENSEI_CALLS, callButtons, tapCall, type CallRound, type DrillBeat, type DrillDef, type DrillMoveDef } from '@dojo/sim';
import { sfx } from '../audio/Sfx';
import { speak } from '../audio/voice';
import WORDS from '../../../../content/dojo/practice-words.json';
import { reducedMotion } from '../game/motion';
import { DrillPad, fill } from './drillPractice';
import { GOLD, text, type ResultLine } from './practicePad';
import { view } from './theme';

export interface CallPadHooks {
  /** A step was played right: the hero does it. */
  beat(beat: DrillBeat, move: DrillMoveDef, index: number): void;
  /** A new number was called (the hero goes back to the ready stance). */
  called?(d: DrillDef): void;
  /** The fifth call was answered. The scene bows out, then calls `showRoundResult`. */
  done(round: CallRound): void;
  quit(): void;
}

/** The drill pad, answering Sensei's calls: the buttons change with each call. */
export class CallPad extends DrillPad {
  private readonly callText: Phaser.GameObjects.Text;
  private readonly badge: Phaser.GameObjects.Container;

  constructor(
    scene: Phaser.Scene,
    private readonly round: CallRound,
    /** Every technique Sensei may call (for the extra buttons). */
    private readonly pool: readonly DrillDef[],
    private readonly allMoves: readonly DrillMoveDef[],
    private readonly callHooks: CallPadHooks,
  ) {
    super(scene, round.calls[0], callButtons(round, pool, allMoves), { beat: callHooks.beat, done: () => callHooks.done(round), quit: callHooks.quit }, false, WORDS.calls);
    this.run = round.run;
    const { width } = view(scene);
    // Sensei's badge (a code-drawn placeholder face) and the called number, top middle.
    this.badge = senseiBadge(scene, width / 2 - 92, 66);
    this.callText = text(scene, width / 2 - 64, 66, '', 26, '#ffd166').setOrigin(0, 0.5);
    this.hud.add([this.badge, this.callText]);
    this.missText.setY(4).setFontSize(16);
    this.refresh();
  }

  start(): void {
    super.start();
    this.announce();
  }

  protected hintNote(): string {
    return WORDS.callsHintNote;
  }

  /** "Number seven!", shown and said. */
  private announce(): void {
    const d = this.round.calls[this.round.index];
    const line = fill(WORDS.callNumber, { n: d.number });
    this.callText.setText(line);
    speak(line, { rate: 0.9, pitch: 0.85 });
    if (!reducedMotion()) {
      this.scene.tweens.add({ targets: this.callText, scale: { from: 1.5, to: 1 }, duration: 260, ease: 'Back.Out' });
      this.scene.tweens.add({ targets: this.badge, scale: { from: 1.15, to: 1 }, duration: 260, ease: 'Back.Out' });
    }
    this.callHooks.called?.(d);
  }

  protected tapMove(id: string): void {
    if (!this.active) return;
    sfx.unlock();
    const index = this.round.run.index;
    const beat = this.round.run.beats[index];
    const r = tapCall(this.round, id);
    if (r === 'wrong') this.miss(id);
    else {
      this.press(id);
      sfx.kataRight(index, false);
      this.callHooks.beat(beat, this.move(id), index);
      if (r === 'next') {
        // A short pause, then the next call with its own buttons.
        this.active = false;
        this.scene.time.delayedCall(900, () => {
          if (!this.layer.active) return;
          this.run = this.round.run;
          this.drill = this.round.calls[this.round.index];
          this.clearMoves();
          this.moves = callButtons(this.round, this.pool, this.allMoves);
          const { width, height } = view(this.scene);
          this.layoutSides(width, height);
          this.active = true;
          this.refresh();
          this.announce();
        });
      } else if (r === 'done') this.finish();
    }
    this.refresh();
  }

  protected refresh(): void {
    if (!this.round) return;
    const r = this.round;
    this.stepText.setText(fill(WORDS.callOf, { i: Math.min(r.index + 1, r.calls.length), total: r.calls.length }));
    this.missText.setText(fill(WORDS.cleanSoFar, { n: r.cleanCount }));
    const hint = r.index < r.calls.length && (r.run.missesHere >= 2 || r.run.hintHere) ? r.run.beats[r.run.index]?.move ?? null : null;
    this.applyGlow(hint);
  }

  /** The round's card: how many were clean, the best round, and the coins. */
  showRoundResult(o: { coins: number; best: boolean; perfect: boolean; bestCount: number; again: () => void; done: () => void }): void {
    const total = this.round.calls.length;
    const lines: ResultLine[] = [{ text: o.perfect ? WORDS.roundPerfect : fill(WORDS.roundClean, { n: this.round.cleanCount, total }), size: 17 }];
    lines.push(o.best ? { text: WORDS.roundBest, size: 13, color: '#7fe0a8' } : { text: fill(WORDS.bestRound, { n: o.bestCount, total: SENSEI_CALLS.perRound }), size: 13 });
    this.resultCard({
      title: WORDS.roundDone,
      lines,
      coinsLine: o.coins > 0 ? fill(o.coins === 1 ? WORDS.oneCoin : WORDS.coins, { coins: o.coins }) : WORDS.noCoinsToday,
      again: o.again,
      done: o.done,
    });
  }
}

/** B13 (Jay OK Dec 13): the Sensei Calls badge, head and shoulders of the staff-jay model, breathing. */
export const SENSEI_BADGE_PACK = 'sensei-badge';

/**
 * The Sensei badge: the Blender portrait (B13) with "Sensei" under it. A round gold badge with a simple code-drawn
 * Sensei (face, hair, a black belt's collar) is the fallback when the art isn't loaded.
 */
function senseiBadge(scene: Phaser.Scene, x: number, y: number): Phaser.GameObjects.Container {
  const art = addPackIcon(scene, SENSEI_BADGE_PACK, 'sensei-badge', 0, 0, 56);
  if (art) {
    playPackIcon(scene, art, SENSEI_BADGE_PACK, 'sensei-badge-idle');
    return scene.add.container(x, y, [art, text(scene, 0, 30, WORDS.sensei, 10, '#ffd166').setOrigin(0.5, 0)]);
  }
  const g = scene.add.graphics();
  g.fillStyle(0x000000, 0.35).fillCircle(0, 3, 24);
  g.fillStyle(0x2d2245, 1).fillCircle(0, 0, 24).lineStyle(3, GOLD, 0.95).strokeCircle(0, 0, 24);
  g.fillStyle(0xf2f2f2, 1).fillTriangle(-16, 20, 16, 20, 0, 6);
  g.fillStyle(0x14121c, 1).fillTriangle(-6, 20, 6, 20, 0, 9);
  g.fillStyle(0xe2b48c, 1).fillCircle(0, -3, 11);
  g.fillStyle(0x3a2519, 1).fillEllipse(0, -11, 22, 9);
  g.fillStyle(0x14121c, 1).fillCircle(-4, -3, 1.6).fillCircle(4, -3, 1.6);
  g.lineStyle(1.5, 0x14121c, 1).beginPath().arc(0, 1, 4, 0.2, Math.PI - 0.2).strokePath();
  const label = text(scene, 0, 30, WORDS.sensei, 10, '#ffd166').setOrigin(0.5, 0);
  return scene.add.container(x, y, [g, label]);
}
