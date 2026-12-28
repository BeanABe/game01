// Author: Vu Le Minh
// Runs the World and draws it. Rules belong in logic/, not here.
import * as Phaser from 'phaser';
import { isOff, toggle, unlockAudio, type Channel } from '../audio/engine';
import { pauseMusic, playSong } from '../audio/music';
import { sfx } from '../audio/sfx';
import { lengthOf, say, type ParentLine } from '../audio/voice';
import { FACE_OF, visitorModel, weaponModel } from '../config/models';
import { TEXT } from '../config/text';
import {
  BONUS, COST, DECOR, FIT, FORMS, GUARDIAN, helpersOf, SPECIAL, WEAPON_IDS, type BonusKind, type BossKind, type BuildingId, type DecorId, type FormId, type ParentId, type PlaceId, type SpotId, type UpgradeId, type VisitorKind, type WeaponId,
} from '../config/tuning';
import { BuildingsView } from '../entities/BuildingsView';
import { EnemyView, sizeOf } from '../entities/EnemyView';
import { Farewell, type Exit } from '../entities/farewell';
import { GuardianView } from '../entities/GuardianView';
import { depthOf, toScreen, toTile } from '../entities/iso';
import { KidView } from '../entities/KidView';
import { button, COLOR, fit, fullIcon, label, panel } from '../entities/look';
import { addWeather, THEMES } from '../entities/themes';
import { ZoneView } from '../entities/ZoneView';
import { YardView } from '../entities/YardView';
import { Controls } from '../input/Controls';
import { hintFor, tipFor } from '../logic/fit';
import { nearest, towards } from '../logic/geometry';
import type { GameEvent, ItemKind, KidId, Shot, ShotLook, Vec } from '../logic/types';
import { World } from '../logic/world';
import { turnOf } from '../three/Actor';
import type { Point, SprayKind } from '../three/Effects';
import { Arrival, blow, drawRing, fallApart } from '../entities/bossShow';
import { hasSpot } from '../three/Decals';
import { Stage } from '../three/Stage';
import { Thing } from '../three/Thing';
import { countVisitor, decorShown, keepStars } from '../save';
import { YardCamera } from './Camera';
import { canFill, COVER, drawCoarser, edge, frame, toggleFullScreen, view } from '../view';
import type { GameSetup } from './TitleScene';

const HUD = 800;
const SLOT = 72;
/** Shots that are models of their own, and how big. */
const SOLID: Partial<Record<ShotLook, [string, number]>> = { tomato: ['tomato', 1.5], bow: ['arrow', 1.7], arrow: ['arrow', 1.7], giant: ['arrow', 3.4], shuttle: ['shuttlecock', 2.6], chalk: ['chalk', 2.8] };
const FLY = 0.66; // height of flying things in metres
/** What flies around when something hits, and how big the bits are in metres. */
const SPARKS: Record<FormId, SprayKind> = { shuttle: 'feather', sword: 'petal', laser: 'glint', pan: 'star', fire: 'flame', ice: 'ice', slugger: 'star', squirter: 'water', ruler: 'star', chalk: 'snowdust' };
const SPLASH: Record<ShotLook, SprayKind> = { blaster: 'water', tomato: 'juice', bubble: 'bubble', smoke: 'soot', bat: 'star', radish: 'star', bow: 'star', arrow: 'star', giant: 'star', marble: 'star', ...SPARKS };
const BIT: Partial<Record<SprayKind, number>> = {
  water: 0.2, juice: 0.22, paint: 0.24, cream: 0.24, smoke: 0.55, soot: 0.55, dust: 0.4, snowdust: 0.42, star: 0.3, heart: 0.36, petal: 0.28, feather: 0.32, ice: 0.26, flame: 0.5, glint: 0.3, spark: 0.24, bubble: 0.3,
};
const isForm = (look: string): look is FormId => look in SPARKS;
const DUST: Partial<Record<PlaceId, SprayKind>> = { snow: 'snowdust', rain: 'water' };
const ITEM_SCALE: Record<Exclude<ItemKind, 'weapon' | 'milk' | 'coin'>, number> = { energy: 0.44, wand: 0.5, gift: 0.46 };
/** Close-ups: seconds, how near, and how fast time runs meanwhile. */
const COMING = 1; // seconds in which a boss turns up
const CLOSE_UP = { boss: { time: COMING + 1.35, zoom: 1.5, flow: 0 }, finish: { time: 1.7, zoom: 1.6, flow: 0.24 } } as const;
const MARBLES = [0xff6b6b, 0x5bb8ec, 0x7ed957, 0xf5c542];
/** The round buttons in the lower right corner. For fingers they stand around a big fire button, where the thumb reaches them all. */
const ROUND = {
  keys: { special: { x: 1204, y: 628 }, grownUps: [{ x: 950, y: 640 }, { x: 1054, y: 640 }] },
  touch: { special: { x: 1026, y: 652 }, grownUps: [{ x: 1050, y: 528 }, { x: 1174, y: 456 }] },
};
const FIRE = { x: 1168, y: 604, r: 72 };
const STICK = { x: 150, y: 140 }; // from the lower left corner
const SPECIAL_R = 50;
const PARENT_KEYS = ['Q', 'R'];
const FACES: Partial<Record<PlaceId, string>> = { rain: 'kappa', snow: 'penguin', school: 'notebook', sweets: 'donut', park: 'chochin' }; // next to the number of visitors
const PARENT_R = 42;

const HINT_EVERY = 1500; // the hint in the weapon bar stays at least this long
interface Slot { box: Phaser.GameObjects.Container; ring: Phaser.GameObjects.Graphics; back: Phaser.GameObjects.Graphics; icon: Phaser.GameObjects.Image; stars: Phaser.GameObjects.Image[]; fresh: Phaser.GameObjects.Text; state: string }

export class GameScene extends Phaser.Scene {
  world!: World;
  setup!: GameSetup;
  private stage!: Stage;
  private yard!: YardView;
  private buildings!: BuildingsView;
  private controls!: Controls;
  private kids!: Record<KidId, KidView>;
  /** What stays at the corners and edges of the screen, however wide or tall it is. */
  private hudAt!: Record<'topLeft' | 'topRight' | 'bottom' | 'bottomLeft' | 'bottomRight', Phaser.GameObjects.Container>;
  private fireBox: Phaser.GameObjects.Container | null = null;
  private fireRing!: Phaser.GameObjects.Graphics;
  private fireIcon!: Phaser.GameObjects.Image;
  private slow = 0;
  private enemies = new Map<number, EnemyView>();
  private shots = new Map<number, Thing>();
  private goodbyes = new Set<{ part(dt: number): boolean }>(); // visitors and parents on their way out
  private shotStart = new Map<number, { from: Point; age: number }>();
  private zones = new Map<number, ZoneView>();
  private arrival: Arrival | null = null; // the boss that is just turning up
  private bossBar!: Phaser.GameObjects.Container;
  private bossFill!: Phaser.GameObjects.Graphics;
  private bossName!: Phaser.GameObjects.Text;
  private untried = new Set<WeaponId>();
  private pickups = new Map<number, { box: Phaser.GameObjects.Container; thing?: Thing; destroy(): void }>();
  private kidHearts: Phaser.GameObjects.Image[] = [];
  private fenceHearts: Phaser.GameObjects.Image[] = [];
  private fencePanel!: Phaser.GameObjects.Graphics;
  private slots = new Map<WeaponId, Slot>();
  private hint: WeaponId | null = null; // the weapon that would work better right now
  private hintUntil = 0;
  private bounced = new Set<{ thing: Thing; from: Vec; way: Vec; age: number }>(); // arrows that did not stick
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
  private parentTapped: 0 | 1 | undefined;
  private parentRings: Phaser.GameObjects.Graphics[] = [];
  private parentBoxes: Phaser.GameObjects.Container[] = [];
  private parentHint!: Phaser.GameObjects.Text;
  private guardian: GuardianView | null = null;
  private lastLine: ParentLine | null = null;
  private quietAt = 0; // when Mom or Dad has finished the last sentence
  private cheeredKids = false;
  private camera!: YardCamera;
  private closeUp: { kind: keyof typeof CLOSE_UP; left: number; roared: boolean } | null = null;
  private greeted = false; // the boss of this wave has had its close-up
  private cardUp = 0; // until then a big card covers the middle of the screen
  touch = false;
  /** Set while the player carries helpers around; the world stands still. */
  private moving: { box: Phaser.GameObjects.Container; held: SpotId | null; fromShop: boolean } | null = null;
  private nextBlow = 0;
  private nextPuddle = 0;
  private nextShout = 0; // battle cries keep a little distance
  private nextGrowl = 1.5; // seconds until a visitor makes itself heard

  constructor() { super('game'); }

  create(setup: GameSetup) {
    this.setup = setup;
    for (const m of [this.goodbyes, this.enemies, this.shots, this.shotStart, this.zones, this.untried, this.pickups, this.slots, this.bounced]) m.clear();
    this.arrival = null;
    this.nextBlow = this.nextPuddle = 0;
    this.hint = null;
    this.hintUntil = 0;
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
    this.nextGrowl = 1.5;
    this.closeUp = null;
    this.greeted = false;
    this.cardUp = 0;
    this.tweens.timeScale = 1;
    this.touch = this.sys.game.device.input.touch && window.matchMedia('(pointer: coarse)').matches;

    this.world = new World(setup.hero, Math.random, { place: setup.place, outfits: setup.outfits });
    this.stage = new Stage(this, 100);
    this.stage.decals.snow = setup.place === 'snow';
    this.yard = new YardView(this, this.stage, setup.place, (Object.keys(DECOR) as DecorId[]).filter(decorShown));
    addWeather(this, setup.place);
    this.buildings = new BuildingsView(this, this.stage, this.world);
    this.controls = new Controls(this, this.touch);
    this.kids = {
      bean: new KidView(this, this.stage, setup.outfits.bean, setup.hero === 'bean', DUST[setup.place] ?? 'dust'),
      be: new KidView(this, this.stage, setup.outfits.be, setup.hero === 'be', DUST[setup.place] ?? 'dust'),
    };
    this.sky = this.add.rectangle(640, 360, COVER.w, COVER.h, 0xffffff, 0).setDepth(20).setBlendMode(Phaser.BlendModes.MULTIPLY);
    const corner = () => this.add.container(0, 0).setDepth(HUD);
    this.hudAt = { topLeft: corner(), topRight: corner(), bottom: corner(), bottomLeft: corner(), bottomRight: corner() };
    this.camera = new YardCamera(this, this.stage, HUD, Object.values(this.hudAt));
    this.hud();
    this.weaponBar();
    this.fireBox = null;
    if (this.touch) this.fireButton();
    this.specialButton();
    this.parentButtons();
    this.slow = 0;
    let stageReady = false; // it has just been made for this screen
    frame(this, () => {
      const { topLeft, topRight, bottom, bottomLeft, bottomRight } = this.hudAt;
      const [dx, dy] = [edge.right - 1280, edge.bottom - 720];
      topLeft.setPosition(-dx, -dy);
      topRight.setPosition(dx, -dy);
      bottom.setPosition(0, dy);
      bottomLeft.setPosition(-dx, dy);
      bottomRight.setPosition(dx, dy);
      this.controls.restAt({ x: edge.left + STICK.x, y: edge.bottom - STICK.y });
      if (stageReady) this.stage.fit();
      this.camera.fit();
      stageReady = true;
    });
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
    const real = Math.min(delta / 1000, 0.1) * speed; // a long hiccup slows the game instead of skipping ahead
    const dt = real * this.direct(real);
    let left = dt;
    const input = this.controls.read(this.world.kids[this.world.hero].pos);
    if (this.specialTapped) input.special = true;
    this.specialTapped = false;
    if (this.parentTapped !== undefined) input.call = this.parentTapped;
    this.parentTapped = undefined;
    while (left > 0) {
      const step = Math.min(left, 1 / 60);
      this.world.step(step, { [this.world.hero]: input });
      left -= step;
    }
    this.watchSpeed(delta);
    this.draw(dt, real);
    for (const e of this.world.takeEvents()) this.react(e);
    this.parentTalk();
    if (!this.world.guardian && this.guardian) { this.guardian.destroy(); this.guardian = null; } // e.g. a Time Out
  }

  /** Close-ups: a boss that arrives stops the world, the last blow slows it down. Returns how fast time runs. */
  private direct(dt: number) {
    const { boss } = this.world;
    if (!boss) this.greeted = false;
    else if (!this.greeted && !this.closeUp) {
      this.greeted = true;
      this.arrival ??= this.expect(boss.kind as BossKind, { ...boss.pos });
      this.start('boss', () => ({ x: boss.pos.x, y: 0.9, z: boss.pos.y }));
    }
    const show = this.closeUp;
    if (!show) return 1;
    const { time, flow } = CLOSE_UP[show.kind];
    show.left -= dt;
    const passed = time - show.left;
    const view = boss && this.enemies.get(boss.id);
    if (show.kind === 'boss' && view && this.arrival) {
      view.pose = passed < COMING ? this.arrival.come(passed / COMING, dt) : null;
      if (!view.pose) { this.arrival.end(); this.arrival = null; }
    }
    if (show.kind === 'boss' && !show.roared && passed > COMING + 0.05 && boss) {
      show.roared = true;
      view?.roar(time - COMING - 0.15);
      sfx.roar(boss.kind as BossKind);
      this.camera.thrill(1.6);
      this.camera.shake(620, 0.007);
      const at = { x: boss.pos.x, y: 0.12, z: boss.pos.y };
      this.stage.fx.ring(at, 3, 0xffffff, 0.6);
      this.burst(DUST[this.setup.place] === 'snowdust' ? 'snowdust' : 'dust', at, 14, 1.8, 1.3, 0.8, 0.15);
    }
    if (show.left > 0) return flow;
    this.closeUp = null;
    this.camera.leave();
    this.tweens.timeScale = 1;
    return 1;
  }

  private expect(kind: BossKind, at: Vec) {
    return new Arrival(this.stage, kind, this.setup.place, at, () => { sfx.stomp(); this.camera.shake(200, 0.004); });
  }

  private start(kind: keyof typeof CLOSE_UP, at: () => Point) {
    const { time, zoom, flow } = CLOSE_UP[kind];
    this.closeUp = { kind, left: time, roared: false };
    this.camera.visit(at, zoom);
    if (flow) this.tweens.timeScale = flow * 1.7;
  }

  /** Seconds in a row below about 38 pictures a second: a coarser picture is better than a jerky game. */
  private watchSpeed(delta: number) {
    this.slow = delta > 26 && delta < 200 ? this.slow + delta / 1000 : Math.max(0, this.slow - delta / 500);
    if (this.slow < 3) return;
    this.slow = 0;
    if (view.k > 1) drawCoarser(this.game);
    else this.stage.simplify();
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
    const box = this.add.container(640, edge.bottom - 80, [panel(this, 0, 0, 620, 140, COLOR.cream), words, done]).setDepth(HUD + 40);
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

  /** `real` runs on while a close-up holds the world still. */
  private draw(dt: number, real = dt) {
    const w = this.world;
    const held = dt === 0;
    for (const id of ['bean', 'be'] as const) this.kids[id].update(w.kids[id], w.arsenal[w.kids[id].weapon] ?? 0, dt);
    if (w.guardian) (this.guardian ??= new GuardianView(this, this.stage, w.guardian.form, w.wave)).update(w.guardian, dt);
    for (const g of this.goodbyes) if (!g.part(dt)) this.goodbyes.delete(g);
    this.yard.update(real);
    this.stage.daylight.update(real);

    for (const e of w.enemies) {
      let view = this.enemies.get(e.id);
      if (!view) this.enemies.set(e.id, (view = new EnemyView(this, this.stage, e.kind, e.id)));
      if (e.boss && !this.greeted) view.pose = 'soon'; // the close-up shows how it comes
      view.onStep ??= sfx.step;
      view.update(e, held && e.boss ? real : dt);
    }
    prune(this.enemies, w.enemies);
    this.nextGrowl -= dt;
    if (this.nextGrowl <= 0 && w.enemies.length) {
      this.nextGrowl = 3.2 + Math.random() * 3.5;
      sfx.menace(w.enemies[Math.floor(Math.random() * w.enemies.length)].kind);
    }

    for (const s of w.shots) this.drawShot(s, dt);
    prune(this.shots, w.shots);
    // Not this.shots: water, marbles, bubbles and smoke balls are drawn without a model of their own.
    const flying = new Set(w.shots.map((s) => s.id));
    for (const id of this.shotStart.keys()) if (!flying.has(id)) this.shotStart.delete(id);

    for (const b of this.bounced) {
      b.age += dt;
      const t = b.age / 0.55;
      b.thing.put({ x: b.from.x + b.way.x * t * 1.3, y: b.from.y + b.way.y * t * 1.3 }, 0.1 + FLY * (1 - t) + Math.sin(t * Math.PI) * 0.8, turnOf(b.way), b.age * 17);
      if (t >= 1) { b.thing.destroy(); this.bounced.delete(b); }
    }

    const { omen } = w;
    if (omen) (this.arrival ??= this.expect(omen.kind, omen.at)).sign(omen.t, dt);
    else if (this.arrival && !w.boss) { this.arrival.destroy(); this.arrival = null; } // e.g. a Time Out

    for (const r of w.rings) drawRing(this.stage, r, this.setup.place);

    for (const z of w.zones) {
      let view = this.zones.get(z.id);
      if (!view) this.zones.set(z.id, (view = new ZoneView(this.stage, z)));
      view.update(z, dt);
    }
    prune(this.zones, w.zones);

    for (const c of w.pickups) {
      let item = this.pickups.get(c.id);
      if (!item) this.pickups.set(c.id, (item = this.makePickup(c.kind, c.weapon)));
      const { box, thing } = item;
      // Treats fly in an arc from where the visitor popped.
      const t = Math.min(1, c.age / 0.5);
      const [a, b] = [toScreen(c.from), toScreen(c.pos)];
      if (c.falling) { // coin rain
        const f = Math.min(1, c.age / BONUS.coinFall);
        const left = BONUS.coinFall + BONUS.coinStay - c.age;
        if (left > 0.8 || Math.sin(left * 30) < 0.2) this.coin(c.pos, 0.32 + (1 - f * f) * 7, c.age);
        continue;
      }
      const lift = t < 1 ? Math.sin(t * Math.PI) * 70 : 4 + Math.sin(c.age * 4) * 4;
      box.setPosition(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t - 16 - lift).setDepth(depthOf(c.pos));
      const at = { x: c.from.x + (c.pos.x - c.from.x) * t, y: c.from.y + (c.pos.y - c.from.y) * t };
      thing?.put(at, 0.12 + lift / 68, c.age * 1.8);
      if (c.kind === 'coin') this.coin(at, 0.32 + lift / 68, c.age);
    }
    prune(this.pickups, w.pickups);

    this.drawBuildings(dt);
    this.camera.update(real);
    this.stage.fx.update(held ? real : dt);
    this.stage.decals.update(held ? real : dt);
    this.drawHud();
  }

  private coin(at: Vec, high: number, age: number) { this.stage.fx.show('coin', { x: at.x, y: high, z: at.y }, { size: 0.5, color: 0xffc83a, turn: age * 3.2 }); }

  private drawShot(s: Shot, dt: number) {
    let start = this.shotStart.get(s.id);
    if (!start) {
      const from = this.muzzleOf(s);
      this.shotStart.set(s.id, (start = { from: { x: from.x, y: from.y, z: from.z }, age: 0 }));
      if (s.look === 'blaster') this.burst('water', start.from, 3, 0.3, 0.7, 0.25, 0.3);
    }
    start.age += dt;
    // Shots leave the weapon itself and glide onto their true line.
    const k = Math.max(0, 1 - start.age / 0.14);
    const { from, age } = start;
    const at = { x: s.pos.x + (from.x - s.pos.x) * k, y: FLY + (from.y - FLY) * k, z: s.pos.y + (from.z - s.pos.y) * k };
    const solid = SOLID[s.look];
    if (solid) {
      let thing = this.shots.get(s.id);
      if (!thing) this.shots.set(s.id, (thing = new Thing(this.stage, s.look === 'tomato' ? weaponModel('tomato', this.world.arsenal.tomato ?? 0) : solid[0], solid[1])));
      thing.put({ x: at.x, y: at.z }, at.y, turnOf(s.vel), s.look === 'tomato' ? age * 9 : s.look === 'chalk' ? age * 16 : 0);
      if (s.look === 'chalk' && Math.random() < dt * 30) this.burst('snowdust', at, 1, 0.15, 0.5, 0.4, 0.1);
      return;
    }
    const { fx } = this.stage;
    const speed = Math.hypot(s.vel.x, s.vel.y) || 1;
    const ahead = { x: s.vel.x / speed, y: 0, z: s.vel.y / speed };
    const behind = (far: number) => ({ x: at.x - ahead.x * far, y: at.y + 0.02 * far, z: at.z - ahead.z * far });
    const often = (perSecond: number) => Math.random() < dt * perSecond;
    switch (s.look) {
      case 'blaster': { // a squirt of water: a big drop with smaller ones in tow
        const big = 1 + 0.13 * (this.world.arsenal.blaster ?? 0);
        const long = Math.min(1, age * speed);
        fx.show('drop', at, { along: ahead, size: [0.36 * big, 0.36 * big, 0.3 + 0.5 * long], color: 0x4fb8f2 });
        fx.show('drop', behind(0.4 * long), { along: ahead, size: [0.24 * big, 0.24 * big, 0.4 * long + 0.05], color: 0x7fd0fa });
        fx.show('drop', behind(0.68 * long), { along: ahead, size: [0.15 * big, 0.15 * big, 0.3 * long + 0.04], color: 0xa6e0fc });
        if (often(16)) this.burst('water', behind(0.5), 1, 0.15, 0.5, 0.35, 0);
        break;
      }
      case 'squirter': { // the long jet of the water rifle
        const long = Math.min(1, age * speed);
        fx.show('drop', at, { along: ahead, size: [0.42, 0.42, 0.5 + 0.8 * long], color: 0x4fb8f2 });
        fx.show('drop', behind(0.65 * long), { along: ahead, size: [0.28, 0.28, 0.7 * long + 0.05], color: 0x8fdcfb });
        if (often(24)) this.burst('water', behind(0.6), 1, 0.2, 0.6, 0.35, 0);
        break;
      }
      case 'marble': { // the ball, and a streak of its colour behind it
        const color = MARBLES[s.id % MARBLES.length];
        const long = Math.min(1, age * speed);
        fx.show('ball', at, { size: 0.36, color });
        fx.show('drop', behind(0.2 * long), { along: ahead, size: [0.34, 0.34, 0.62 * long + 0.05], color });
        break;
      }
      case 'bubble': {
        const wobble = Math.sin(age * 14) * 0.06;
        fx.show('bubble', at, { size: [0.8 + wobble, 0.8 - wobble, 0.8 + wobble], color: 0x8fd4ff });
        break;
      }
      case 'smoke':
        fx.show('ball', at, { size: 0.62, color: 0x59657f, tip: age * 9 });
        if (often(40)) this.burst('smoke', behind(0.3), 1, 0.12, 0.6, 0.45);
        break;
      case 'fire':
        fx.show('flame', at, { along: { x: -ahead.x, y: 0, z: -ahead.z }, tip: Math.PI / 2, roll: age * 9, size: [0.95, 1.25 + Math.sin(age * 40) * 0.12, 0.95], color: 0xff6a1f });
        fx.halo(at, 2.3, 0xff8a30, 0.65);
        fx.flash(at, 2.6, 0xff8a3a, 0.12, 0.7);
        if (often(50)) this.burst('flame', behind(0.35), 1, 0.2, 0.7, 0.42, 0.8);
        break;
      default: // ice
        fx.show('shard', at, { along: ahead, tip: Math.PI / 2, roll: age * 10, size: [0.8, 0.9, 0.8], color: 0xa9e2ff });
        fx.halo(at, 1.8, 0x8fdcff, 0.5);
        if (often(40)) this.burst('ice', behind(0.3), 1, 0.2, 0.55, 0.42);
    }
  }

  private muzzleOf(s: Shot): Point {
    if (s.look === 'arrow' || s.look === 'giant' || s.look === 'smoke') return this.buildings.aim(s.look === 'smoke' ? 'cannon' : 'tower', s.vel);
    if (s.form && this.guardian) return this.guardian.tip();
    const { bean, be } = this.world.kids;
    const owner = [bean, be].sort((a, b) => Math.hypot(a.pos.x - s.pos.x, a.pos.y - s.pos.y) - Math.hypot(b.pos.x - s.pos.x, b.pos.y - s.pos.y))[0];
    return this.kids[owner.id].muzzle();
  }

  private makePickup(kind: ItemKind, weapon?: WeaponId) {
    if (kind === 'milk') {
      const [box, thing] = [this.add.container(0, 0), new Thing(this.stage, 'milk', 2)];
      return { box, thing, destroy: () => { box.destroy(); thing.destroy(); } };
    }
    if (kind === 'coin') { const box = this.add.container(0, 0); return { box, destroy: () => box.destroy() }; }
    if (kind !== 'weapon') {
      const box = this.add.container(0, 0, [this.add.image(0, 0, kind).setScale(ITEM_SCALE[kind])]);
      return { box, destroy: () => box.destroy() };
    }
    // New weapons shine, so nobody walks past them.
    const glow = this.add.image(0, 0, 'glow').setScale(0.62).setBlendMode(Phaser.BlendModes.ADD);
    const disc = this.add.circle(0, 0, 32, 0xfff3cf, 0.95).setStrokeStyle(4, COLOR.gold);
    this.tweens.add({ targets: disc, scale: 1.12, duration: 400, yoyo: true, repeat: -1 });
    const box = this.add.container(0, 0, [glow, disc, fit(this.add.image(0, 0, weapon!), 48, 46)]);
    return { box, destroy: () => box.destroy() };
  }

  private drawBuildings(dt = 0) {
    this.buildings.update(dt);
    this.yard.setLevel(this.world.buildings.house);
  }

  // ---- heads-up display -------------------------------------------------

  private hud() {
    const w = this.world;
    const { topLeft, topRight } = this.hudAt;
    const bar = (x: number, y: number, width: number) => panel(this, x, y, width, 50, COLOR.cream, 20).setAlpha(0.94);

    // Top left: the player's hearts, and the fence's hearts right below.
    const most = w.kids[w.hero].maxHearts;
    const heroWidth = 72 + most * 34;
    topLeft.add([bar(24 + heroWidth / 2, 36, heroWidth), fit(this.add.image(54, 34, `face-${this.setup.outfits[w.hero]}`), 46, 46)]);
    for (let i = 0; i < most; i++) this.kidHearts.push(this.add.image(100 + i * 34, 37, 'heart').setScale(0.8));
    this.fencePanel = this.add.graphics().setAlpha(0.94);
    topLeft.add([...this.kidHearts, this.fencePanel, this.add.image(54, 96, 'fence-icon')]);

    // With a full screen button in the row, everything left of the note moves over.
    const row = canFill(this) ? 70 : 0;
    this.waveText = label(this, 790 - row, 36, '', 26);
    this.leftText = label(this, 932 - row, 36, '', 26);
    topRight.add([bar(830 - row, 36, 270), this.waveText, fit(this.add.image(893 - row, 35, `face-${FACES[this.setup.place] ?? 'zombie'}`), 42, 42), this.leftText]);

    // The boss bar sits beside the roof, where nothing else happens.
    this.bossFill = this.add.graphics();
    this.bossName = label(this, 0, -14, '', 22);
    this.bossBar = this.add.container(862, 104, [panel(this, 0, 0, 334, 66, COLOR.cream, 20), this.bossName, this.bossFill]).setVisible(false);

    const mute = label(this, 0, 0, '', 26);
    const showMute = () => mute.setText(isOff('all') ? '\u266a\u0338' : '\u266a').setAlpha(isOff('all') ? 0.4 : 1);
    showMute();
    const muteButton = button(this, 1168, 36, 58, 50, COLOR.cream, [mute], () => { toggle('all'); showMute(); sfx.tap(); });
    if (row) topRight.add(button(this, 1168 - row, 36, 58, 50, COLOR.cream, [fullIcon(this).setScale(0.86)], () => { sfx.tap(); toggleFullScreen(this); }));
    const bars = this.add.graphics().fillStyle(COLOR.outline).fillRoundedRect(-11, -12, 8, 24, 3).fillRoundedRect(3, -12, 8, 24, 3);
    const pauseButton = button(this, 1238, 36, 58, 50, COLOR.cream, [bars], () => this.pauseGame());

    // Coins are the door to the upgrades.
    this.coinText = label(this, 1064 - row, 36, '0', 30).setStroke('#ffffff', 6);
    this.shopArrow = this.add.image(-68, 0, 'up').setScale(0.85);
    this.shopButton = button(this, 1160, 102, 214, 58, 0xffe08a, [this.shopArrow, label(this, 18, this.touch ? 0 : -7, TEXT.shop, 27), ...(this.touch ? [] : [label(this, 18, 17, TEXT.shopKey, 15)])], () => this.openShop());
    topRight.add([this.bossBar, muteButton, pauseButton, this.add.image(1010 - row, 36, 'coin').setScale(0.42), this.coinText, this.shopButton]);
  }

  private weaponBar() {
    const x0 = 640 - ((WEAPON_IDS.length - 1) * SLOT) / 2;
    WEAPON_IDS.forEach((id, i) => {
      const ring = this.add.graphics().fillStyle(0xffe27a, 0.45).fillRoundedRect(-44, -44, 88, 90, 26).fillStyle(0xffc42e).fillRoundedRect(-38, -38, 76, 78, 20);
      ring.fillStyle(COLOR.outline).fillTriangle(-17, -72, 17, -72, 0, -47).fillStyle(0xffd23e).fillTriangle(-10, -68, 10, -68, 0, -53).setVisible(false);
      const back = this.add.graphics();
      const icon = fit(this.add.image(0, -3, id), 48, 42);
      const stars = [0, 1, 2].map((k) => this.add.image((k - 1) * 14, 24, 'star').setScale(0.34));
      const number = label(this, -22, -21, String(i + 1), 14);
      const fresh = label(this, 0, -46, 'NEW', 17, '#d9622b').setStroke('#ffffff', 6).setVisible(false);
      const box = this.add.container(x0 + i * SLOT, 676, [ring, back, icon, ...stars, number, fresh]).setSize(SLOT, 72).setInteractive({ useHandCursor: true });
      this.hudAt.bottom.add(box);
      box.on('pointerdown', () => this.pickWeapon(id));
      this.slots.set(id, { box, ring, back, icon, stars, fresh, state: '' });
    });
  }

  private pickWeapon(id: WeaponId) {
    this.untried.delete(id);
    if (this.world.choose(id)) sfx.tap();
    else sfx.no();
  }

  /** Hold it to shoot at the nearest visitor, push it to one side to aim. */
  private fireButton() {
    this.fireRing = this.add.graphics();
    this.fireIcon = this.add.image(0, 0, this.world.chosen);
    const size = FIRE.r * 2 + 10;
    this.fireBox = this.add.container(FIRE.x, FIRE.y, [this.fireRing, this.fireIcon]).setSize(size, size).setInteractive();
    this.fireBox.on('pointerdown', (p: Phaser.Input.Pointer) => this.controls.fire(p));
    this.hudAt.bottomRight.add(this.fireBox);
  }

  private drawFire() {
    if (!this.fireBox) return;
    const { r } = FIRE;
    const { firing, push } = this.controls;
    this.fireRing.clear().fillStyle(COLOR.outline).fillCircle(0, 0, r + 5).fillStyle(firing ? 0xffb35c : 0xff9a5c).fillCircle(0, 0, r).fillStyle(firing ? 0xffd59a : 0xffc08f).fillCircle(0, 0, r - 13);
    if (push) { // an arrow where the shots go
      const a = Math.atan2(push.y, push.x);
      const at = (far: number, side: number) => [Math.cos(a) * far - Math.sin(a) * side, Math.sin(a) * far + Math.cos(a) * side] as const;
      this.fireRing.fillStyle(COLOR.outline).fillTriangle(...at(r + 34, 0), ...at(r + 6, -24), ...at(r + 6, 24)).fillStyle(0xffe08a).fillTriangle(...at(r + 28, 0), ...at(r + 9, -16), ...at(r + 9, 16));
    }
    fit(this.fireIcon.setTexture(weaponModel(this.world.chosen, this.world.arsenal[this.world.chosen] ?? 0)), 84, 74);
    this.fireBox.setScale(firing ? 0.94 : 1);
  }

  private specialButton() {
    const { x, y } = ROUND[this.touch ? 'touch' : 'keys'].special;
    const r = SPECIAL_R;
    this.specialRing = this.add.graphics();
    const icon = this.setup.hero === 'bean' ? this.add.image(0, 0, 'water-balloon') : this.add.image(0, 0, 'bubble-ball');
    icon.setDisplaySize(52, (52 * icon.height) / icon.width);
    this.specialBox = this.add.container(x, y, [this.specialRing, icon]).setSize(r * 2 + 16, r * 2 + 16).setInteractive({ useHandCursor: true });
    if (!this.touch) this.specialBox.add(label(this, 34, 34, 'E', 22).setStroke('#ffffff', 6));
    this.specialBox.on('pointerdown', () => { this.specialTapped = true; });
    this.specialHint = label(this, this.touch ? x - r - 14 : 1262, this.touch ? 596 : y - r - 26, '', 23, '#d9622b').setOrigin(1, 0.5).setStroke('#ffffff', 8);
    this.hudAt.bottomRight.add([this.specialBox, this.specialHint]);
  }

  private drawSpecial() {
    const w = this.world;
    const [me, friend] = w.hero === 'bean' ? [w.kids.bean, w.kids.be] : [w.kids.be, w.kids.bean];
    const ready = me.charge >= 1 && me.rest === 0;
    const near = friend.rest === 0 && Math.hypot(me.pos.x - friend.pos.x, me.pos.y - friend.pos.y) <= SPECIAL.teamDistance;
    const r = SPECIAL_R;
    const g = this.specialRing.clear().fillStyle(COLOR.outline).fillCircle(0, 0, r + 4).fillStyle(ready ? (near ? 0xffb3c9 : 0xffe08a) : COLOR.cream).fillCircle(0, 0, r);
    if (me.charge > 0) g.lineStyle(10, ready ? 0xf28c28 : COLOR.water).beginPath().arc(0, 0, r - 5, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(0.9999, me.charge)).strokePath();
    this.specialBox.setScale(ready ? 1.05 + Math.sin(this.time.now / 160) * 0.05 : 1).setAlpha(ready ? 1 : 0.85);
    this.specialHint.setText(!ready || !w.enemies.length ? '' : near ? TEXT.specials.team : this.touch ? TEXT.specialReadyTouch : TEXT.specialReady);
  }

  /** One meter, two faces: the player decides who comes. */
  private parentButtons() {
    for (const i of [0, 1] as const) {
      const { x, y } = ROUND[this.touch ? 'touch' : 'keys'].grownUps[i];
      const ring = this.add.graphics();
      const picture = fit(this.add.image(0, 0, `face-${FACE_OF[helpersOf(this.setup.place)[i]]}`), 62, 62);
      const box = this.add.container(x, y, [ring, picture]).setSize(PARENT_R * 2 + 12, PARENT_R * 2 + 12).setInteractive({ useHandCursor: true });
      if (!this.touch) box.add(label(this, 29, 31, PARENT_KEYS[i], 20).setStroke('#ffffff', 6));
      box.on('pointerdown', () => { this.parentTapped = i; });
      this.hudAt.bottomRight.add(box);
      this.parentRings[i] = ring;
      this.parentBoxes[i] = box;
    }
    this.parentHint = label(this, this.touch ? 1150 : 1002, this.touch ? 388 : 578, this.setup.place === 'school' ? TEXT.callTeachers : TEXT.callParents, 23, '#c2447a').setStroke('#ffffff', 8);
    this.hudAt.bottomRight.add(this.parentHint);
  }

  private drawParents() {
    const { love, guardian, enemies } = this.world;
    const ready = love >= 1 && !guardian;
    for (const [i, who] of helpersOf(this.setup.place).entries()) {
      const here = guardian?.who === who;
      const share = here ? Math.max(0, guardian!.time / GUARDIAN.stay) : love;
      const g = this.parentRings[i].clear().fillStyle(COLOR.outline).fillCircle(0, 0, PARENT_R + 4).fillStyle(ready || here ? 0xffd3e2 : COLOR.cream).fillCircle(0, 0, PARENT_R);
      if (share > 0 && (here || !guardian)) g.lineStyle(9, ready || here ? 0xe8588c : COLOR.pink).beginPath().arc(0, 0, PARENT_R - 4, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(0.9999, share)).strokePath();
      this.parentBoxes[i].setScale(ready ? 1.05 + Math.sin(this.time.now / 160) * 0.05 : 1).setAlpha(ready || here ? 1 : 0.8);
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
        const heart = this.add.image(96 + i * gap, 97, 'heart').setScale(0.58);
        this.hudAt.topLeft.add(heart);
        this.fenceHearts.push(heart);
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
    this.drawFire();
    this.drawSpecial();
    this.drawParents();

    this.think();
    for (const [id, s] of this.slots) {
      const better = this.hint === id;
      if (better && !s.ring.visible) this.hudAt.bottom.bringToTop(s.box);
      s.ring.setVisible(better).setAlpha(0.8 + Math.sin(this.time.now / 170) * 0.2);
      // A new weapon hops in the bar until the player tries it.
      const isNew = this.untried.has(id);
      s.fresh.setVisible(isNew);
      s.box.setY(676 - (isNew || better ? Math.abs(Math.sin(this.time.now / 220)) * 7 : 0));
      const level = w.arsenal[id];
      const state = `${level}/${w.chosen === id}`;
      if (state === s.state) continue;
      s.state = state;
      const chosen = w.chosen === id;
      s.back.clear().fillStyle(level === undefined ? 0xd9d4c8 : chosen ? 0xffe08a : COLOR.cream, 0.95).fillRoundedRect(-32, -32, 64, 66, 16)
        .lineStyle(chosen ? 5 : 3, chosen ? 0xe08a1e : COLOR.outline).strokeRoundedRect(-32, -32, 64, 66, 16);
      if (level === undefined) s.icon.setTint(0x000000).setAlpha(0.28); // still to be found
      else s.icon.clearTint().setAlpha(1);
      if (level) fit(s.icon.setTexture(weaponModel(id, level)), 48, 42);
      s.stars.forEach((st, i) => st.setVisible(level !== undefined && i < level));
      s.box.setScale(chosen ? 1.1 : 1);
    }
  }

  /** Which weapon would be better against the nearest visitor? The answer stays for a while, so the bar does not flicker. */
  private think() {
    const w = this.world;
    const me = w.kids[w.hero];
    const foe = w.boss || w.phase !== 'playing' ? null : nearest(me.pos, w.enemies.filter((e) => e.hp > 0 && e.state !== 'leave'));
    const hint = foe && hintFor(foe, Math.hypot(foe.pos.x - me.pos.x, foe.pos.y - me.pos.y), w.chosen, Object.keys(w.arsenal) as WeaponId[]);
    if (hint === this.hint) return;
    if (this.hint === w.chosen || w.boss) this.hint = null; // done, or no time for hints
    if (this.time.now < this.hintUntil) return;
    this.hint = hint;
    this.hintUntil = this.time.now + HINT_EVERY;
  }

  private fillBar(share: number, color: number) {
    this.bossFill.clear().fillStyle(COLOR.outline).fillRoundedRect(-148, 4, 296, 20, 10)
      .fillStyle(color).fillRoundedRect(-145, 7, Math.max(14, 290 * share), 14, 7);
  }

  // ---- reactions --------------------------------------------------------

  private react(e: GameEvent) {
    switch (e.type) {
      case 'attack':
        this.kids[e.kid].attack(e.weapon);
        sfx.attack(e.weapon);
        this.shout(e.kid);
        break;
      case 'hit': {
        this.enemies.get(e.enemy)?.hit(e.fit);
        const p = lift(e.pos, isForm(e.look) ? 0.85 : 0.65);
        if (e.look === 'blaster') this.stainFrom('water', e.pos);
        if (e.fit < 1) { this.badHit(e.pos, p, e.look, e.fit); break; }
        sfx.hit(e.look);
        if (e.fit >= FIT.good) {
          sfx.good();
          this.burst('star', p, 12, 1.5, 1.35, 0.6);
          this.stage.fx.ring(p, 1.1, 0xffc83a, 0.3);
          this.stage.fx.flash(p, 2.6, 0xffd978, 0.2);
        }
        if (isForm(e.look)) {
          this.burst(SPARKS[e.look], p, e.look === 'laser' ? 4 : 8, 0.95, 1, 0.5);
          const color = ({ laser: 0x4fe3ef, pan: 0xffd978, fire: 0xff8a3a, ice: 0x8fd8ff, slugger: 0xffd978, ruler: 0xfff0b0 } as Partial<Record<FormId, number>>)[e.look];
          if (color) this.stage.fx.flash(p, 2.6, color, 0.25);
        } else {
          this.burst(SPLASH[e.look], p, e.look === 'blaster' ? 9 : 6, e.look === 'blaster' ? 0.75 : 0.6, 0.8, 0.38);
          if (e.look !== 'blaster' && e.look !== 'bubble') this.burst('spark', p, 5, 0.6, 0.8, 0.22);
        }
        break;
      }
      case 'boom': {
        if (e.look === 'smoke') sfx.boom();
        const p = lift(e.pos, 0.5);
        if (isForm(e.look)) {
          this.burst(SPARKS[e.look], p, 18, 1.6, 1.3, 0.65);
          this.stage.fx.ring(lift(e.pos, 0.1), 1.7, e.look === 'fire' ? 0xff8a3a : 0x9fe2ff);
          this.stage.fx.flash(p, 4, e.look === 'fire' ? 0xff8a3a : 0x8fd8ff, 0.35, 1.2);
          break;
        }
        this.burst(e.look === 'smoke' ? 'soot' : 'juice', p, 13, 1.15, e.look === 'smoke' ? 1.2 : 1, 0.55);
        if (e.look === 'smoke') { this.burst('spark', p, 9, 1.4, 1.2, 0.35); this.stage.fx.flash(p, 3.5, 0xffb060, 0.25, 1.2); }
        if (e.look === 'tomato') this.stainFrom('tomato', e.pos);
        this.stage.fx.ring(lift(e.pos, 0.08), 1.3, e.look === 'smoke' ? 0xffe2ae : 0xf2705a, 0.35);
        break;
      }
      case 'pop': {
        sfx.pop(e.kind);
        if (e.kind !== 'balloon') countVisitor(e.kind);
        if (this.world.phase === 'playing') say(Math.random() < 0.5 ? 'bean' : 'be', Math.random() < 0.5 ? 'pop1' : 'pop2', { chance: 0.25, rest: 2 });
        if (e.kind === 'balloon') { this.burst('spark', lift(e.pos, 1), 8, 0.8, 1, 0.35); this.burst('star', lift(e.pos, 1), 4, 0.8, 0.8, 0.6); break; }
        const big = e.kind in TEXT.bosses;
        this.sendOff(e.kind, big ? 'boss' : isForm(e.look) ? e.look : 'pop', e.pos);
        if (!big) break;
        this.camera.shake(300, 0.006);
        playSong(this.setup.place);
        if (this.world.wave === this.world.waveCount - 1) { // the last blow of the whole game, slowly
          this.start('finish', () => lift(e.pos, 1.2));
          this.camera.thrill(1.2);
          sfx.finish();
        } else sfx.clear();
        break;
      }
      case 'ram': {
        sfx.gate();
        this.yard.shake(e.pos, e.atGate);
        this.burst('star', lift(e.pos, 0.6), 4, 0.6, 0.8, 0.45);
        const who = [...this.world.enemies].sort((a, b) => Math.hypot(a.pos.x - e.pos.x, a.pos.y - e.pos.y) - Math.hypot(b.pos.x - e.pos.x, b.pos.y - e.pos.y))[0];
        if (who) sfx.snarl(who.kind);
        this.burst(DUST[this.setup.place] ?? 'dust', lift(e.pos, 0.15), 5, 0.6, 0.8, 0.45, 0.2);
        this.fenceAlarm();
        if (this.world.fence.hearts <= this.world.fence.max / 3) say(this.setup.hero === 'bean' ? 'be' : 'bean', 'fence', { rest: 5 });
        break;
      }
      case 'sprinkle': {
        sfx.spray();
        this.buildings.fire('sprinkler');
        this.burst('water', this.buildings.head(), 34, 2.9, 1.15, 0.75, 0.5);
        this.stage.fx.ring(lift(this.world.spots.sprinkler, 0.06), 2.6, 0x9fdcff, 0.6);
        break;
      }
      case 'towerShot': this.buildings.fire(e.from); sfx.tower(e.from); break;
      case 'coin': sfx.coin(); break;
      case 'milk': sfx.milk(); say(this.setup.hero, 'milk'); break;
      case 'energy': sfx.milk(); break;
      case 'wand': sfx.upgrade(); break;
      case 'climb': sfx.jump(); break;
      case 'crouch': sfx.crouch(); break;
      case 'leap': case 'pounce': sfx.whoosh(); this.burst(DUST[this.setup.place] ?? 'dust', lift(e.pos, 0.1), 4, 0.5, 0.7, 0.35, 0.2); break;
      case 'fling': case 'scatter':
        sfx.whoosh();
        this.burst('star', lift(e.pos, 0.6), 6, 1, 0.9, 0.45);
        if (e.type === 'scatter') { sfx.coin(); this.burst('glint', lift(e.pos, 0.8), 8, 1.1, 0.9, 0.5); }
        break;
      case 'steal': sfx.steal(); break;
      case 'ring':
        sfx.ring();
        if (e.by in TEXT.bosses && this.time.now > this.nextBlow) { this.nextBlow = this.time.now + 300; blow(this.stage, e.by as BossKind, e.pos); }
        break;
      case 'miss': {
        const p = lift(e.pos, 0.1);
        if (e.look === 'tomato') { this.burst('juice', p, 7, 0.6, 0.8, 0.4, 1); this.stainFrom('tomato', e.pos); }
        else { this.burst('water', p, 4, 0.4, 0.7, 0.3, 1); this.stainFrom('water', e.pos); }
        break;
      }
      case 'boss': 
        sfx.boss();
        playSong(this.world.wave === this.world.waveCount - 1 ? 'finalBoss' : 'boss');
        say(this.setup.hero, 'boss', { delay: 0.7, urgent: true });
        this.announceBoss(e.kind);
        break;
      case 'guardian': this.guardianShow(e.who); break;
      case 'guardLand': {
        sfx.stomp();
        this.camera.shake(180, 0.004);
        this.burst(DUST[this.setup.place] ?? 'dust', lift(e.pos, 0.12), 16, 1.6, 1.2, 0.65, 0.15);
        this.burst('heart', lift(e.pos, 1.5), 9, 1.4, 1, 1);
        this.stage.fx.ring(lift(e.pos, 0.08), 2.1, 0xfff0c0, 0.5);
        this.parentSays(['shout1', 'shout2', 'shout3', 'shout4'], 0.15);
        break;
      }
      case 'guardAct': this.guardAct(e.form, e.from, e.to); break;
      case 'guardBye':
        if (this.guardian) { this.guardian.leave(); this.goodbyes.add(this.guardian); }
        this.guardian = null;
        say(e.who, 'bye', { urgent: true, delay: Math.max(0.2, this.quietAt - this.time.now / 1000) }); // after the last sentence
        break;
      case 'special': this.specialShow(e.kid, e.team); break;
      case 'bonus':
        playSong('bonus');
        say('be', e.kind === 'coins' ? 'coins' : 'cheer', { delay: 0.3 });
        this.announceBonus(e.kind);
        break;
      case 'crash': {
        sfx.crash();
        this.camera.shake(220, 0.005);
        this.burst('star', lift(e.pos, 0.9), 10, 1.2, 1, 0.7);
        this.burst(DUST[this.setup.place] ?? 'dust', lift(e.pos, 0.15), 8, 1, 1, 0.5, 0.2);
        break;
      }
      case 'splat': {
        const p = lift(e.pos, 0.12);
        if (e.look === 'splash') {
          sfx.waterBalloon();
          this.burst('water', p, 24, 1.3, 1.3, 0.65, 0.9);
          this.stage.fx.ring(p, 1.4, 0xa9e2ff, 0.4);
          this.stage.decals.stain('puddle', e.pos, 1.5, { stay: 0.9, strength: 0.7, small: true });
          break;
        }
        if (e.look === 'stomp') {
          sfx.stomp();
          this.burst(DUST[this.setup.place] ?? 'dust', p, 18, 2, 1.4, 0.7, 0.12);
          this.stage.fx.ring(p, 2.6, 0xffe2ae, 0.5);
          this.stage.decals.stain('crack', e.pos, 3.5, { stay: 1.4, fade: 1.6 });
          this.camera.shake(200, 0.005);
          break;
        }
        sfx.splat();
        this.burst(({ paint: 'green', cream: 'cream', snowball: 'snowdust', icicle: 'ice', peel: 'star', fish: 'water', water: 'water', soup: 'broth', beans: 'juice', flame: 'foxfire' } as const)[e.look], p, 11, 0.95, 1, 0.55, 0.8);
        if (e.look === 'soup') { this.burst('naruto', p, 3, 0.9, 1.3, 0.8, 1.4); this.burst('noodle', p, 5, 0.9, 1.4, 0.7, 1.2); }
        if (e.look === 'flame') this.stage.fx.flash(lift(e.pos, 0.6), 3, 0x3f8cff, 0.4, 1.2);
        this.stage.fx.ring(p, 0.95, 0xffffff, 0.3);
        const stain = `splat-${e.look}`;
        if (hasSpot(stain)) this.stage.decals.stain(stain, e.pos, 1.9);
        break;
      }
      case 'fizzle': this.burst('glint', lift(e.pos, 0.5), 5, 0.5, 0.45, 0.4); break;
      case 'call': sfx.call(); break;
      case 'bump': this.kids[e.kid].bump(); this.burst('star', lift(this.world.kids[e.kid].pos, 1.1), 5, 0.7, 0.8, 0.5); sfx.bump(); say(e.kid, 'bump', { rest: 1.5 }); break;
      case 'rest': say(e.kid, 'rest', { urgent: true, delay: 0.5 }); break;
      case 'rise': say(e.kid, 'rise'); break;
      case 'heal': this.burst('heart', lift(this.world.kids[e.kid].pos, 1.7), 4, 0.6, 1, 1.1, 1.4); break;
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

  /** What the kids' own shots leave on the grass: small and faint, so that nobody takes it for a warning. */
  private stainFrom(what: 'water' | 'tomato', at: Vec) {
    const { decals } = this.stage;
    if (what === 'tomato') { decals.stain('splat-tomato', at, 0.95, { stay: 1.1, fade: 1, strength: 0.8, small: true }); return; }
    if (this.time.now < this.nextPuddle) return;
    this.nextPuddle = this.time.now + 260;
    const aside = () => (Math.random() - 0.5) * 0.5;
    decals.stain('puddle', { x: at.x + aside(), y: at.y + aside() }, 0.55 + Math.random() * 0.2, { stay: 0.5, fade: 0.9, strength: 0.55, small: true });
  }

  /** A small grey puff; an arrow shot from too near even comes back. */
  private badHit(pos: Vec, p: Point, look: ShotLook, fit: number) {
    this.burst('smoke', p, 2, 0.35, 0.45, 0.35, 0.3);
    if (look !== 'bow' || fit >= FIT.bad) { sfx.weak(); return; }
    sfx.bounce();
    const kid = nearest(pos, [this.world.kids.bean, this.world.kids.be])!;
    this.bounced.add({ thing: new Thing(this.stage, 'arrow', 1.7), from: { ...pos }, way: towards(pos, kid.pos), age: 0 });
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
    say(this.setup.hero, who === 'dad' || who === 'mom' ? who : 'teacher', { urgent: true });
    this.quietAt = Infinity; // nothing before the landing
    this.cheeredKids = false;
    this.guardian?.destroy();
    this.guardian = null;
    const { guardian: g, wave } = this.world;
    if (!g) return; // the wave ended in the same moment
    this.guardian = new GuardianView(this, this.stage, g.form, wave);
    this.guardian.update(g, 0);
  }

  /** One of these lines aloud, but never the same twice in a row. */
  private parentSays(lines: ParentLine[], delay = 0) {
    const who = this.world.guardian?.who;
    if (!who || !this.guardian) return;
    const line = Phaser.Utils.Array.GetRandom(lines.filter((l) => l !== this.lastLine));
    this.lastLine = line;
    const time = lengthOf(who, line);
    say(who, line, { urgent: true, delay });
    this.quietAt = this.time.now / 1000 + delay + time + 0.15;
  }

  /** First the visitors get shouted at, then the kids hear something kind. */
  private parentTalk() {
    const g = this.world.guardian;
    if (!g || this.cheeredKids || g.enter > 0 || g.time > GUARDIAN.stay - 3.2 || this.time.now / 1000 < this.quietAt) return;
    this.cheeredKids = true;
    this.parentSays(['kids1', 'kids2', 'kids3']);
    this.burst('heart', lift(g.pos, 2.3), 6, 1, 0.9, 0.9);
  }

  private guardAct(form: FormId, from: Vec, to: Vec) {
    const view = this.guardian;
    if (!view) return;
    view.attack();
    if (this.cheeredKids && (this.world.guardian?.time ?? 0) > 1 && this.time.now / 1000 > this.quietAt) this.parentSays(['act1', 'act2', 'act3']);
    sfx.guard(form);
    const { fx } = this.stage;
    const turn = turnOf({ x: to.x - from.x, y: to.y - from.y });
    if (FORMS[form].style === 'melee') {
      const gold = { sword: 0xffdc7a, slugger: 0xffd08a, ruler: 0xfff0b0 }[form as string] ?? 0xffc56b;
      fx.slash(lift(from, 1.15), turn, form === 'pan' ? 1.8 : 2.1, gold, { tip: -0.35, sweep: form === 'sword' || form === 'ruler' ? 2.4 : -2.4 });
      if (form === 'pan' || form === 'slugger') { fx.ring(lift(to, 0.5), 1.3, 0xffe08a); fx.ring(lift(to, 0.5), 2, 0xffe08a, 0.6); }
    } else if (FORMS[form].style === 'beam') {
      const tip = view.tip();
      // From the lamp through the target and on, as far as it reaches, down to the grass.
      const reach = FORMS[form].range * 1.05;
      const along = { x: Math.sin(turn) * reach, y: 0.1 - tip.y, z: Math.cos(turn) * reach };
      fx.beam(tip, along, 0.34, 0x4fe3ef);
      fx.flash({ x: tip.x + along.x * 0.5, y: 0.8, z: tip.z + along.z * 0.5 }, reach * 0.8, 0x4fe3ef, 0.3, 1.1);
      this.burst('glint', tip, 4, 0.4, 0.9, 0.3);
    }
  }

  private sendOff(kind: VisitorKind, form: Exit, at: Vec) {
    const turn = [...this.enemies.values()].find((v) => v.isAt(kind, at))?.turn ?? Math.PI / 4;
    const show = new Farewell(this, this.stage, form, visitorModel(kind), sizeOf(kind), at, turn, (p) => {
      if (form === 'boss') {
        fallApart(this.stage, kind as BossKind, p);
        this.burst('smoke', p, 9, 1, 1.3, 0.55); // not so much that it hides what flies apart
        this.burst('star', p, 12, 2.8, 1.2, 1.3);
        this.burst('heart', p, 8, 2, 1.1, 1.3);
        this.burst('spark', p, 22, 3, 1.6, 0.8);
        this.stage.fx.ring(lift(at, 0.1), 3.6, 0xfff0b0, 0.8);
        this.stage.fx.flash(p, 7, 0xffe2a0, 0.6, 1.4);
        return;
      }
      if (form !== 'pop') this.burst(SPARKS[form], p, 14, 1.25, 1.1, 0.75);
      this.burst('smoke', p, form === 'pop' ? 9 : 6, 0.75, 1, 0.6);
      if (form === 'pop') this.burst('star', p, 6, 1.2, 1, 0.75);
    });
    this.goodbyes.add(show);
  }

  private specialShow(kid: KidId, team: boolean) {
    sfx.special();
    if (team || kid === 'be') sfx.bubbles();
    const cast: KidId[] = team ? ['bean', 'be'] : [kid];
    cast.forEach((k, i) => say(k, team ? 'team' : 'special', { urgent: true, delay: i * 0.12 }));
    const strip = this.add.graphics().fillStyle(team ? 0xffb3c9 : kid === 'bean' ? 0x8fd3f7 : 0xfde3ea, 0.95).fillRoundedRect(-270, -48, 540, 96, 24)
      .lineStyle(5, COLOR.outline).strokeRoundedRect(-270, -48, 540, 96, 24);
    const faces = cast.map((k, i) => fit(this.add.image(i ? 210 : -210, -4, `face-${this.setup.outfits[k]}`), 96, 96));
    const box = this.add.container(edge.left - 300, this.time.now < this.cardUp ? 400 : 200, [strip, ...faces, label(this, team ? 0 : 50, 0, TEXT.specials[team ? 'team' : kid], 38).setStroke('#ffffff', 8)]).setDepth(HUD + 22);
    this.tweens.add({ targets: box, x: 640, duration: 220, ease: 'Back.out' });
    this.tweens.add({ targets: box, x: edge.right + 320, delay: 1150, duration: 220, ease: 'Quad.in', onComplete: () => box.destroy() });
  }

  private levelUp(what: WeaponId | BuildingId, gift: boolean) {
    sfx.upgrade();
    const name = what in TEXT.weapons ? TEXT.weapons[what as WeaponId] : TEXT.buildings[what as BuildingId];
    if (gift) this.toast(TEXT.levelUp(name), weaponModel(what as WeaponId, this.world.arsenal[what as WeaponId]));
  }

  /** Fence hearts jump when the fence is bumped, so the eye finds them. */
  private fenceAlarm() {
    const lost = this.fenceHearts[this.world.fence.hearts];
    if (lost) this.tweens.add({ targets: lost, scale: { from: 1.1, to: 0.58 }, duration: 350, ease: 'Quad.out' });
  }

  /** Bits that fly apart: how many, how far, how big compared with usual, for how long, and how steeply. */
  private burst(kind: SprayKind, at: Point, count: number, reach: number, size: number, time: number, up?: number) {
    this.stage.fx.spray(kind, at, { count, reach, size: size * (BIT[kind] ?? 0.3), time, up });
  }

  // ---- messages ---------------------------------------------------------

  private toast(text: string, icon: string) {
    const box = this.add.container(640, edge.bottom - 130, [
      panel(this, 0, 0, 420, 70, 0xfff3cf, 24), fit(this.add.image(-168, 0, icon), 56, 52), label(this, 24, 0, text, 28),
    ]).setDepth(HUD + 15).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 250, ease: 'Back.out' });
    this.tweens.add({ targets: box, alpha: 0, y: edge.bottom - 160, delay: 1900, duration: 300, onComplete: () => box.destroy() });
  }

  /** Wave number plus a parade of who is coming. */
  private announceWave() {
    const w = this.world;
    const { sky, night } = THEMES[this.setup.place];
    const [color, alpha] = sky[w.wave];
    this.yard.setNight(night[w.wave]);
    this.stage.daylight.set(sky[w.wave], night[w.wave], w.wave);
    this.buildings.setNight(night[w.wave]);
    this.sky.setFillStyle(color, this.sky.fillAlpha);
    this.tweens.add({ targets: this.sky, fillAlpha: alpha, duration: 1500 });
    const kinds = [...new Set(w.place.waves[w.wave])];
    const count = kinds.length + 1; // the boss comes last, as a dark shape
    const width = Math.max(420, count * 92 + 60);
    const tips = kinds.map((k) => tipFor(k, Object.keys(w.arsenal) as WeaponId[])); // what works well, as far as it is found
    const more = tips.some(Boolean) ? 52 : 0;
    const box = this.add.container(640, 200, [
      panel(this, 0, more / 2, width, 210 + more),
      label(this, 0, -68, TEXT.wave(w.wave + 1, w.waveCount), 42, '#356953'),
      ...kinds.map((k, i) => {
        const img = this.add.image((i - (count - 1) / 2) * 92, 88, k).setOrigin(0.5, 1);
        return img.setScale(Math.min(84 / img.width, 116 / img.height));
      }),
      ...tips.flatMap((id, i) => {
        const x = (i - (count - 1) / 2) * 92;
        return id ? [this.add.circle(x, 118, 24, 0xffe08a).setStrokeStyle(3, COLOR.outline), fit(this.add.image(x, 118, id), 34, 32)] : [];
      }),
      this.add.image(((count - 1) / 2) * 92, 88, w.bossKind).setOrigin(0.5, 1).setTintMode(Phaser.TintModes.FILL).setTint(COLOR.outline).setDisplaySize(92, 96),
      label(this, ((count - 1) / 2) * 92, 50, '?', 44, '#ffffff'),
    ]).setDepth(HUD + 20).setScale(0);
    this.tweens.add({ targets: box, scale: 1, duration: 300, ease: 'Back.out' });
    this.tweens.add({ targets: box, scale: 0, delay: 2300, duration: 200, onComplete: () => box.destroy() });
  }

  private announceBoss(kind: BossKind) {
    this.cardUp = this.time.now + 2900;
    const box = this.add.container(640, 205, [
      panel(this, 0, 0, 640, 230, 0xfff3cf), fit(this.add.image(-205, 0, kind), 190, 200),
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
    const { bottomLeft, bottomRight } = this.hudAt;
    const lines = [[bottomLeft, STICK.x, 470, TEXT.moveHelpTouch], [bottomRight, 1110, 376, TEXT.shootHelpTouch]] as const;
    for (const [corner, x, y, words] of lines) {
      const l = label(this, x, y, words, 25).setStroke('#ffffff', 8);
      corner.add(l);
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
    const shade = this.add.rectangle(0, 0, COVER.w, COVER.h, 0x2d3b2a, 0.45).setInteractive();
    const sound = (channel: Channel, x: number, name: string) => {
      const text = label(this, 0, 0, '', 24);
      const show = () => text.setText(`${name}: ${isOff(channel) ? TEXT.off : TEXT.on}`).setAlpha(isOff(channel) ? 0.5 : 1);
      show();
      return button(this, x, 108, 196, 62, 0xffe08a, [text], () => { toggle(channel); show(); sfx.tap(); });
    };
    const full = canFill(this) ? [button(this, 106, 190, 196, 66, COLOR.cream, [fullIcon(this, -62), label(this, 24, 0, TEXT.fullScreen, 20)], () => { sfx.tap(); toggleFullScreen(this); })] : [];
    const home = button(this, full.length ? -106 : 0, 190, 196, 66, COLOR.cream, [label(this, 0, 0, TEXT.home, 30)], () => this.scene.start('title'));
    const play = button(this, 0, 16, 300, 90, 0xcdeaa8, [label(this, 0, 0, TEXT.resume, 36)], () => this.resumeGame());
    this.pauseBox = this.add.container(640, 360, [
      shade, panel(this, 0, 50, 480, 400), sound('music', -106, TEXT.music), sound('voice', 106, TEXT.voices), label(this, 0, -90, TEXT.paused, 48, '#356953'), play, home, ...full,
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

/** A spot of the yard, that high above the grass. */
const lift = (p: Vec, y: number): Point => ({ x: p.x, y, z: p.y });

/** Remove pictures whose object has left the world. */
function prune(views: Map<number, { destroy(): void }>, alive: { id: number }[]) {
  if (views.size === 0) return;
  const ids = new Set(alive.map((a) => a.id));
  for (const [id, view] of views) if (!ids.has(id)) { view.destroy(); views.delete(id); }
}
