// Author: Vu Le Minh
// Runs the World and draws it. Rules belong in logic/, not here.
import * as Phaser from 'phaser';
import { isOff, toggle, unlockAudio, type Channel } from '../audio/engine';
import { pauseMusic, playSong } from '../audio/music';
import { sfx } from '../audio/sfx';
import { say, type ParentLine } from '../audio/voice';
import { PARENT_ART } from '../config/parents';
import { TEXT } from '../config/text';
import {
  BONUS, COST, DECOR, FORMS, GUARDIAN, SPECIAL, WEAPON_IDS, type BonusKind, type BossKind, type BuildingId, type DecorId, type FormId, type ParentId, type SpotId, type UpgradeId, type VisitorKind, type WeaponId,
} from '../config/tuning';
import { BuildingsView } from '../entities/BuildingsView';
import { beam, gong, isForm, sendOff, SPARKS, sweep, trail } from '../entities/effects';
import { EnemyView, LOOK } from '../entities/EnemyView';
import { GuardianView } from '../entities/GuardianView';
import { depthOf, toScreen, toTile } from '../entities/iso';
import { KidView } from '../entities/KidView';
import { button, COLOR, label, panel } from '../entities/look';
import { addWeather, THEMES } from '../entities/themes';
import { ZoneView } from '../entities/ZoneView';
import { YardView } from '../entities/YardView';
import { Controls } from '../input/Controls';
import type { GameEvent, ItemKind, KidId, Shot, ShotLook, Vec } from '../logic/types';
import { World } from '../logic/world';
import { countVisitor, decorShown, keepStars } from '../save';
import type { GameSetup } from './TitleScene';

const HUD = 800;
const SLOT = 72;
const SHOT_LOOK: Record<ShotLook, [string, number]> = {
  blaster: ['drop', 0.8], tomato: ['tomato', 0.2], bow: ['arrow', 0.8], marble: ['marble-ball', 0.75], bubble: ['bubble-ball', 0.7],
  arrow: ['arrow', 0.8], giant: ['arrow', 1.7], smoke: ['smoke', 0.7], bat: ['star', 0.5], radish: ['star', 0.5],
  shuttle: ['shuttlecock', 0.95], fire: ['fireball', 0.95], ice: ['snowflake', 1.2], sword: ['petal', 0.6], laser: ['glint', 0.7], pan: ['star', 0.6],
};
const SPLASH: Partial<Record<ShotLook, string>> = { tomato: 'juice', bubble: 'bubble-ball', smoke: 'cloud', bat: 'star', radish: 'star', bow: 'star', arrow: 'star', giant: 'star', marble: 'star', ...SPARKS };
const ITEM_SCALE: Record<Exclude<ItemKind, 'weapon'>, number> = { coin: 0.38, milk: 0.42, energy: 0.44, wand: 0.5, gift: 0.46 };
const MARBLES = [0xff6b6b, 0x5bb8ec, 0x7ed957, 0xf5c542];
const SPECIAL_AT = { x: 1204, y: 628, r: 50 };
const PARENT_AT: Record<ParentId, { x: number; key: string; face: FormId }> = { dad: { x: 950, key: 'Q', face: 'shuttle' }, mom: { x: 1054, key: 'R', face: 'pan' } };
const PARENT_R = 42;

interface Slot { box: Phaser.GameObjects.Container; back: Phaser.GameObjects.Graphics; icon: Phaser.GameObjects.Image; stars: Phaser.GameObjects.Image[]; fresh: Phaser.GameObjects.Text; state: string }

export class GameScene extends Phaser.Scene {
  world!: World;
  setup!: GameSetup;
  private yard!: YardView;
  private buildings!: BuildingsView;
  private controls!: Controls;
  private kids!: Record<KidId, KidView>;
  private enemies = new Map<number, EnemyView>();
  private shots = new Map<number, Phaser.GameObjects.Image>();
  private shotStart = new Map<number, { from: Vec; age: number }>();
  private rings = new Map<number, Phaser.GameObjects.Image>();
  private zones = new Map<number, ZoneView>();
  private bossBar!: Phaser.GameObjects.Container;
  private bossFill!: Phaser.GameObjects.Graphics;
  private bossName!: Phaser.GameObjects.Text;
  private untried = new Set<WeaponId>();
  private pickups = new Map<number, Phaser.GameObjects.Container>();
  private kidHearts: Phaser.GameObjects.Image[] = [];
  private fenceHearts: Phaser.GameObjects.Image[] = [];
  private fencePanel!: Phaser.GameObjects.Graphics;
  private slots = new Map<WeaponId, Slot>();
  private coinText!: Phaser.GameObjects.Text;
  private waveText!: Phaser.GameObjects.Text;
  private leftText!: Phaser.GameObjects.Text;
  private shopButton!: Phaser.GameObjects.Container;
  private shopArrow!: Phaser.GameObjects.Image;
  private sky!: Phaser.GameObjects.Rectangle;
  private pauseBox: Phaser.GameObjects.Container | null = null;
  private shopOpen = false;
  /** What the last stars opened, ready to show. */
  unlocked = '';
  private specialTapped = false;
  private specialBox!: Phaser.GameObjects.Container;
  private specialRing!: Phaser.GameObjects.Graphics;
  private specialHint!: Phaser.GameObjects.Text;
  private parentTapped: ParentId | undefined;
  private parentRings = {} as Record<ParentId, Phaser.GameObjects.Graphics>;
  private parentBoxes = {} as Record<ParentId, Phaser.GameObjects.Container>;
  private parentHint!: Phaser.GameObjects.Text;
  private guardian: GuardianView | null = null;
  private lastLine: ParentLine | null = null;
  touch = false;
  /** Set while the player carries helpers around; the world stands still. */
  private moving: { box: Phaser.GameObjects.Container; held: SpotId | null; fromShop: boolean } | null = null;
  private nextShout = 0; // battle cries keep a little distance

  constructor() { super('game'); }

  create(setup: GameSetup) {
    this.setup = setup;
    for (const m of [this.enemies, this.shots, this.shotStart, this.rings, this.zones, this.untried, this.pickups, this.slots]) m.clear();
    this.kidHearts = [];
    this.fenceHearts = [];
    this.pauseBox = null;
    this.shopOpen = false;
    this.unlocked = '';
    this.specialTapped = false;
    this.parentTapped = undefined;
    this.guardian = null;
    this.moving = null;
    this.nextShout = 0;
    this.touch = this.sys.game.device.input.touch && window.matchMedia('(pointer: coarse)').matches;

    this.world = new World(setup.difficulty, setup.hero, Math.random, { place: setup.place, outfits: setup.outfits });
    this.yard = new YardView(this, setup.place, (Object.keys(DECOR) as DecorId[]).filter(decorShown));
    addWeather(this, setup.place);
    this.buildings = new BuildingsView(this, this.world);
    this.controls = new Controls(this, !this.world.mode.autoFire);
    this.kids = {
      bean: new KidView(this, setup.outfits.bean, setup.hero === 'bean'),
      be: new KidView(this, setup.outfits.be, setup.hero === 'be'),
    };
    this.sky = this.add.rectangle(640, 360, 1280, 720, 0xffffff, 0).setDepth(700).setBlendMode(Phaser.BlendModes.MULTIPLY);
    this.hud();
    this.weaponBar();
    this.specialButton();
    this.parentButtons();
    this.announceWave();
    this.help();
    playSong(setup.place);
    pauseMusic(false);
    say(setup.hero, 'start', { delay: 0.5, urgent: true });

    const pause = () => this.pauseGame();
    this.game.events.on(Phaser.Core.Events.BLUR, pause);
    this.game.events.on(Phaser.Core.Events.HIDDEN, pause);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      pauseMusic(false);
      this.game.events.off(Phaser.Core.Events.BLUR, pause);
      this.game.events.off(Phaser.Core.Events.HIDDEN, pause);
    });
    this.input.on('pointerdown', unlockAudio);
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => { if (this.moving) this.moving.held = this.buildings.at(p.worldX, p.worldY); });
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => { if (this.moving?.held && p.isDown) this.world.moveHelper(this.moving.held, toTile(p.worldX, p.worldY)); });
    this.input.on('pointerup', () => { if (this.moving) this.moving.held = null; });
    this.input.keyboard?.on('keydown', (e: KeyboardEvent) => {
      unlockAudio();
      if (!e.repeat && this.moving && ['Space', 'KeyM'].includes(e.code)) { this.stopMoving(); return; }
      if (!e.repeat && e.code === 'Space') this.openShop();
      if (!e.repeat && e.code === 'KeyM') this.arrange(false);
      const id = WEAPON_IDS[Number(e.key) - 1];
      if (id && !this.pauseBox && !this.shopOpen && !this.moving) this.pickWeapon(id);
    });
    this.input.keyboard?.on('keydown-ESC', () => (this.pauseBox ? this.resumeGame() : this.pauseGame()));
  }

  update(_time: number, delta: number) {
    if (this.moving) {
      this.buildings.update();
      this.buildings.arrange(true, this.moving.held);
    }
    if (this.pauseBox || this.shopOpen || this.moving) return;
    const speed = import.meta.env.DEV ? ((window as unknown as { phd: { speed: number } }).phd?.speed ?? 1) : 1;
    let left = Math.min(delta / 1000, 0.1) * speed; // a long hiccup slows the game instead of skipping ahead
    const dt = left;
    const input = this.controls.read(this.world.kids[this.world.hero].pos);
    if (this.specialTapped) input.special = true;
    this.specialTapped = false;
    if (this.parentTapped) input.call = this.parentTapped;
    this.parentTapped = undefined;
    while (left > 0) {
      const step = Math.min(left, 1 / 60);
      this.world.step(step, { [this.world.hero]: input });
      left -= step;
    }
    this.draw(dt);
    for (const e of this.world.takeEvents()) this.react(e);
    if (!this.world.guardian && this.guardian) { this.guardian.destroy(); this.guardian = null; } // e.g. a Time Out
  }

  // ---- called by the overlay scenes

  closeShop() {
    this.shopOpen = false;
    this.controls.reset();
    if (this.world.phase === 'cleared') {
      this.world.nextWave();
      this.announceWave();
    }
  }

  /** The world waits while helpers are dragged to better places. */
  arrange(fromShop: boolean) {
    if (fromShop) this.shopOpen = false;
    if (this.moving || this.pauseBox || this.shopOpen || !this.world.hasHelpers || !['playing', 'cleared'].includes(this.world.phase)) return;
    this.controls.reset();
    const words = label(this, 0, -30, TEXT.moveHint, 27);
    const done = button(this, 0, 28, 200, 58, 0xcdeaa8, [label(this, 0, 0, TEXT.done, 28)], () => this.stopMoving());
    const box = this.add.container(640, 640, [panel(this, 0, 0, 620, 140, COLOR.cream), words, done]).setDepth(HUD + 40);
    this.controls.off = true;
    this.moving = { box, held: null, fromShop };
  }

  private stopMoving() {
    if (!this.moving) return;
    const { box, fromShop } = this.moving;
    sfx.tap();
    box.destroy();
    this.moving = null;
    this.controls.off = false;
    this.buildings.arrange(false, null);
    this.controls.reset();
    if (fromShop) this.openShop(true);
  }

  retry() {
    this.world.retryWave();
    this.controls.reset();
    this.announceWave();
  }

  /** The world stands still while the shop is open, so show what was bought right away. */
  afterPurchase() {
    for (const e of this.world.takeEvents()) this.react(e);
    this.drawBuildings();
    this.drawHud();
  }

  // ---- drawing ----------------------------------------------------------

  private draw(dt: number) {
    const w = this.world;
    this.kids.bean.update(w.kids.bean, dt);
    this.kids.be.update(w.kids.be, dt);
    if (w.guardian) (this.guardian ??= new GuardianView(this, w.guardian.form)).update(w.guardian, dt);

    for (const e of w.enemies) {
      let view = this.enemies.get(e.id);
      if (!view) this.enemies.set(e.id, (view = new EnemyView(this, e.kind)));
      view.update(e, dt);
    }
    prune(this.enemies, w.enemies);

    for (const s of w.shots) this.drawShot(s, dt);
    prune(this.shots, w.shots);
    for (const id of this.shotStart.keys()) if (!this.shots.has(id)) this.shotStart.delete(id);

    for (const r of w.rings) {
      let img = this.rings.get(r.id);
      if (!img) this.rings.set(r.id, (img = this.add.image(0, 0, this.setup.place === 'snow' ? 'ring-ice' : 'ring')));
      const p = toScreen(r.pos);
      img.setPosition(p.x, p.y - 34).setScale(0.6 + (1 - r.life / 2) * 0.4).setDepth(depthOf(r.pos) + 2);
    }
    prune(this.rings, w.rings);

    for (const z of w.zones) {
      let view = this.zones.get(z.id);
      if (!view) this.zones.set(z.id, (view = new ZoneView(this, z)));
      view.update(z);
    }
    prune(this.zones, w.zones);

    for (const c of w.pickups) {
      let box = this.pickups.get(c.id);
      if (!box) this.pickups.set(c.id, (box = this.makePickup(c.kind, c.weapon)));
      // Treats fly in an arc from where the visitor popped.
      const t = Math.min(1, c.age / 0.5);
      const [a, b] = [toScreen(c.from), toScreen(c.pos)];
      if (c.falling) { // coin rain
        const f = Math.min(1, c.age / BONUS.coinFall);
        const left = BONUS.coinFall + BONUS.coinStay - c.age;
        box.setPosition(b.x, b.y - 20 - (1 - f * f) * 480).setDepth(f < 1 ? 610 : depthOf(c.pos)).setAlpha(left < 0.8 && Math.sin(left * 30) > 0 ? 0.35 : 1);
        continue;
      }
      const lift = t < 1 ? Math.sin(t * Math.PI) * 70 : 4 + Math.sin(c.age * 4) * 4;
      box.setPosition(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t - 16 - lift).setDepth(depthOf(c.pos));
    }
    prune(this.pickups, w.pickups);

    this.drawBuildings();
    this.drawHud();
  }

  private drawShot(s: Shot, dt: number) {
    const [texture, scale] = SHOT_LOOK[s.look];
    let img = this.shots.get(s.id);
    const p = toScreen(s.pos);
    const at = { x: p.x, y: p.y - 46 };
    if (!img) {
      img = this.add.image(0, 0, texture).setScale(scale);
      if (s.look === 'marble') img.setTint(MARBLES[s.id % MARBLES.length]);
      this.shots.set(s.id, img);
      this.shotStart.set(s.id, { from: this.muzzleOf(s, at), age: 0 });
    }
    const start = this.shotStart.get(s.id)!;
    start.age += dt;
    // Shots leave the weapon itself and glide onto their true line.
    const k = Math.max(0, 1 - start.age / 0.14);
    img.setPosition(at.x + (start.from.x - at.x) * k, at.y + (start.from.y - at.y) * k).setDepth(depthOf(s.pos) + 3);
    const ahead = toScreen({ x: s.pos.x + s.vel.x * 0.01, y: s.pos.y + s.vel.y * 0.01 });
    if (s.look === 'fire' || s.look === 'ice') { if (Math.random() < dt * 45) trail(this, s.look, img); }
    const heading = Math.atan2(ahead.y - p.y, ahead.x - p.x);
    if (s.look === 'fire') img.setRotation(heading);
    else if (s.look === 'shuttle') img.setRotation(heading - Math.PI * 0.75); // cork first
    else if (texture === 'arrow') img.setRotation(Math.atan2(ahead.y - p.y, ahead.x - p.x));
    else img.setRotation(start.age * 9);
  }

  private muzzleOf(s: Shot, fallback: Vec): Vec {
    if (s.look === 'arrow' || s.look === 'giant' || s.look === 'smoke') {
      const p = toScreen(this.world.spots[s.look === 'smoke' ? 'cannon' : 'tower']);
      return { x: p.x, y: p.y - (s.look === 'smoke' ? 62 : 100) };
    }
    if (s.form) return this.guardian?.tip() ?? fallback;
    const { bean, be } = this.world.kids;
    const owner = [bean, be].sort((a, b) => Math.hypot(a.pos.x - s.pos.x, a.pos.y - s.pos.y) - Math.hypot(b.pos.x - s.pos.x, b.pos.y - s.pos.y))[0];
    return owner ? this.kids[owner.id].muzzle(owner) : fallback;
  }

  private makePickup(kind: ItemKind, weapon?: WeaponId) {
    if (kind !== 'weapon') return this.add.container(0, 0, [this.add.image(0, 0, kind).setScale(ITEM_SCALE[kind])]);
    // New weapons shine, so nobody walks past them.
    const glow = this.add.image(0, 0, 'glow').setScale(0.62).setBlendMode(Phaser.BlendModes.ADD);
    const disc = this.add.circle(0, 0, 32, 0xfff3cf, 0.95).setStrokeStyle(4, COLOR.gold);
    this.tweens.add({ targets: disc, scale: 1.12, duration: 400, yoyo: true, repeat: -1 });
    return this.add.container(0, 0, [glow, disc, this.add.image(0, 0, weapon!).setDisplaySize(46, 46)]);
  }

  private drawBuildings() {
    this.buildings.update();
    this.yard.setLevel(this.world.buildings.house);
  }

  // ---- heads-up display -------------------------------------------------

  private hud() {
    const w = this.world;
    const bar = (x: number, y: number, width: number) => panel(this, x, y, width, 50, COLOR.cream, 20).setDepth(HUD).setAlpha(0.94);

    // Top left: the player's hearts, and the fence's hearts right below.
    const most = w.kids[w.hero].maxHearts;
    const heroWidth = 72 + most * 34;
    bar(24 + heroWidth / 2, 36, heroWidth);
    this.add.image(54, 36, this.setup.outfits[w.hero]).setCrop(0, 0, 400, 160).setOrigin(0.5, 0.2).setScale(0.28).setDepth(HUD + 1);
    for (let i = 0; i < most; i++) this.kidHearts.push(this.add.image(100 + i * 34, 37, 'heart').setScale(0.8).setDepth(HUD + 1));
    this.fencePanel = this.add.graphics().setDepth(HUD).setAlpha(0.94);
    this.add.image(54, 96, 'fence-icon').setDepth(HUD + 1);

    bar(830, 36, 270);
    this.waveText = label(this, 790, 36, '', 26).setDepth(HUD + 1);
    const [face, cut, origin] = this.setup.place === 'snow' ? ['penguin', 112, 0.26] as const : ['zombie', 105, 0.22] as const;
    this.add.image(893, 35, face).setCrop(0, 0, 400, cut).setOrigin(0.5, origin).setScale(0.36).setDepth(HUD + 1);
    this.leftText = label(this, 932, 36, '', 26).setDepth(HUD + 1);

    // The boss bar sits beside the roof, where nothing else happens.
    this.bossFill = this.add.graphics();
    this.bossName = label(this, 0, -14, '', 22);
    this.bossBar = this.add.container(862, 104, [panel(this, 0, 0, 334, 66, COLOR.cream, 20), this.bossName, this.bossFill]).setDepth(HUD).setVisible(false);

    const mute = label(this, 0, 0, '', 26);
    const showMute = () => mute.setText(isOff('all') ? '\u266a\u0338' : '\u266a').setAlpha(isOff('all') ? 0.4 : 1);
    showMute();
    button(this, 1168, 36, 58, 50, COLOR.cream, [mute], () => { toggle('all'); showMute(); sfx.tap(); }).setDepth(HUD);
    const bars = this.add.graphics().fillStyle(COLOR.outline).fillRoundedRect(-11, -12, 8, 24, 3).fillRoundedRect(3, -12, 8, 24, 3);
    button(this, 1238, 36, 58, 50, COLOR.cream, [bars], () => this.pauseGame()).setDepth(HUD);

    // Coins are the door to the upgrades.
    this.add.image(1010, 36, 'coin').setScale(0.42).setDepth(HUD + 1);
    this.coinText = label(this, 1064, 36, '0', 30).setStroke('#ffffff', 6).setDepth(HUD + 1);
    this.shopArrow = this.add.image(-68, 0, 'up').setScale(0.85);
    this.shopButton = button(this, 1160, 102, 214, 58, 0xffe08a, [this.shopArrow, label(this, 18, this.touch ? 0 : -7, TEXT.shop, 27), ...(this.touch ? [] : [label(this, 18, 17, TEXT.shopKey, 15)])], () => this.openShop());
    this.shopButton.setDepth(HUD);
  }

  private weaponBar() {
    const x0 = 640 - ((WEAPON_IDS.length - 1) * SLOT) / 2;
    WEAPON_IDS.forEach((id, i) => {
      const back = this.add.graphics();
      const icon = this.add.image(0, -2, id).setDisplaySize(44, 44);
      const stars = [0, 1, 2].map((k) => this.add.image((k - 1) * 14, 24, 'star').setScale(0.34));
      const number = label(this, -22, -21, String(i + 1), 14);
      const fresh = label(this, 0, -46, 'NEW', 17, '#d9622b').setStroke('#ffffff', 6).setVisible(false);
      const box = this.add.container(x0 + i * SLOT, 676, [back, icon, ...stars, number, fresh]).setSize(SLOT, 72).setDepth(HUD).setInteractive({ useHandCursor: true });
      box.on('pointerdown', () => this.pickWeapon(id));
      this.slots.set(id, { box, back, icon, stars, fresh, state: '' });
    });
  }

  private pickWeapon(id: WeaponId) {
    this.untried.delete(id);
    if (this.world.choose(id)) sfx.tap();
    else sfx.no();
  }

  private specialButton() {
    const { x, y, r } = SPECIAL_AT;
    this.specialRing = this.add.graphics();
    const icon = this.setup.hero === 'bean' ? this.add.image(0, 0, 'water-balloon') : this.add.image(0, 0, 'bubble-ball');
    icon.setDisplaySize(52, (52 * icon.height) / icon.width);
    this.specialBox = this.add.container(x, y, [this.specialRing, icon]).setSize(r * 2 + 16, r * 2 + 16).setDepth(HUD).setInteractive({ useHandCursor: true });
    if (!this.touch) this.specialBox.add(label(this, 34, 34, 'E', 22).setStroke('#ffffff', 6));
    this.specialBox.on('pointerdown', () => { this.specialTapped = true; });
    this.specialHint = label(this, 1262, y - r - 26, '', 23, '#d9622b').setOrigin(1, 0.5).setStroke('#ffffff', 8).setDepth(HUD);
  }

  private drawSpecial() {
    const w = this.world;
    const [me, friend] = w.hero === 'bean' ? [w.kids.bean, w.kids.be] : [w.kids.be, w.kids.bean];
    const ready = me.charge >= 1 && me.rest === 0;
    const near = friend.rest === 0 && Math.hypot(me.pos.x - friend.pos.x, me.pos.y - friend.pos.y) <= SPECIAL.teamDistance;
    const { r } = SPECIAL_AT;
    const g = this.specialRing.clear().fillStyle(COLOR.outline).fillCircle(0, 0, r + 4).fillStyle(ready ? (near ? 0xffb3c9 : 0xffe08a) : COLOR.cream).fillCircle(0, 0, r);
    if (me.charge > 0) g.lineStyle(10, ready ? 0xf28c28 : COLOR.water).beginPath().arc(0, 0, r - 5, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(0.9999, me.charge)).strokePath();
    this.specialBox.setScale(ready ? 1.05 + Math.sin(this.time.now / 160) * 0.05 : 1).setAlpha(ready ? 1 : 0.85);
    this.specialHint.setText(!ready || !w.enemies.length ? '' : near ? TEXT.specials.team : this.touch ? TEXT.specialReadyTouch : TEXT.specialReady);
  }

  /** One meter, two faces: the player decides who comes. */
  private parentButtons() {
    for (const who of ['dad', 'mom'] as const) {
      const { x, key, face } = PARENT_AT[who];
      const ring = this.add.graphics();
      const picture = this.add.image(0, 0, `parent-${face}`);
      const [cx, cy, r] = [PARENT_ART[face].feet[0], 70, 72]; // the head in the picture
      picture.setCrop(cx - r, 0, r * 2, 140).setOrigin(cx / picture.width, cy / picture.height).setScale(0.44);
      const box = this.add.container(x, 640, [ring, picture]).setSize(PARENT_R * 2 + 12, PARENT_R * 2 + 12).setDepth(HUD).setInteractive({ useHandCursor: true });
      if (!this.touch) box.add(label(this, 29, 31, key, 20).setStroke('#ffffff', 6));
      box.on('pointerdown', () => { this.parentTapped = who; });
      this.parentRings[who] = ring;
      this.parentBoxes[who] = box;
    }
    this.parentHint = label(this, 1002, 578, TEXT.callParents, 23, '#c2447a').setStroke('#ffffff', 8).setDepth(HUD);
  }

  private drawParents() {
    const { love, guardian, enemies } = this.world;
    const ready = love >= 1 && !guardian;
    for (const who of ['dad', 'mom'] as const) {
      const here = guardian?.who === who;
      const share = here ? Math.max(0, guardian!.time / GUARDIAN.stay) : love;
      const g = this.parentRings[who].clear().fillStyle(COLOR.outline).fillCircle(0, 0, PARENT_R + 4).fillStyle(ready || here ? 0xffd3e2 : COLOR.cream).fillCircle(0, 0, PARENT_R);
      if (share > 0 && (here || !guardian)) g.lineStyle(9, ready || here ? 0xe8588c : COLOR.pink).beginPath().arc(0, 0, PARENT_R - 4, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(0.9999, share)).strokePath();
      this.parentBoxes[who].setScale(ready ? 1.05 + Math.sin(this.time.now / 160) * 0.05 : 1).setAlpha(ready || here ? 1 : 0.8);
    }
    this.parentHint.setVisible(ready && enemies.length > 0);
  }

  private drawHud() {
    const w = this.world;
    this.coinText.setText(String(w.coins));
    this.waveText.setText(TEXT.wave(w.wave + 1, w.waveCount));
    this.leftText.setText(String(w.remaining));
    const hero = w.kids[w.hero];
    this.kidHearts.forEach((h, i) => h.setTexture(i < hero.hearts ? 'heart' : 'heart-empty'));

    if (this.fenceHearts.length !== w.fence.max) {
      const gap = 24;
      for (let i = this.fenceHearts.length; i < w.fence.max; i++) {
        this.fenceHearts.push(this.add.image(96 + i * gap, 97, 'heart').setScale(0.58).setDepth(HUD + 1));
      }
      const width = 96 + w.fence.max * gap - 24;
      this.fencePanel.clear().fillStyle(COLOR.cream).fillRoundedRect(24, 71, width, 50, 20).lineStyle(4, COLOR.outline).strokeRoundedRect(24, 71, width, 50, 20);
    }
    this.fenceHearts.forEach((h, i) => h.setTexture(i < w.fence.hearts ? 'heart' : 'heart-empty'));

    const canBuy = (Object.keys(COST) as UpgradeId[]).some((id) => w.canUpgrade(id));
    this.shopButton.setAlpha(canBuy ? 1 : 0.75);
    this.shopArrow.setY(canBuy ? Math.sin(this.time.now / 130) * 5 : 0);

    const boss = w.boss;
    this.bossBar.setVisible(!!boss || !!w.bonus);
    if (w.bonus) {
      this.bossName.setText(TEXT.bonus[w.bonus.kind]);
      this.fillBar(w.bonus.time / BONUS.time, COLOR.gold);
    } else if (boss) {
      this.bossName.setText(TEXT.bosses[boss.kind as BossKind]);
      const share = boss.hp / boss.maxHp;
      this.fillBar(share, share > 0.5 ? 0x7ed957 : 0xf28c28);
    }
    this.drawSpecial();
    this.drawParents();

    for (const [id, s] of this.slots) {
      // A new weapon hops in the bar until the player tries it.
      const isNew = this.untried.has(id);
      s.fresh.setVisible(isNew);
      s.box.setY(676 - (isNew ? Math.abs(Math.sin(this.time.now / 220)) * 7 : 0));
      const level = w.arsenal[id];
      const state = `${level}/${w.chosen === id}`;
      if (state === s.state) continue;
      s.state = state;
      const chosen = w.chosen === id;
      s.back.clear().fillStyle(level === undefined ? 0xd9d4c8 : chosen ? 0xffe08a : COLOR.cream, 0.95).fillRoundedRect(-32, -32, 64, 66, 16)
        .lineStyle(chosen ? 5 : 3, chosen ? 0xe08a1e : COLOR.outline).strokeRoundedRect(-32, -32, 64, 66, 16);
      if (level === undefined) s.icon.setTint(0x000000).setAlpha(0.28); // still to be found
      else s.icon.clearTint().setAlpha(1);
      s.stars.forEach((st, i) => st.setVisible(level !== undefined && i < level));
      s.box.setScale(chosen ? 1.1 : 1);
    }
  }

  private fillBar(share: number, color: number) {
    this.bossFill.clear().fillStyle(COLOR.outline).fillRoundedRect(-148, 4, 296, 20, 10)
      .fillStyle(color).fillRoundedRect(-145, 7, Math.max(14, 290 * share), 14, 7);
  }

  // ---- reactions --------------------------------------------------------

  private react(e: GameEvent) {
    switch (e.type) {
      case 'attack':
        this.kids[e.kid].attack();
        sfx.attack(e.weapon);
        this.shout(e.kid);
        break;
      case 'hit': {
        sfx.hit(e.look);
        this.enemies.get(e.enemy)?.hit();
        const p = toScreen(e.pos);
        if (isForm(e.look)) this.burst(SPARKS[e.look], p.x, p.y - 56, e.look === 'laser' ? 4 : 7, 70, 0.7, 480);
        else this.burst(SPLASH[e.look] ?? 'drop', p.x, p.y - 44, 5, 34, 0.45, 300);
        break;
      }
      case 'boom': {
        const p = toScreen(e.pos);
        if (e.look === 'smoke') sfx.boom();
        if (isForm(e.look)) { this.burst(SPARKS[e.look], p.x, p.y - 40, 14, 120, 1, 600); break; }
        this.burst(e.look === 'smoke' ? 'cloud' : 'juice', p.x, p.y - 30, 11, 85, e.look === 'smoke' ? 0.9 : 0.6, 450);
        break;
      }
      case 'pop': {
        sfx.pop(e.kind);
        if (e.kind !== 'balloon') countVisitor(e.kind);
        if (this.world.phase === 'playing') say(Math.random() < 0.5 ? 'bean' : 'be', Math.random() < 0.5 ? 'pop1' : 'pop2', { chance: 0.25, rest: 2 });
        const p = toScreen(e.pos);
        const big = e.kind in TEXT.bosses;
        if (isForm(e.look) && !big) { this.sendOff(e.kind, e.look, p, e.pos); break; }
        this.burst('cloud', p.x, p.y - 40, big ? 22 : 9, big ? 150 : 54, big ? 1.8 : 1, big ? 1100 : 650);
        this.burst('star', p.x, p.y - 44, big ? 16 : 5, big ? 230 : 90, big ? 1.1 : 0.6, big ? 1200 : 750);
        if (big) { sfx.clear(); playSong(this.setup.place); this.cameras.main.shake(300, 0.006); }
        break;
      }
      case 'ram': 
        sfx.gate();
        this.yard.shake(e.pos, e.atGate);
        this.fenceAlarm();
        if (this.world.fence.hearts <= this.world.fence.max / 3) say(this.setup.hero === 'bean' ? 'be' : 'bean', 'fence', { rest: 5 });
        break;
      case 'sprinkle': {
        sfx.spray();
        const p = this.buildings.fire('sprinkler');
        this.burst('drop', p.x, p.y - 8, 16, 170, 0.7, 500);
        break;
      }
      case 'towerShot': this.buildings.fire(e.from); sfx.tower(e.from); break;
      case 'coin': sfx.coin(); break;
      case 'milk': sfx.milk(); say(this.setup.hero, 'milk'); break;
      case 'energy': sfx.milk(); break;
      case 'wand': sfx.upgrade(); break;
      case 'climb': sfx.jump(); break;
      case 'steal': sfx.steal(); break;
      case 'ring': sfx.ring(); break;
      case 'boss': 
        sfx.boss();
        playSong(this.world.wave === this.world.waveCount - 1 ? 'finalBoss' : 'boss');
        say(this.setup.hero, 'boss', { delay: 0.7, urgent: true });
        this.announceBoss(e.kind);
        break;
      case 'guardian': this.guardianShow(e.who); break;
      case 'guardLand': {
        const p = toScreen(e.pos);
        sfx.stomp();
        this.cameras.main.shake(180, 0.004);
        this.burst('cloud', p.x, p.y, 14, 130, 0.8, 550);
        this.burst('heart', p.x, p.y - 100, 8, 120, 0.7, 900);
        const who = this.world.guardian?.who;
        if (who && this.lastLine) {
          this.guardian?.say(TEXT.parentLines[who][this.lastLine]);
          say(who, this.lastLine, { urgent: true, delay: 0.5 });
        }
        break;
      }
      case 'guardAct': this.guardAct(e.form, e.from, e.to); break;
      case 'guardBye':
        this.guardian?.leave(TEXT.parentLines[e.who].bye);
        this.guardian = null;
        say(e.who, 'bye', { delay: 0.2 });
        break;
      case 'special': this.specialShow(e.kid, e.team); break;
      case 'bonus':
        playSong('bonus');
        say('be', e.kind === 'coins' ? 'coins' : 'cheer', { delay: 0.3 });
        this.announceBonus(e.kind);
        break;
      case 'crash': {
        sfx.crash();
        this.cameras.main.shake(220, 0.005);
        const p = toScreen(e.pos);
        this.burst('star', p.x, p.y - 60, 8, 90, 0.7, 600);
        break;
      }
      case 'splat': {
        const p = toScreen(e.pos);
        if (e.look === 'splash') {
          sfx.waterBalloon();
          this.burst('drop', p.x, p.y - 12, 14, 95, 0.9, 500);
          break;
        }
        if (e.look === 'snowball' || e.look === 'icicle') this.burst('snowflake', p.x, p.y - 10, 7, 70, 0.6, 550);
        if (e.look === 'stomp') sfx.stomp(); else sfx.splat();
        this.burst('cloud', p.x, p.y, e.look === 'stomp' ? 16 : 6, e.look === 'stomp' ? 150 : 50, 0.7, 500);
        if (e.look === 'stomp') this.cameras.main.shake(200, 0.005);
        break;
      }
      case 'call': sfx.call(); break;
      case 'bump': sfx.bump(); say(e.kid, 'bump', { rest: 1.5 }); break;
      case 'rest': say(e.kid, 'rest', { urgent: true, delay: 0.5 }); break;
      case 'rise': say(e.kid, 'rise'); break;
      case 'heal': this.floatUp(toScreen(this.world.kids[e.kid].pos), 'heart'); break;
      case 'newWeapon':
        say(this.setup.hero, 'weapon');
        sfx.upgrade(); this.untried.add(e.weapon);
        this.toast(TEXT.newWeapon(TEXT.weapons[e.weapon], WEAPON_IDS.indexOf(e.weapon) + 1), e.weapon);
        break;
      case 'levelUp': this.levelUp(e.what, e.gift); break;
      case 'cleared':
        sfx.clear();
        playSong(this.setup.place);
        say(this.setup.hero, 'clear', { delay: 0.4 });
        this.keep(e.stars);
        this.openShop();
        break;
      case 'timeout': case 'won':
        if (e.type === 'won') {
          sfx.win();
          this.keep(e.stars);
          playSong('title');
          say('bean', 'win', { delay: 0.8, urgent: true });
          say('be', 'win', { delay: 1.9, urgent: true });
        } else sfx.timeout();
        this.scene.launch('result', { won: e.type === 'won' });
        this.scene.bringToTop('result');
        break;
    }
  }

  private keep(stars: number) {
    const { places, decor } = keepStars(this.setup.place, this.world.wave, stars);
    this.unlocked = [...places.map((p) => TEXT.places[p]), ...decor.map((d) => TEXT.decor[d])].map(TEXT.unlocked).join('\n');
  }

  /** A battle cry now and then, not with every shot. */
  private shout(kid: KidId) {
    if (this.time.now < this.nextShout) return;
    this.nextShout = this.time.now + 4000 + Math.random() * 3500;
    say(kid, (['attack1', 'attack2', 'attack3'] as const)[Math.floor(Math.random() * 3)]);
  }

  /** The kid calls, the parent drops in and says something kind, a different line than last time. */
  private guardianShow(who: ParentId) {
    sfx.parent();
    say(this.setup.hero, who, { urgent: true });
    const lines = (['hello1', 'hello2', 'hello3', 'hello4', 'hello5', 'hello6'] as const).filter((l) => l !== this.lastLine);
    const line = lines[Math.floor(Math.random() * lines.length)];
    this.lastLine = line;
    this.guardian?.destroy();
    this.guardian = new GuardianView(this, this.world.guardian!.form);
    this.guardian.update(this.world.guardian!, 0);
  }

  private guardAct(form: FormId, from: Vec, to: Vec) {
    const view = this.guardian;
    if (!view) return;
    view.attack();
    sfx.guard(form);
    const [a, b] = [toScreen(from), toScreen(to)];
    const depth = depthOf(from) + 4;
    if (form === 'sword' || form === 'pan') {
      sweep(this, form, { x: a.x, y: a.y - 78 }, Math.atan2(b.y - a.y, b.x - a.x), depth);
      if (form === 'pan') gong(this, { x: b.x, y: b.y - 40 }, depth);
    } else if (FORMS[form].style === 'beam') {
      const tip = view.tip();
      // From the lamp through the target and on, as far as it reaches.
      const [dx, dy] = [b.x - tip.x, b.y - 40 - tip.y];
      const far = Math.max(1, (FORMS[form].range * 62) / (Math.hypot(dx, dy) || 1));
      beam(this, tip, { x: tip.x + dx * far, y: tip.y + dy * far }, 597);
      this.burst('glint', tip.x, tip.y, 3, 26, 0.6, 200);
    }
  }

  private sendOff(kind: VisitorKind, form: FormId, p: Vec, at: Vec) {
    const picture = this.add.image(p.x, p.y, kind).setOrigin(0.5, 0.97).setScale(LOOK[kind].scale).setDepth(depthOf(at));
    sendOff(this, form, picture, (x, y) => {
      this.burst(SPARKS[form], x, y, 12, 95, 0.9, 700);
      this.burst('cloud', x, y, 6, 45, 0.8, 500);
    });
  }

  private specialShow(kid: KidId, team: boolean) {
    sfx.special();
    if (team || kid === 'be') sfx.bubbles();
    const cast: KidId[] = team ? ['bean', 'be'] : [kid];
    cast.forEach((k, i) => say(k, team ? 'team' : 'special', { urgent: true, delay: i * 0.12 }));
    const strip = this.add.graphics().fillStyle(team ? 0xffb3c9 : kid === 'bean' ? 0x8fd3f7 : 0xfde3ea, 0.95).fillRoundedRect(-270, -48, 540, 96, 24)
      .lineStyle(5, COLOR.outline).strokeRoundedRect(-270, -48, 540, 96, 24);
    const faces = cast.map((k, i) => this.add.image(i ? 200 : -200, 2, this.setup.outfits[k]).setCrop(0, 0, 400, 160).setOrigin(0.5, 0.25).setScale(0.55));
    const box = this.add.container(-300, 200, [strip, ...faces, label(this, team ? 0 : 50, 0, TEXT.specials[team ? 'team' : kid], 38).setStroke('#ffffff', 8)]).setDepth(HUD + 22);
    this.tweens.add({ targets: box, x: 640, duration: 220, ease: 'Back.out' });
    this.tweens.add({ targets: box, x: 1600, delay: 1150, duration: 220, ease: 'Quad.in', onComplete: () => box.destroy() });
  }

  private levelUp(what: WeaponId | BuildingId, gift: boolean) {
    sfx.upgrade();
    const name = what in TEXT.weapons ? TEXT.weapons[what as WeaponId] : TEXT.buildings[what as BuildingId];
    if (gift) this.toast(TEXT.levelUp(name), what);
  }

  /** Fence hearts jump when the fence is bumped, so the eye finds them. */
  private fenceAlarm() {
    const lost = this.fenceHearts[this.world.fence.hearts];
    if (lost) this.tweens.add({ targets: lost, scale: { from: 1.1, to: 0.58 }, duration: 350, ease: 'Quad.out' });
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

  private floatUp(p: Vec, texture: string) {
    const img = this.add.image(p.x, p.y - 120, texture).setDepth(720);
    this.tweens.add({ targets: img, y: p.y - 170, alpha: 0, duration: 900, onComplete: () => img.destroy() });
  }

  // ---- messages ---------------------------------------------------------

  private toast(text: string, icon: string) {
    const box = this.add.container(640, 590, [
      panel(this, 0, 0, 420, 70, 0xfff3cf, 24), this.add.image(-168, 0, icon).setDisplaySize(50, 50), label(this, 24, 0, text, 28),
    ]).setDepth(HUD + 15).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 250, ease: 'Back.out' });
    this.tweens.add({ targets: box, alpha: 0, y: 560, delay: 1900, duration: 300, onComplete: () => box.destroy() });
  }

  /** Wave number plus a parade of who is coming. */
  private announceWave() {
    const w = this.world;
    const { sky, night } = THEMES[this.setup.place];
    const [color, alpha] = sky[w.wave];
    this.yard.setNight(night[w.wave]);
    this.buildings.setNight(night[w.wave]);
    this.sky.setFillStyle(color, this.sky.fillAlpha);
    this.tweens.add({ targets: this.sky, fillAlpha: alpha, duration: 1500 });
    const kinds = [...new Set(w.place.waves[w.wave])];
    const count = kinds.length + 1; // the boss comes last, as a dark shape
    const width = Math.max(420, count * 92 + 60);
    const box = this.add.container(640, 200, [
      panel(this, 0, 0, width, 210),
      label(this, 0, -68, TEXT.wave(w.wave + 1, w.waveCount), 42, '#356953'),
      ...kinds.map((k, i) => {
        const img = this.add.image((i - (count - 1) / 2) * 92, 88, k).setOrigin(0.5, 1);
        return img.setScale(Math.min(84 / img.width, 116 / img.height));
      }),
      this.add.image(((count - 1) / 2) * 92, 88, w.bossKind).setOrigin(0.5, 1).setTintMode(Phaser.TintModes.FILL).setTint(COLOR.outline).setDisplaySize(92, 88),
      label(this, ((count - 1) / 2) * 92, 50, '?', 44, '#ffffff'),
    ]).setDepth(HUD + 20).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 300, ease: 'Back.out' });
    this.tweens.add({ targets: box, scale: 0, delay: 2300, duration: 200, onComplete: () => box.destroy() });
  }

  private announceBoss(kind: BossKind) {
    const box = this.add.container(640, 205, [
      panel(this, 0, 0, 640, 230, 0xfff3cf), this.add.image(-205, 8, kind).setScale(0.44),
      label(this, 100, -66, TEXT.bossComes, 27, '#d9622b'), label(this, 100, -10, TEXT.bosses[kind], 44, '#356953'),
      label(this, 100, 48, TEXT.bossHints[kind], 22).setWordWrapWidth(380),
    ]).setDepth(HUD + 20).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 300, ease: 'Back.out' });
    this.tweens.add({ targets: box, scale: 0, delay: 2700, duration: 200, onComplete: () => box.destroy() });
  }

  private announceBonus(kind: BonusKind) {
    const box = this.add.container(640, 200, [
      panel(this, 0, 0, 560, 150, 0xfff3cf), label(this, 0, -28, TEXT.bonus[kind], 50, '#d9622b'), label(this, 0, 32, TEXT.bonusHints[kind], 27),
    ]).setDepth(HUD + 20).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 300, ease: 'Back.out' });
    this.tweens.add({ targets: box, scale: 0, delay: 1700, duration: 200, onComplete: () => box.destroy() });
  }

  private help() {
    if (!this.touch) return;
    const auto = this.world.mode.autoFire;
    const lines = [label(this, 230, 600, TEXT.moveHelpTouch, 26), ...(auto ? [] : [label(this, 1050, 540, TEXT.shootHelpTouch, 26)])];
    for (const l of lines) {
      l.setStroke('#ffffff', 8).setDepth(HUD + 10);
      this.tweens.add({ targets: l, alpha: 0, delay: 8000, duration: 600, onComplete: () => l.destroy() });
    }
  }

  private openShop(again = false) {
    if (this.shopOpen || this.pauseBox || this.moving || !['playing', 'cleared'].includes(this.world.phase)) return;
    sfx.tap();
    this.shopOpen = true;
    this.controls.reset();
    this.scene.launch('shop', { again });
    this.scene.bringToTop('shop');
  }

  private pauseGame() {
    if (this.pauseBox || this.shopOpen || this.moving || !['playing', 'bonus'].includes(this.world.phase)) return;
    pauseMusic(true);
    this.controls.reset();
    this.tweens.pauseAll();
    const shade = this.add.rectangle(0, 0, 1280, 720, 0x2d3b2a, 0.45).setInteractive();
    const sound = (channel: Channel, x: number, name: string) => {
      const text = label(this, 0, 0, '', 24);
      const show = () => text.setText(`${name}: ${isOff(channel) ? TEXT.off : TEXT.on}`).setAlpha(isOff(channel) ? 0.5 : 1);
      show();
      return button(this, x, 108, 196, 62, 0xffe08a, [text], () => { toggle(channel); show(); sfx.tap(); });
    };
    const home = button(this, 0, 190, 240, 66, COLOR.cream, [label(this, 0, 0, TEXT.home, 30)], () => this.scene.start('title'));
    const play = button(this, 0, 16, 300, 90, 0xcdeaa8, [label(this, 0, 0, TEXT.resume, 36)], () => this.resumeGame());
    this.pauseBox = this.add.container(640, 360, [
      shade, panel(this, 0, 50, 480, 400), sound('music', -106, TEXT.music), sound('voice', 106, TEXT.voices), label(this, 0, -90, TEXT.paused, 48, '#356953'), play, home,
    ]).setDepth(HUD + 50);
  }

  private resumeGame() {
    this.pauseBox?.destroy();
    this.pauseBox = null;
    this.controls.reset();
    pauseMusic(false);
    this.tweens.resumeAll();
  }
}

/** Remove pictures whose object has left the world. */
function prune(views: Map<number, { destroy(): void }>, alive: { id: number }[]) {
  if (views.size === 0) return;
  const ids = new Set(alive.map((a) => a.id));
  for (const [id, view] of views) if (!ids.has(id)) { view.destroy(); views.delete(id); }
}
