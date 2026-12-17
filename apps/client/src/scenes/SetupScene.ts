// Beta setup (Jay, Dec 14): a new player types their first name and last initial, then picks their
// real belt and stripes. Two short steps with big buttons. Everything stays on this phone. With
// `edit` it is the Settings "Name" button: only the name step, then back to the dojo.

import Phaser from 'phaser';
import { applyBeltEntry, feedEntry, makeNameEntry, NAME_MAX, recordBeltEntry, type BeltEntry } from '@dojo/sim';
import TEXT from '../../../../content/settings/setup.json';
import { sfx } from '../audio/Sfx';
import { loadSave, writeSave } from '../game/save';
import { baseFeed } from '../game/student';
import { button } from '../ui/button';
import { kitBackdrop, kitCard } from '../ui/kit';
import { crisp, FONT, hiDpi, view } from '../ui/theme';
import { GREEN } from '../ui/tokens';

type Step = 'name' | 'belt';

export class SetupScene extends Phaser.Scene {
  private step: Step = 'name';
  private edit = false;
  private first = '';
  private initial = '';
  private pick: BeltEntry = { belt: '', stripes: 0 };
  private ui!: Phaser.GameObjects.Container;
  private fields: HTMLElement | null = null;
  private leaving = false;

  constructor() {
    super('Setup');
  }

  init(data: { edit?: boolean }): void {
    this.edit = data?.edit === true;
    this.step = 'name';
    this.leaving = false;
    const save = loadSave();
    this.first = save.nameEntry?.firstName ?? '';
    this.initial = save.nameEntry?.lastInitial ?? '';
    this.pick = { ...feedEntry(applyBeltEntry(baseFeed(), save.beltEntry)) };
  }

  create(): void {
    hiDpi(this.cameras.main);
    this.cameras.main.setBackgroundColor(0x14121c);
    this.ui = this.add.container(0, 0);
    this.render();
    const redraw = () => this.render();
    this.scale.on(Phaser.Scale.Events.RESIZE, redraw);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.scale.off(Phaser.Scale.Events.RESIZE, redraw);
      this.removeFields();
    });
    this.cameras.main.fadeIn(250, 10, 8, 16);
  }

  private text(x: number, y: number, s: string, size: number, color: string, bold = false, wrap = 0): Phaser.GameObjects.Text {
    const t = this.add
      .text(x, y, s, { fontFamily: bold ? 'Georgia, serif' : FONT, fontStyle: bold ? 'bold' : 'normal', fontSize: `${size}px`, color, align: 'center', wordWrap: wrap ? { width: wrap } : undefined })
      .setOrigin(0.5, 0)
      .setResolution(crisp());
    this.ui.add(t);
    return t;
  }

  private render(): void {
    this.ui.removeAll(true);
    // MENU POLISH (Dec 16): the first two screens wear the menu look too (the sky, and a card behind the choices).
    const { width, height } = view(this);
    this.ui.add(kitBackdrop(this, width, height));
    const cw = Math.min(680, width - 16);
    this.ui.add(kitCard(this, (width - cw) / 2, 2, cw, Math.min(height - 8, this.step === 'name' ? Math.round(height * 0.36) + 140 : 312), { topLeft: true, alpha: 0.82 }));
    if (this.step === 'name') this.renderName();
    else {
      this.removeFields();
      this.renderBelt();
    }
  }

  // ---- step 1: the name ----

  private renderName(): void {
    const { width, height } = view(this);
    const w = Math.min(560, width - 32);
    this.text(width / 2, Math.round(height * 0.06), TEXT.nameTitle, 24, '#ffd166', true);
    this.text(width / 2, Math.round(height * 0.06) + 36, TEXT.nameHelp, 15, '#e8d9b5', false, w);
    // The typing boxes are real page inputs (so the phone keyboard works), placed high on the
    // screen so the keyboard doesn't cover them.
    this.showFields(0.36);
    const bw = 150;
    const by = Math.min(height - 12 - 48, Math.round(height * 0.36) + 74);
    if (this.edit) {
      button(this, { x: width / 2 - bw - 8, y: by, w: bw, h: 48, label: TEXT.back, color: 0x4a4a55, size: 17, onTap: () => this.leave(false) }, this.ui);
      button(this, { x: width / 2 + 8, y: by, w: bw, h: 48, label: TEXT.save, color: GREEN, size: 17, onTap: () => this.nameDone() }, this.ui);
    } else button(this, { x: width / 2 - bw / 2, y: by, w: bw, h: 48, label: TEXT.next, color: GREEN, size: 17, onTap: () => this.nameDone() }, this.ui);
  }

  private showFields(topShare: number): void {
    // Dec 17 (Jay's phone): the phone keyboard opening changes the screen size, which redraws this
    // screen. The boxes must survive that: making new ones drops the typing focus and the keyboard
    // closes again at once. They are placed in percentages, so they need no move either.
    if (this.fields?.isConnected) return;
    this.removeFields();
    const host = document.getElementById('game') ?? document.body;
    const row = document.createElement('div');
    row.style.cssText = `position:absolute;left:0;right:0;top:${topShare * 100}%;display:flex;gap:12px;justify-content:center;align-items:center;z-index:5;touch-action:auto;`;
    const make = (placeholder: string, value: string, widthCss: string, max: number, onInput: (v: string) => void): HTMLInputElement => {
      const el = document.createElement('input');
      el.type = 'text';
      el.placeholder = placeholder;
      el.value = value;
      el.maxLength = max;
      el.autocomplete = 'off';
      el.setAttribute('autocapitalize', 'words');
      el.setAttribute('autocorrect', 'off');
      el.spellcheck = false;
      el.enterKeyHint = 'next';
      el.setAttribute('aria-label', placeholder);
      // 20px text: big enough to read, and above the size where iPhones zoom the page on focus.
      el.style.cssText = `width:${widthCss};height:52px;box-sizing:border-box;padding:0 14px;font:600 20px system-ui,sans-serif;color:#14121c;background:#f2e3c4;border:3px solid #ffd166;border-radius:10px;outline:none;user-select:text;-webkit-user-select:text;touch-action:auto;text-align:center;`;
      el.addEventListener('input', () => onInput(el.value));
      // Typing must not reach the game's own keyboard controls.
      el.addEventListener('keydown', (e) => e.stopPropagation());
      el.addEventListener('keyup', (e) => e.stopPropagation());
      row.appendChild(el);
      return el;
    };
    const first = make(TEXT.firstName, this.first, 'min(46vw, 260px)', NAME_MAX, (v) => { this.first = v; });
    const init = make(TEXT.lastInitial, this.initial, 'min(26vw, 130px)', 1, (v) => { this.initial = v; });
    first.addEventListener('keydown', (e) => { if (e.key === 'Enter') init.focus(); });
    init.addEventListener('keydown', (e) => { if (e.key === 'Enter') { init.blur(); this.nameDone(); } });
    host.appendChild(row);
    this.fields = row;
  }

  private removeFields(): void {
    this.fields?.remove();
    this.fields = null;
  }

  private nameDone(): void {
    const entry = makeNameEntry(this.first, this.initial);
    if (!entry) {
      sfx.tap();
      this.toast(TEXT.nameMissing);
      (this.fields?.querySelector('input') as HTMLInputElement | null)?.focus();
      return;
    }
    sfx.place(true);
    this.first = entry.firstName;
    this.initial = entry.lastInitial;
    (document.activeElement as HTMLElement | null)?.blur?.();
    if (this.edit) {
      const save = loadSave();
      save.nameEntry = entry;
      writeSave(save);
      this.leave(true);
      return;
    }
    this.step = 'belt';
    this.render();
  }

  private toast(line: string): void {
    const { width, height } = view(this);
    const t = this.add.text(width / 2, Math.round(height * 0.36) - 30, line, { fontFamily: FONT, fontStyle: 'bold', fontSize: '15px', color: '#ffb3a0' }).setOrigin(0.5, 0).setResolution(crisp()).setDepth(20);
    this.tweens.add({ targets: t, alpha: 0, delay: 1800, duration: 400, onComplete: () => t.destroy() });
  }

  // ---- step 2: the belt and stripes ----

  private renderBelt(): void {
    const { width, height } = view(this);
    const belts = baseFeed().school.belts;
    const w = Math.min(600, width - 32);
    const left = (width - w) / 2;
    this.text(width / 2, 8, TEXT.beltTitle, 22, '#ffd166', true);
    this.text(width / 2, 38, TEXT.beltHelp, 14, '#e8d9b5', false, w);
    const cols = 5;
    const gap = 8;
    const cw = (w - gap * (cols - 1)) / cols;
    const ch = 46;
    const top = 84;
    const chip = (x: number, y: number, cw2: number, label: string, swatch: number | null, on: boolean, tap: () => void) => {
      const b = button(this, { x, y, w: cw2, h: ch, label, color: on ? GREEN : 0x2a2536, size: 13, selected: on, labelWrap: cw2 - (swatch !== null ? 26 : 8), labelDx: swatch !== null ? 8 : 0, onTap: () => { sfx.place(true); tap(); this.render(); } }, this.ui);
      if (swatch !== null) b.visual.addAt(this.add.rectangle(-cw2 / 2 + 6, -7, 14, 14, swatch).setOrigin(0).setStrokeStyle(1, 0xffffff, 0.6), 2);
    };
    belts.forEach((b, i) => {
      chip(left + (i % cols) * (cw + gap), top + Math.floor(i / cols) * (ch + gap), cw, b.name, Number.parseInt(b.color.replace('#', ''), 16) || 0xffffff, b.id === this.pick.belt, () => {
        if (this.pick.belt !== b.id) this.pick = { belt: b.id, stripes: 0 };
      });
    });
    const rows = Math.ceil(belts.length / cols);
    const sy = top + rows * (ch + gap) + 4;
    this.ui.add(this.add.text(left, sy + ch / 2, TEXT.stripes, { fontFamily: FONT, fontStyle: 'bold', fontSize: '15px', color: '#e8d9b5' }).setOrigin(0, 0.5).setResolution(crisp()));
    [0, 1, 2].forEach((n) => chip(left + 90 + n * (64 + gap), sy, 64, String(n), null, this.pick.stripes === n, () => { this.pick.stripes = n; }));
    const beltName = belts.find((b) => b.id === this.pick.belt)?.name ?? '';
    const name = this.initial ? `${this.first} ${this.initial}.` : this.first;
    this.ui.add(this.add.text(left + w, sy + ch / 2, TEXT.hello.replace('{name}', name).replace('{belt}', beltName), { fontFamily: FONT, fontStyle: 'bold', fontSize: '15px', color: '#ffd166' }).setOrigin(1, 0.5).setResolution(crisp()));
    const bw = 150;
    const by = Math.min(height - 8 - 46, sy + ch + 12);
    button(this, { x: width / 2 - bw - 8, y: by, w: bw, h: 46, label: TEXT.back, color: 0x4a4a55, size: 17, onTap: () => { this.step = 'name'; this.render(); } }, this.ui);
    button(this, { x: width / 2 + 8, y: by, w: bw, h: 46, label: TEXT.start, color: GREEN, size: 17, onTap: () => this.finish() }, this.ui);
  }

  private finish(): void {
    if (this.leaving) return;
    const entry = makeNameEntry(this.first, this.initial);
    if (!entry) {
      this.step = 'name';
      this.render();
      return;
    }
    const save = loadSave();
    save.nameEntry = entry;
    save.beltEntry = recordBeltEntry(baseFeed().school.belts, save.beltEntry, this.pick);
    writeSave(save);
    sfx.place(true);
    this.leave(true);
  }

  private leave(_saved: boolean): void {
    if (this.leaving) return;
    this.leaving = true;
    this.removeFields();
    this.cameras.main.fadeOut(250, 10, 8, 16);
    this.cameras.main.once(Phaser.Cameras.Scene2D.Events.FADE_OUT_COMPLETE, () => {
      if (this.edit) this.scene.start('Dojo');
      else this.scene.start('Create', { first: true });
    });
  }
}
