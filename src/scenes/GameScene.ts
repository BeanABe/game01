// Author: Vu Le Minh
// Runs the World and draws it. Rules belong in logic/, not here.
import * as Phaser from 'phaser';
import { isMuted, sfx, toggleMute, unlockAudio } from '../audio/sfx';
import { TEXT } from '../config/text';
import { YARD, type Difficulty } from '../config/tuning';
import { EnemyView } from '../entities/EnemyView';
import { depthOf, toScreen } from '../entities/iso';
import { KidView } from '../entities/KidView';
import { button, COLOR, label, panel } from '../entities/look';
import { YardView } from '../entities/YardView';
import { Controls } from '../input/Controls';
import type { GameEvent, KidId, Vec } from '../logic/types';
import { World } from '../logic/world';

const HUD = 800;

export class GameScene extends Phaser.Scene {
  world!: World;
  private yard!: YardView;
  private controls!: Controls;
  private kids!: Record<KidId, KidView>;
  private enemies = new Map<number, EnemyView>();
  private shots = new Map<number, Phaser.GameObjects.Image>();
  private pickups = new Map<number, Phaser.GameObjects.Image>();
  private sprinkler: Phaser.GameObjects.Image | null = null;
  private gateHearts: Phaser.GameObjects.Image[] = [];
  private kidHearts: Phaser.GameObjects.Image[] = [];
  private coinText!: Phaser.GameObjects.Text;
  private waveText!: Phaser.GameObjects.Text;
  private leftText!: Phaser.GameObjects.Text;
  private pauseBox: Phaser.GameObjects.Container | null = null;

  constructor() { super('game'); }

  create(data: { hero: KidId; difficulty: Difficulty }) {
    this.enemies.clear();
    this.shots.clear();
    this.pickups.clear();
    this.sprinkler = this.pauseBox = null;
    this.gateHearts = [];
    this.kidHearts = [];

    this.world = new World(data.difficulty, data.hero);
    this.yard = new YardView(this);
    this.controls = new Controls(this, !this.world.mode.autoFire);
    this.kids = {
      bean: new KidView(this, this.world.kids.bean, data.hero === 'bean'),
      be: new KidView(this, this.world.kids.be, data.hero === 'be'),
    };
    this.hud();
    this.announceWave();
    this.help();

    const pause = () => this.pauseGame();
    this.game.events.on(Phaser.Core.Events.BLUR, pause);
    this.game.events.on(Phaser.Core.Events.HIDDEN, pause);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.game.events.off(Phaser.Core.Events.BLUR, pause);
      this.game.events.off(Phaser.Core.Events.HIDDEN, pause);
    });
    this.input.on('pointerdown', unlockAudio);
    this.input.keyboard?.on('keydown', unlockAudio);
    this.input.keyboard?.on('keydown-ESC', () => (this.pauseBox ? this.resumeGame() : this.pauseGame()));
  }

  update(_time: number, delta: number) {
    if (this.pauseBox) return;
    const speed = import.meta.env.DEV ? ((window as unknown as { phd: { speed: number } }).phd?.speed ?? 1) : 1;
    let left = Math.min(delta / 1000, 0.1) * speed; // a long hiccup slows the game instead of skipping ahead
    const dt = left;
    const input = this.controls.read(this.world.kids[this.world.hero].pos);
    while (left > 0) {
      const step = Math.min(left, 1 / 60);
      this.world.step(step, { [this.world.hero]: input });
      left -= step;
    }
    for (const e of this.world.takeEvents()) this.react(e);
    this.draw(dt);
  }

  // Called by the overlay scenes.
  continueGame(action: 'next' | 'retry') {
    if (action === 'next') this.world.nextWave();
    else this.world.retryWave();
    this.controls.reset();
    this.yard.setHealth(this.world.gate.hearts / this.world.gate.max);
    this.announceWave();
  }

  // ---- drawing ----------------------------------------------------------

  private draw(dt: number) {
    const w = this.world;
    this.kids.bean.update(w.kids.bean, dt);
    this.kids.be.update(w.kids.be, dt);

    for (const e of w.enemies) {
      let view = this.enemies.get(e.id);
      if (!view) this.enemies.set(e.id, (view = new EnemyView(this, e.kind)));
      view.update(e, dt);
    }
    prune(this.enemies, w.enemies);

    for (const s of w.shots) {
      let img = this.shots.get(s.id);
      if (!img) this.shots.set(s.id, (img = this.add.image(0, 0, 'drop').setScale(0.7 + w.levels.blaster * 0.2)));
      const p = toScreen(s.pos);
      img.setPosition(p.x, p.y - 32).setDepth(depthOf(s.pos) + 2);
    }
    prune(this.shots, w.shots);

    for (const c of w.pickups) {
      let img = this.pickups.get(c.id);
      if (!img) this.pickups.set(c.id, (img = this.add.image(0, 0, c.kind).setScale(c.kind === 'coin' ? 0.36 : 0.4)));
      // Treats fly in an arc from where the enemy popped.
      const t = Math.min(1, c.age / 0.4);
      const [a, b] = [toScreen(c.from), toScreen(c.pos)];
      const lift = t < 1 ? Math.sin(t * Math.PI) * 60 : 4 + Math.sin(c.age * 4) * 4;
      img.setPosition(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t - 14 - lift).setDepth(depthOf(c.pos));
    }
    prune(this.pickups, w.pickups);

    this.drawHud();
  }

  private hud() {
    const bar = (x: number, y: number, width: number) => panel(this, x, y, width, 52, COLOR.cream, 20).setDepth(HUD).setAlpha(0.92);
    const w = this.world;
    bar(150, 38, 270);
    this.add.image(46, 38, w.hero).setScale(0.52).setCrop(0, 0, 119, 76).setOrigin(0.5, 0.19).setDepth(HUD + 1);
    for (let i = 0; i < w.mode.kidHearts; i++) this.kidHearts.push(this.add.image(92 + i * 33, 38, 'heart').setScale(0.8).setDepth(HUD + 1));

    bar(1010, 38, 130);
    this.add.image(974, 38, 'coin').setScale(0.4).setDepth(HUD + 1);
    this.coinText = label(this, 1026, 38, '0', 28).setDepth(HUD + 1);

    bar(790, 38, 290); // clear of the roof
    this.waveText = label(this, 748, 38, '', 26).setDepth(HUD + 1);
    this.add.image(866, 37, 'dog').setScale(0.3).setDepth(HUD + 1);
    this.leftText = label(this, 908, 38, '', 26).setDepth(HUD + 1);

    const mute = label(this, 0, 0, '', 26);
    const showMute = () => mute.setText(isMuted() ? '\u266a\u0338' : '\u266a').setAlpha(isMuted() ? 0.4 : 1);
    showMute();
    button(this, 1156, 38, 64, 52, COLOR.cream, [mute], () => { toggleMute(); showMute(); sfx.tap(); }).setDepth(HUD);
    const bars = this.add.graphics().fillStyle(COLOR.outline).fillRoundedRect(-11, -12, 8, 24, 3).fillRoundedRect(3, -12, 8, 24, 3);
    button(this, 1232, 38, 64, 52, COLOR.cream, [bars], () => this.pauseGame()).setDepth(HUD);
  }

  private drawHud() {
    const w = this.world;
    this.coinText.setText(String(w.coins));
    this.waveText.setText(TEXT.wave(w.wave + 1, w.waveCount));
    this.leftText.setText(String(w.remaining));
    const hero = w.kids[w.hero];
    this.kidHearts.forEach((h, i) => h.setTexture(i < hero.hearts ? 'heart' : 'heart-empty'));

    // Gate hearts float right above the gate, where the child is looking.
    const at = this.yard.gateScreen();
    while (this.gateHearts.length < w.gate.max) this.gateHearts.push(this.add.image(0, 0, 'heart').setScale(0.6).setDepth(HUD - 1));
    this.gateHearts.forEach((h, i) => {
      const x = at.x - 20 + (i - (w.gate.max - 1) / 2) * 25;
      h.setPosition(x, at.y - 84).setTexture(i < w.gate.hearts ? 'heart' : 'heart-empty');
    });
  }

  // ---- reactions --------------------------------------------------------

  private react(e: GameEvent) {
    switch (e.type) {
      case 'shoot': sfx.shoot(); break;
      case 'hit':
        sfx.hit();
        this.enemies.get(e.enemy)?.hit();
        this.splash(e.pos);
        break;
      case 'pop': sfx.pop(); this.puff(e.pos); break;
      case 'gateHit': sfx.gate(); this.yard.shakeGate(this.world.gate.hearts / this.world.gate.max); this.cameras.main.shake(120, 0.004); break;
      case 'sprinkle': this.spray(); break;
      case 'coin': sfx.coin(); break;
      case 'milk': sfx.milk(); break;
      case 'jump': sfx.jump(); break;
      case 'steal': sfx.steal(); break;
      case 'bump': sfx.bump(); break;
      case 'heal': this.floatUp(this.world.kids[e.kid].pos, 'heart'); break;
      case 'upgrade': this.showUpgrade(e.id); break;
      case 'cleared': sfx.clear(); this.scene.launch('break'); this.scene.bringToTop('break'); break;
      case 'timeout': sfx.timeout(); this.scene.launch('result', { won: false }); this.scene.bringToTop('result'); break;
      case 'won': sfx.win(); this.scene.launch('result', { won: true }); this.scene.bringToTop('result'); break;
    }
  }

  /** Overlays apply upgrades while the world is paused, so draw them right away. */
  showUpgrade(id: string) {
    sfx.upgrade();
    if (id !== 'sprinkler' || this.sprinkler) return;
    const p = toScreen(YARD.sprinkler);
    this.add.image(p.x, p.y, 'shadow').setScale(0.9).setDepth(20);
    this.sprinkler = this.add.image(p.x, p.y + 6, 'sprinkler').setOrigin(0.5, 1).setScale(0.45).setDepth(depthOf(YARD.sprinkler));
  }

  private burst(texture: string, x: number, y: number, count: number, reach: number, size: number, time: number) {
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + Math.random() * 0.5;
      const d = reach * (0.6 + Math.random() * 0.4);
      const img = this.add.image(x, y, texture).setScale(size * (0.7 + Math.random() * 0.5)).setDepth(600);
      this.tweens.add({
        targets: img, x: x + Math.cos(a) * d, y: y + Math.sin(a) * d * 0.7, alpha: 0, scale: size * 0.4,
        duration: time * (0.8 + Math.random() * 0.4), ease: 'Quad.out', onComplete: () => img.destroy(),
      });
    }
  }

  private splash(at: Vec) {
    const p = toScreen(at);
    this.burst('drop', p.x, p.y - 32, 6, 34, 0.5, 300);
  }

  private puff(at: Vec) {
    const p = toScreen(at);
    this.burst('cloud', p.x, p.y - 30, 9, 46, 0.9, 650);
    this.burst('star', p.x, p.y - 34, 5, 80, 0.6, 750);
  }

  private spray() {
    sfx.spray();
    const p = toScreen(YARD.sprinkler);
    this.burst('drop', p.x, p.y - 66, 16, 170, 0.7, 500);
  }

  private floatUp(at: Vec, texture: string) {
    const p = toScreen(at);
    const img = this.add.image(p.x, p.y - 100, texture).setDepth(700);
    this.tweens.add({ targets: img, y: p.y - 150, alpha: 0, duration: 900, onComplete: () => img.destroy() });
  }

  // ---- messages ---------------------------------------------------------

  private announceWave() {
    const w = this.world;
    const box = this.add.container(640, 250, [
      panel(this, 0, 0, 480, 140),
      label(this, 0, -26, TEXT.wave(w.wave + 1, w.waveCount), 44, '#356953'),
      label(this, 0, 28, TEXT.waveNames[w.wave] ?? '', 30),
    ]).setDepth(HUD + 20).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 300, ease: 'Back.out' });
    this.tweens.add({ targets: box, scale: 0, delay: 1700, duration: 200, onComplete: () => box.destroy() });
  }

  private help() {
    const touch = this.sys.game.device.input.touch && window.matchMedia('(pointer: coarse)').matches;
    const lines = [label(this, touch ? 320 : 640, touch ? 640 : 660, touch ? TEXT.moveHelpTouch : TEXT.moveHelpKeys, 28)];
    if (!this.world.mode.autoFire) lines.push(label(this, touch ? 960 : 640, touch ? 640 : 694, touch ? TEXT.shootHelpTouch : TEXT.shootHelpKeys, 28));
    for (const l of lines) {
      l.setStroke('#ffffff', 8).setDepth(HUD + 10);
      this.tweens.add({ targets: l, alpha: 0, delay: 7000, duration: 600, onComplete: () => l.destroy() });
    }
  }

  private pauseGame() {
    if (this.pauseBox || this.world.phase !== 'playing') return;
    this.controls.reset();
    this.tweens.pauseAll();
    const shade = this.add.rectangle(0, 0, 1280, 720, 0x2d3b2a, 0.45).setInteractive();
    const home = button(this, 0, 118, 240, 72, COLOR.cream, [label(this, 0, 0, TEXT.home, 30)], () => this.scene.start('title'));
    const play = button(this, 0, 16, 300, 90, 0xcdeaa8, [label(this, 0, 0, TEXT.resume, 36)], () => this.resumeGame());
    this.pauseBox = this.add.container(640, 360, [
      shade, panel(this, 0, 20, 460, 330), label(this, 0, -90, TEXT.paused, 48, '#356953'), play, home,
    ]).setDepth(HUD + 50);
  }

  private resumeGame() {
    this.pauseBox?.destroy();
    this.pauseBox = null;
    this.controls.reset();
    this.tweens.resumeAll();
  }
}

/** Remove pictures whose object has left the world. */
function prune(views: Map<number, { destroy(): void }>, alive: { id: number }[]) {
  if (views.size === alive.length) return;
  const ids = new Set(alive.map((a) => a.id));
  for (const [id, view] of views) if (!ids.has(id)) { view.destroy(); views.delete(id); }
}
