import SCREENS from '../../../../content/settings/screens.json';
import Phaser from 'phaser';
import { crisp, hiDpi, view } from '../ui/theme';

declare const __BUILD_TIME__: string;
import { loadArt } from '../art/art';
import { hasLook, loadLook, playerPacks } from '../game/look';
import { addTitleBackdrop, type TitleBackdrop } from '../fx/titleBackdrop';
import { addTitleAlive, loadTitleAlive, releaseTitleAlive } from '../fx/titleAlive';
import { artAlive } from '../fx/artAlive';
import { makeStandingCharacter } from '../art/player';
import { sfx } from '../audio/Sfx';
import { reducedMotion } from '../game/motion';
import { markSavedNoteSeen, needsSavedNote, testFlags } from '../game/beta';
import SAFE_TEXT from '../../../../content/settings/safety.json';
import { GREEN } from '../ui/tokens';
import { startTowerRun } from '../game/tower';
import { loadSave } from '../game/save';
import { currentTraining } from '../game/student';
import { kitScreen } from '../ui/kit';

export class TitleScene extends Phaser.Scene {
  private title!: Phaser.GameObjects.Text;
  private subtitle!: Phaser.GameObjects.Text;
  private belt!: Phaser.GameObjects.Rectangle;
  private prompt!: Phaser.GameObjects.Text;
  /** Visual polish (Dec 3): the living picture behind the words, and the player's own hero looking on. */
  private backdrop: TitleBackdrop | null = null;
  private hero: Phaser.GameObjects.Container | null = null;
  /** The rendered title settles in only the first time it is laid out, not after a resize. */
  private settled = false;

  constructor() {
    super('Title');
  }

  preload(): void {
    // The character's art is used everywhere, so it loads first (with a small note while it does).
    hiDpi(this.cameras.main);
    const { width, height } = view(this);
    const note = this.add
      .text(width / 2, height / 2, 'Loading…', { fontFamily: 'system-ui, sans-serif', fontSize: '18px', color: '#a9b8ee' })
      .setOrigin(0.5)
      .setResolution(crisp());
    this.load.once(Phaser.Loader.Events.COMPLETE, () => note.destroy());
    loadArt(this, playerPacks());
    // Art alive (Dec 3): the rendered, moving title scene, test link ?art=alive only until Jay approves it.
    if (artAlive()) loadTitleAlive(this);
  }

  create(): void {
    hiDpi(this.cameras.main);
    this.settled = false;
    const crisp = window.devicePixelRatio || 1;
    // U-KIT: the title screen opens on the kit sky, like every menu.

    this.title = this.add
      .text(0, 0, 'Dojo Ascent', {
        fontFamily: 'Georgia, serif',
        color: '#ffe36a',
        fontStyle: 'bold',
      })
      .setOrigin(0.5)
      .setShadow(0, 3, 'rgba(20,18,44,0.7)', 8, false, true)
      .setResolution(crisp);

    // Placeholder white belt under the title.
    this.belt = this.add.rectangle(0, 0, 10, 10, 0xffffff);

    this.subtitle = this.add
      .text(0, 0, SCREENS.titleLine, {
        fontFamily: 'system-ui, sans-serif',
        color: '#a9b8ee',
      })
      .setOrigin(0.5)
      .setShadow(0, 2, 'rgba(20,18,44,0.8)', 5, false, true)
      .setResolution(crisp);

    this.prompt = this.add
      .text(0, 0, 'Tap to start', {
        fontFamily: 'system-ui, sans-serif',
        color: '#fff6dc',
        fontStyle: 'bold',
      })
      .setOrigin(0.5)
      .setShadow(0, 2, 'rgba(20,18,44,0.8)', 5, false, true)
      .setResolution(crisp);
    // The pulse stops with reduced motion.
    const pulse = this.tweens.add({ targets: this.prompt, alpha: 0.35, duration: 900, yoyo: true, repeat: -1 });

    // Reduced motion (K12; the switch is in Settings) stops it.
    if (reducedMotion()) {
      pulse.pause();
      this.prompt.setAlpha(1);
    }

    // Which version this is (when it was built), to check a phone has the newest one.
    const built = new Date(__BUILD_TIME__);
    const stamp = built.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
    this.add
      .text(8, 6, `Version: ${stamp}`, { fontFamily: 'system-ui, sans-serif', fontSize: '11px', color: '#b8b3d6' })
      .setResolution(crisp);

    let started = false;
    // B-SAFE: on first launch, a note that progress is saved only on this phone. A tap closes it.
    let note = needsSavedNote() ? this.savedNote() : null;
    this.input.on(Phaser.Input.Events.POINTER_UP, () => {
      if (note) {
        note.destroy();
        note = null;
        markSavedNoteSeen();
        return;
      }
      if (started) return;
      started = true;
      // Phones only allow sound after a touch, so switch it on here.
      sfx.unlock();
      const params = testFlags();
      if (params.get('room') === 'training') this.scene.start('Game');
      // Test link: ?room=town opens the town straight away (add &townstage=1-10 for a belt's town, &crowd=20 for classmates).
      else if (params.get('room') === 'town') this.scene.start('ActionZoneTown', { from: 'home' });
      // Test link: ?room=intro plays the opening cutscene, then the tutorial floor (Nov 23).
      else if (params.get('room') === 'intro') this.scene.start('ActionZoneTown', { intro: { run: startTowerRun(loadSave(), currentTraining(), { replayTutorial: true }) } });
      // Test link: ?room=street opens the Street Smarts House (Nov 23).
      else if (params.get('room') === 'street') this.scene.start('StreetHouse');
      // Test link: ?room=dojo opens the Action Zone inside room straight away.
      else if (params.get('room') === 'dojo') this.scene.start('ActionZoneInside');
      // Test link: ?street=store-separated opens a Street Smarts scenario straight away.
      else if (params.get('street')) this.scene.start('StreetSmarts', { id: params.get('street') });
      // A new student makes their character first.
      // Beta setup (Dec 14): before that, they type their name and pick their real belt, once.
      else if (!hasLook()) this.scene.start(loadSave().nameEntry ? 'Create' : 'Setup', { first: true });
      else this.scene.start('Dojo');
    });

    this.layout();
    this.scale.on(Phaser.Scale.Events.RESIZE, this.layout, this);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.scale.off(Phaser.Scale.Events.RESIZE, this.layout, this);
      this.backdrop?.destroy();
      this.backdrop = null;
      this.hero = null;
      if (artAlive()) releaseTitleAlive(this);
    });
  }

  private savedNote(): Phaser.GameObjects.Container {
    const t = SAFE_TEXT;
    const { width, height } = view(this);
    const box = this.add.container(0, 0).setDepth(100);
    const w = Math.min(460, width - 40);
    box.add(kitScreen(this, width, height));
    const title = this.add.text(width / 2, height * 0.18, t.savedNoteTitle, { fontFamily: 'Georgia, serif', fontStyle: 'bold', fontSize: '22px', color: '#ffd166' }).setOrigin(0.5, 0).setResolution(crisp());
    const body = this.add.text(width / 2, title.y + title.height + 14, t.savedNoteLines.join('\n\n'), { fontFamily: 'system-ui, sans-serif', fontSize: '16px', color: '#dbe6ff', align: 'center', wordWrap: { width: w } }).setOrigin(0.5, 0).setResolution(crisp());
    const by = Math.min(height - 12 - 44, body.y + body.height + 20);
    const ok = this.add.rectangle(width / 2 - 70, by, 140, 44, GREEN).setOrigin(0).setStrokeStyle(2, 0xffffff, 0.4);
    const okText = this.add.text(width / 2, by + 22, t.savedNoteButton, { fontFamily: 'system-ui, sans-serif', fontStyle: 'bold', fontSize: '16px', color: '#ffffff' }).setOrigin(0.5).setResolution(crisp());
    box.add([title, body, ok, okText]);
    return box;
  }

  private layout(): void {
    // U-KIT: the sky is redrawn to the new size.
    const size = view(this);
    const { width, height } = size;
    // The picture is rebuilt to fit the screen; the words sit in its clear sky, left of the Tower.
    this.backdrop?.destroy();
    this.hero?.destroy();
    this.backdrop = artAlive() ? addTitleAlive(this, width, height, reducedMotion(), !this.settled) : addTitleBackdrop(this, width, height, reducedMotion());
    this.settled = true;
    this.hero = null;
    if (hasLook()) {
      const t = currentTraining();
      const spot = this.backdrop.hero;
      this.hero = makeStandingCharacter(this, spot.x, spot.y, spot.r, t.belt, t.stripesThisBelt, loadLook()).container.setDepth(-10);
    }
    const cx = this.backdrop.words.x;
    const cy = this.backdrop.words.y;
    const titleSize = Math.round(Math.min(width * 0.085, height * 0.17));

    this.title.setFontSize(titleSize).setPosition(cx, cy - titleSize * 0.4);
    this.belt
      .setSize(Math.min(width * 0.4, titleSize * 6), Math.max(6, titleSize * 0.14))
      .setPosition(cx, cy + titleSize * 0.35);
    this.belt.setOrigin(0.5);
    this.subtitle
      .setFontSize(Math.max(14, Math.round(titleSize * 0.3)))
      .setPosition(cx, cy + titleSize * 0.85);
    this.prompt
      .setFontSize(Math.max(16, Math.round(titleSize * 0.32)))
      .setPosition(cx, cy + titleSize * 1.6);
  }
}
