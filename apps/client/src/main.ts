import Phaser from 'phaser';
import { CreateScene } from './scenes/CreateScene';
import { SetupScene } from './scenes/SetupScene';
import { DojoScene } from './scenes/DojoScene';
import { GameScene } from './scenes/GameScene';
import { HomeScene } from './scenes/HomeScene';
import { InsideScene } from './scenes/InsideScene';
import { OutsideScene } from './scenes/OutsideScene';
import { StreetSmartsScene } from './scenes/StreetSmartsScene';
import { TitleScene } from './scenes/TitleScene';
import { TownScene } from './scenes/TownScene';
import { StreetHouseScene } from './scenes/StreetHouseScene';
import { App } from '@capacitor/app';
import { Capacitor } from '@capacitor/core';
import { ScreenOrientation } from '@capacitor/screen-orientation';
import { music } from './audio/Music';
import { sfx } from './audio/Sfx';
import { DEVICE_DPR, DPR, hiDpi, setScreenSize } from './ui/theme';
import { BETA, finishPendingWipe, testFlags } from './game/beta';
import { setSharpArt } from './art/art';
import { WipeScene } from './fx/wipe';
import { currentTraining, seedLoadout } from './game/student';
import { loadSave } from './game/save';
import { startTracking, track, trackScene } from './game/track';

declare const __BUILD_TIME__: string;
import { installKitText } from './ui/kit';

// B-SAFE: a grown-up's wipe finishes here, before anything reads the save.
finishPendingWipe();
// SHARP TEST (Jay, Dec 3): ?sharp=1 loads the sharp copies of the art (never in beta builds).
setSharpArt(testFlags().get('sharp') === '1');
seedLoadout();

// Beta tracking (Dec 14): the game's own anonymous play notes (docs/beta-tracking.md). On in every built
// game in a browser (the live link and preview links); off while developing and inside the phone apps,
// where there is no server. ?trackdebug=1 (never in a beta build) prints each note in the console.
const trackSend = !import.meta.env.DEV && !Capacitor.isNativePlatform();
const trackDebug = testFlags().get('trackdebug') === '1';
if (trackSend || trackDebug) {
  startTracking({
    send: trackSend,
    debug: trackDebug,
    build: __BUILD_TIME__,
    // Only the belt number, the difficulty and the level: never the name.
    info: () => {
      const save = loadSave();
      return { tier: currentTraining().belt.tier, diff: save.difficulty ?? 'unset', level: save.level, runs: save.runsPlayed, beta: BETA };
    },
  });
}

// Dec 20 (Jay: "Add it"): the save lives in the browser, and a browser may clear it by itself (an iPhone after about
// a week away, any phone when it runs low on space). This asks the browser to keep it. Only a request: the browser
// may say no, and it never waits or stops the game. Firefox would show the player a permission question, so it is
// not asked there. One note says what the browser answered, so the report shows whose save is protected.
void (async () => {
  try {
    if (Capacitor.isNativePlatform() || !navigator.storage?.persist || /firefox|fxios/i.test(navigator.userAgent)) return;
    const kept = (await navigator.storage.persisted()) || (await navigator.storage.persist());
    track('storage', { kept });
  } catch {
    // An old browser: nothing to ask.
  }
})();

/** The game area's size in screen points (the #game box fills the safe area). */
function screenSize(): { width: number; height: number } {
  const el = document.getElementById('game');
  return { width: el?.clientWidth || window.innerWidth, height: el?.clientHeight || window.innerHeight };
}

setScreenSize(screenSize().width, screenSize().height);

// U-KIT: one look for all words; wait (at most 2 s) for the bundled fonts so no menu draws in a stand-in font.
installKitText();
await Promise.race([
  Promise.all([document.fonts.load("20px 'Lilita One'"), document.fonts.load("14px 'Nunito'"), document.fonts.load("bold 14px 'Nunito'")]).catch(() => undefined),
  new Promise((done) => setTimeout(done, 2000)),
]);

const game = new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  backgroundColor: '#14121c',
  scale: {
    // Fill the safe area of the screen, whatever the phone's size, at full ("retina")
    // sharpness: the canvas has DPR real pixels per screen point and is shown at
    // 1/DPR size. Layout code works in screen points via view() (K24c).
    // Nov 17: on a computer or tablet the layout points are larger than CSS pixels (UI_SCALE), but the
    // canvas always has one real pixel per device pixel, so it stays sharp.
    mode: Phaser.Scale.NONE,
    width: screenSize().width * DEVICE_DPR,
    height: screenSize().height * DEVICE_DPR,
    zoom: 1 / DEVICE_DPR,
  },
  // Touch first. The mouse also works so previews can be clicked on a computer;
  // Phaser blocks the browser's copy-of-a-tap mouse events, so a phone tap counts once.
  input: {
    mouse: true,
    touch: true,
  },
  scene: [TitleScene, SetupScene, CreateScene, DojoScene, HomeScene, GameScene, StreetSmartsScene, InsideScene, OutsideScene, TownScene, StreetHouseScene, WipeScene],
});

// Nov 17 (desktop): a right click never opens the browser's menu over the game.
game.events.once(Phaser.Core.Events.READY, () => game.input.mouse?.disableContextMenu());

// VISUAL POLISH (Dec 3): the iris wipe sits on top of every screen (fx/wipe.ts). It never takes taps.
game.events.once(Phaser.Core.Events.READY, () => game.scene.start('Wipe'));

// Music (M7-P8): each screen that opens picks its track from content/settings/audio.json.
game.events.once(Phaser.Core.Events.READY, () => {
  // (The iris wipe is not a screen: it must not change the music.)
  for (const s of game.scene.scenes) if (s.scene.key !== 'Wipe') s.events.on(Phaser.Scenes.Events.CREATE, () => music.setScene(s.scene.key));
});

// Beta tracking: every screen that opens is noted, from here, so no screen needs its own line.
game.events.once(Phaser.Core.Events.READY, () => {
  for (const s of game.scene.scenes) if (s.scene.key !== 'Wipe') s.events.on(Phaser.Scenes.Events.CREATE, () => trackScene(s.scene.key));
  for (const s of game.scene.getScenes(true)) if (s.scene.key !== 'Wipe') trackScene(s.scene.key);
});

// Keep the canvas matched to the screen when the phone turns or the window changes.
const fit = () => {
  const { width, height } = screenSize();
  // A new layout scale re-zooms every screen-space camera (the ones hiDpi set to the old scale) before the
  // scenes lay themselves out again. World cameras (the fight's) set their own zoom in their layout.
  const oldDpr = DPR;
  if (setScreenSize(width, height)) {
    for (const s of game.scene.getScenes(true)) for (const cam of s.cameras.cameras) if (Math.abs(cam.zoom - oldDpr) < 1e-6) hiDpi(cam);
  }
  game.scale.resize(Math.round(width * DEVICE_DPR), Math.round(height * DEVICE_DPR));
};
window.addEventListener('resize', fit);
window.addEventListener('orientationchange', fit);

// Pause when the app goes to the background (or a call comes in), and resume cleanly.
// The game loop, music and sound effects all stop (music and effects share one audio context).
let away = false;
const setAway = (now: boolean): void => {
  if (now === away) return;
  away = now;
  if (away) game.loop.sleep();
  else game.loop.wake();
  const ctx = sfx.context();
  if (ctx) void (away ? ctx.suspend() : ctx.resume());
};
document.addEventListener('visibilitychange', () => setAway(document.hidden));
// Nov 26 (phone check): after a phone call an iPhone leaves the sound "interrupted", and a page may only
// restart it from a touch. So the first touch after coming back wakes the music and effects again.
const wakeSound = (): void => {
  const ctx = sfx.context();
  if (ctx && !away && ctx.state !== 'running') void ctx.resume().catch(() => {});
};
window.addEventListener('pointerdown', wakeSound, { capture: true });
window.addEventListener('keydown', wakeSound, { capture: true });

// B-WRAP: inside the phone app, also follow the app's own background/foreground events,
// and lock the screen sideways.
if (Capacitor.isNativePlatform()) {
  void App.addListener('appStateChange', ({ isActive }) => setAway(!isActive));
  void ScreenOrientation.lock({ orientation: 'landscape' }).catch(() => {});
}

// B-WEB: in the browser game (not the phone apps, not while developing), keep a copy of the files already
// loaded so the game still opens and plays on a weak or dropped connection (assets/sw.js).
if (!import.meta.env.DEV && !Capacitor.isNativePlatform() && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => void navigator.serviceWorker.register('sw.js').catch(() => {}));
}

// Developer builds only (never in the published game): lets automated checks reach the game.
if (import.meta.env.DEV) (window as unknown as { game: Phaser.Game }).game = game;
