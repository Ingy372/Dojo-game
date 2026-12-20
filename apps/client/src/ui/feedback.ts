// Beta tracking (Dec 14): the "Send feedback" box. A tester writes what they think (or just taps a
// quick button) and it goes to the game's makers only: this is not chat, and no player ever sees it.
// Words: content/settings/feedback.json. Sending (and keeping a note while offline): game/track.ts.

import Phaser from 'phaser';
import WORDS from '../../../../content/settings/feedback.json';
import { sfx } from '../audio/Sfx';
import { sendFeedback, track } from '../game/track';
import { button } from './button';
import { FONT, UI_SCALE, crisp, view } from './theme';
import { GREEN, MIN_TAP } from './tokens';

export const FEEDBACK_TEXT = WORDS;

/** Where everything sits, in layout points (pure, so the sizes can be checked for small phones). */
export function feedbackLayout(width: number, height: number, tagCount: number): {
  w: number; left: number; titleY: number; boxY: number; boxH: number; helpY: number; tagY: number; tagW: number; tagGap: number; rowY: number; statusY: number;
} {
  const w = Math.min(620, width - 24);
  const left = (width - w) / 2;
  const titleY = 8;
  // The typing box sits high on the screen, so the phone keyboard doesn't cover it.
  const boxY = 38;
  const rowY = height - 10 - MIN_TAP;
  const tagY = rowY - 10 - MIN_TAP;
  const helpY = tagY - 24;
  const boxH = Math.max(60, Math.min(220, helpY - 8 - boxY));
  const tagGap = 8;
  const tagW = (w - tagGap * (tagCount - 1)) / Math.max(1, tagCount);
  return { w, left, titleY, boxY, boxH, helpY, tagY, tagW, tagGap, rowY, statusY: rowY + MIN_TAP / 2 };
}

/**
 * Opens the feedback box over `scene`. `onClose` runs when it goes away (sent, saved or cancelled).
 * The typing box is a real page text box placed over the game, so the phone keyboard works.
 */
export function openFeedback(scene: Phaser.Scene, onClose: () => void, depth = 90, from = 'settings'): Phaser.GameObjects.Container {
  const t = WORDS;
  // Dec 20: where the box was opened from (settings, home, knocked-out), so we see which button gets used.
  track('feedback_open', { from });
  const { width, height } = view(scene);
  const L = feedbackLayout(width, height, t.tags.length);
  const box = scene.add.container(0, 0).setDepth(depth);
  box.add(scene.add.rectangle(0, 0, width, height, 0x0a0810, 0.98).setOrigin(0).setInteractive());
  const label = (x: number, y: number, s: string, size: number, color: string, bold = false) =>
    scene.add.text(x, y, s, { fontFamily: FONT, fontStyle: bold ? 'bold' : 'normal', fontSize: `${size}px`, color, wordWrap: { width: L.w } }).setResolution(crisp());
  box.add(label(width / 2, L.titleY, t.title, 20, '#ffd166', true).setOrigin(0.5, 0));
  const help = label(width / 2, L.helpY, t.help, 13, '#b9ad99').setOrigin(0.5, 0);
  box.add(help);

  // The typing box: sized in shares of the game area, so it sits right at every screen size.
  const host = document.getElementById('game') ?? document.body;
  const area = document.createElement('textarea');
  area.maxLength = t.maxChars;
  area.placeholder = t.boxHint;
  area.setAttribute('aria-label', t.title);
  area.setAttribute('autocapitalize', 'sentences');
  area.enterKeyHint = 'done';
  const pct = (v: number, of: number) => `${(100 * v) / of}%`;
  // 16px or more: below that an iPhone zooms the page when the box is tapped.
  area.style.cssText = `position:absolute;left:${pct(L.left, width)};top:${pct(L.boxY, height)};width:${pct(L.w, width)};height:${pct(L.boxH, height)};box-sizing:border-box;margin:0;padding:8px 12px;font:${Math.round(17 * UI_SCALE)}px/1.3 system-ui,sans-serif;color:#14121c;background:#f2e3c4;border:3px solid #ffd166;border-radius:10px;outline:none;resize:none;z-index:5;user-select:text;-webkit-user-select:text;touch-action:auto;`;
  // Typing must not reach the game's own keyboard controls.
  for (const type of ['keydown', 'keyup', 'keypress'] as const) area.addEventListener(type, (e) => e.stopPropagation());
  host.appendChild(area);
  // Once there is something to send, the small line goes back to its usual words.
  const calm = () => help.setText(t.help).setColor('#b9ad99');
  area.addEventListener('input', calm);

  let closed = false;
  let busy = false;
  const picked = new Set<string>();
  const close = () => {
    if (closed) return;
    closed = true;
    area.blur();
    area.remove();
    box.destroy();
    onClose();
  };
  // If the screen itself goes away (or is redrawn at a new size), the page text box must go with it.
  box.once(Phaser.GameObjects.Events.DESTROY, () => area.remove());
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, () => area.remove());

  const status = label(width / 2, L.statusY, '', 16, '#fff6e0', true).setOrigin(0.5).setVisible(false);
  box.add(status);
  const say = (s: string, color = '#fff6e0') => status.setText(s).setColor(color).setVisible(true);

  // Quick buttons: tap to pick, tap again to unpick. Redrawn on each tap so the gold outline shows.
  let tagParts: Phaser.GameObjects.GameObject[] = [];
  const drawTags = () => {
    tagParts.forEach((o) => o.destroy());
    tagParts = [];
    t.tags.forEach((tag, i) => {
      const on = picked.has(tag);
      const b = button(scene, { x: L.left + i * (L.tagW + L.tagGap), y: L.tagY, w: L.tagW, h: MIN_TAP, label: tag, color: on ? 0x8a5a1e : 0x2a2536, size: 15, selected: on, labelWrap: L.tagW - 8, onTap: () => {
        if (busy) return;
        if (on) picked.delete(tag);
        else picked.add(tag);
        calm();
        drawTags();
      } }, box);
      tagParts.push(b.visual, b.hit);
    });
  };
  drawTags();

  // Cancel and Send, side by side at the bottom. They give way to the "Thank you" line once sent.
  const bw = Math.min(170, (L.w - 12) / 2);
  const cancel = button(scene, { x: width / 2 - bw - 6, y: L.rowY, w: bw, h: MIN_TAP, label: t.cancel, color: 0x4a4a55, size: 17, onTap: () => {
    if (!busy) close();
  } }, box);
  const send = button(scene, { x: width / 2 + 6, y: L.rowY, w: bw, h: MIN_TAP, label: t.send, color: GREEN, size: 17, onTap: () => {
    if (busy) return;
    const text = area.value.trim();
    if (text.length === 0 && picked.size === 0) {
      // Nothing to send yet: the small line under the box says what to do.
      sfx.tap();
      help.setText(t.empty).setColor('#ffd166');
      return;
    }
    busy = true;
    area.blur();
    area.readOnly = true;
    [cancel, send].forEach((b) => {
      b.visual.setVisible(false);
      b.hit.disableInteractive();
    });
    say(t.sending);
    void sendFeedback(text, [...picked]).then((result) => {
      if (closed || !box.active) return;
      sfx.place(true);
      say(result === 'sent' ? t.sent : t.saved, '#b8ffcf');
      scene.time.delayedCall(1600, close);
    });
  } }, box);
  return box;
}
