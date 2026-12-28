// Author: Vu Le Minh
// One audio output shared by effects, music and voices, plus the building blocks of the synth.

const KEYS = { all: 'phd-muted', music: 'phd-music-off', voice: 'phd-voice-off' } as const;
export type Channel = keyof typeof KEYS;
const off: Record<Channel, boolean> = { all: false, music: false, voice: false };
for (const c of Object.keys(KEYS) as Channel[]) {
  try { off[c] = localStorage.getItem(KEYS[c]) === '1'; } catch { /* storage may be blocked */ }
}

let ctx: AudioContext | null = null;
let master: GainNode;
let noiseBuffer: AudioBuffer;
let hall: GainNode; // whatever goes in here echoes
let grit: Float32Array<ArrayBuffer>; // the curve that makes a voice rough
const buses = {} as Record<'sfx' | 'music' | 'voice', GainNode>;
const LEVEL = { sfx: 0.9, music: 0.5, voice: 0.55 } as const;

export const isOff = (c: Channel) => off[c];
export function toggle(c: Channel) {
  off[c] = !off[c];
  try { localStorage.setItem(KEYS[c], off[c] ? '1' : '0'); } catch { /* not important */ }
  applyLevels();
  return off[c];
}
function applyLevels() {
  if (!ctx) return;
  const t = ctx.currentTime;
  master.gain.setTargetAtTime(off.all ? 0 : 1, t, 0.02);
  buses.music.gain.cancelScheduledValues(t);
  buses.music.gain.setTargetAtTime(off.music ? 0 : LEVEL.music, t, 0.05);
  buses.voice.gain.setTargetAtTime(off.voice ? 0 : LEVEL.voice, t, 0.02);
}

/** Most browsers allow sound only after a tap or a key press; some allow it at once, so it is worth trying early. */
export function unlockAudio() {
  try {
    if (!ctx) {
      ctx = new AudioContext();
      const limiter = ctx.createDynamicsCompressor(); // many sounds at once must not crackle
      limiter.threshold.value = -14;
      limiter.ratio.value = 8;
      master = ctx.createGain();
      master.connect(limiter).connect(ctx.destination);
      for (const b of ['sfx', 'music', 'voice'] as const) {
        buses[b] = ctx.createGain();
        buses[b].gain.value = LEVEL[b];
        buses[b].connect(master);
      }
      noiseBuffer = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const data = noiseBuffer.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      const [echo, long] = [ctx.createConvolver(), Math.round(ctx.sampleRate * 1.5)];
      echo.buffer = ctx.createBuffer(2, long, ctx.sampleRate);
      for (const side of [0, 1]) {
        const wave = echo.buffer.getChannelData(side);
        for (let i = 0; i < long; i++) wave[i] = (Math.random() * 2 - 1) * (1 - i / long) ** 3.2;
      }
      hall = ctx.createGain();
      hall.gain.value = 0.3;
      hall.connect(echo).connect(buses.sfx);
      grit = new Float32Array(257).map((_, i) => Math.tanh((i / 128 - 1) * 3.2));
      applyLevels();
      const c = ctx;
      document.addEventListener('visibilitychange', () => void (document.hidden ? c.suspend() : c.resume()));
    }
    if (ctx.state !== 'running') void ctx.resume().catch(() => {});
  } catch { ctx = null; }
}

/** For that many seconds music and effects step back, so that a voice stands out. */
export function hush(seconds: number) {
  if (!ctx) return;
  const t = ctx.currentTime;
  for (const [name, part] of [['music', off.music ? 0 : 0.4], ['sfx', 0.6]] as const) {
    const { gain } = buses[name];
    gain.cancelScheduledValues(t);
    gain.setTargetAtTime(LEVEL[name] * part, t, 0.05);
    gain.setTargetAtTime(name === 'music' && off.music ? 0 : LEVEL[name], t + seconds, 0.25);
  }
}

/** The audio context as soon as there is one, even while it is still waking up. */
export const context = () => ctx;
/** The running audio context, or null while sound is not possible. */
export const audio = () => (ctx && ctx.state === 'running' ? ctx : null);
export const bus = (name: keyof typeof buses) => buses[name];

export interface ToneOptions { type?: OscillatorType; at?: number; attack?: number; out?: AudioNode; vibrato?: number }

/** A note that glides from one pitch to another and fades out. */
export function tone(from: number, to: number, time: number, volume = 0.12, o: ToneOptions = {}) {
  const c = audio();
  if (!c || off.all) return;
  const t = o.at ?? c.currentTime;
  const osc = c.createOscillator();
  const gain = c.createGain();
  osc.type = o.type ?? 'sine';
  osc.frequency.setValueAtTime(from, t);
  osc.frequency.exponentialRampToValueAtTime(to, t + time);
  if (o.vibrato) {
    const lfo = c.createOscillator();
    const depth = c.createGain();
    lfo.frequency.value = 9;
    depth.gain.value = o.vibrato;
    lfo.connect(depth).connect(osc.frequency);
    lfo.start(t);
    lfo.stop(t + time);
  }
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(volume, t + (o.attack ?? 0.005));
  gain.gain.exponentialRampToValueAtTime(0.0001, t + time);
  osc.connect(gain).connect(o.out ?? buses.sfx);
  osc.start(t);
  osc.stop(t + time + 0.02);
}

/** Filtered noise: water, wind, crashes. */
export function noise(from: number, to: number, time: number, volume: number, kind: BiquadFilterType = 'bandpass', delay = 0, q = 1.2, out?: AudioNode) {
  const c = audio();
  if (!c || off.all) return;
  const t = c.currentTime + delay;
  const src = c.createBufferSource();
  src.buffer = noiseBuffer;
  const filter = c.createBiquadFilter();
  filter.type = kind;
  filter.Q.value = q;
  filter.frequency.setValueAtTime(from, t);
  filter.frequency.exponentialRampToValueAtTime(to, t + time);
  const gain = c.createGain();
  gain.gain.setValueAtTime(volume, t);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + time);
  src.connect(filter).connect(gain).connect(out ?? buses.sfx);
  src.start(t, Math.random() * 0.4);
  src.stop(t + time + 0.02);
}

/** A cartoon throat: a buzzing tone through a mouth-like filter. `path` lists [seconds, pitch]. */
export function cry(path: [number, number][], mouth: number, volume: number, type: OscillatorType = 'sawtooth') {
  const c = audio();
  if (!c || off.all) return;
  const t = c.currentTime;
  const end = path[path.length - 1][0];
  const osc = c.createOscillator();
  osc.type = type;
  osc.frequency.setValueAtTime(path[0][1], t);
  for (const [s, f] of path.slice(1)) osc.frequency.linearRampToValueAtTime(f, t + s);
  const filter = c.createBiquadFilter();
  filter.type = 'bandpass';
  filter.Q.value = 1.6;
  filter.frequency.setValueAtTime(mouth * 0.6, t);
  filter.frequency.linearRampToValueAtTime(mouth, t + end * 0.4);
  filter.frequency.linearRampToValueAtTime(mouth * 0.5, t + end);
  const gain = c.createGain();
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.linearRampToValueAtTime(volume, t + 0.03);
  gain.gain.setValueAtTime(volume, t + end * 0.6);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + end);
  osc.connect(filter).connect(gain).connect(buses.sfx);
  osc.start(t);
  osc.stop(t + end + 0.02);
}

export interface Throat {
  path: [number, number][]; // [seconds, pitch]
  mouth: [number, number]; // the two tones of the open mouth
  volume: number;
  rough?: number; // how much the voice rattles, 0..1
  rattle?: number; // how fast, in Hz
  breath?: number; // air in the voice
  echo?: number;
  at?: number; // seconds from now
}
/** The throat of a monster: two voices an octave apart that rattle, through a mouth that opens and shuts. */
export function growl({ path, mouth, volume, rough = 0.5, rattle = 27, breath = 0.3, echo = 0.5, at = 0 }: Throat) {
  const c = audio();
  if (!c || off.all) return;
  const t = c.currentTime + at;
  const end = path[path.length - 1][0];
  const stop = t + end + 0.05;
  const gain = (v: number) => { const g = c.createGain(); g.gain.value = v; return g; };

  const drive = gain(0.55);
  const shaper = c.createWaveShaper();
  shaper.curve = grit;
  drive.connect(shaper);
  const shake = c.createOscillator();
  shake.type = 'sawtooth';
  shake.frequency.value = rattle;
  shake.start(t);
  shake.stop(stop);
  for (const [type, k, v] of [['sawtooth', 1, 0.7], ['square', 0.5, 0.5], ['sawtooth', 1.012, 0.4]] as const) {
    const osc = c.createOscillator();
    osc.type = type;
    osc.frequency.setValueAtTime(path[0][1] * k, t);
    for (const [s, f] of path.slice(1)) osc.frequency.linearRampToValueAtTime(f * k, t + s);
    const bend = gain(path[0][1] * k * 0.11 * rough);
    shake.connect(bend).connect(osc.frequency);
    osc.connect(gain(v)).connect(drive);
    osc.start(t);
    osc.stop(stop);
  }
  const air = c.createBufferSource();
  air.buffer = noiseBuffer;
  air.loop = true;
  air.connect(gain(breath * 0.4)).connect(drive);
  air.start(t, Math.random() * 0.5);
  air.stop(stop);

  const flutter = gain(1 - 0.45 * rough); // the volume rattles too
  shake.connect(gain(0.45 * rough)).connect(flutter.gain);
  const env = gain(0.0001);
  env.gain.setValueAtTime(0.0001, t);
  env.gain.exponentialRampToValueAtTime(volume, t + Math.min(0.09, end * 0.25));
  env.gain.setValueAtTime(volume, t + end * 0.55);
  env.gain.exponentialRampToValueAtTime(0.0001, t + end);
  mouth.forEach((f, i) => {
    const tone = c.createBiquadFilter();
    tone.type = 'bandpass';
    tone.Q.value = 2.2 + i * 1.6;
    tone.frequency.setValueAtTime(f * 0.55, t);
    tone.frequency.linearRampToValueAtTime(f, t + end * 0.35);
    tone.frequency.linearRampToValueAtTime(f * 0.6, t + end);
    shaper.connect(tone).connect(gain(i ? 0.8 : 1.5)).connect(flutter);
  });
  flutter.connect(env);
  env.connect(buses.sfx);
  env.connect(gain(echo)).connect(hall);
}

/** The far, thin voice of a ghost: a whistle that slides and trembles, with an echo. */
export function wail(path: [number, number][], volume: number, tremble = 0.025, at = 0) {
  const c = audio();
  if (!c || off.all) return;
  const t = c.currentTime + at;
  const end = path[path.length - 1][0];
  const env = c.createGain();
  env.gain.setValueAtTime(0.0001, t);
  env.gain.exponentialRampToValueAtTime(volume, t + end * 0.3);
  env.gain.setValueAtTime(volume, t + end * 0.55);
  env.gain.exponentialRampToValueAtTime(0.0001, t + end);
  const lfo = c.createOscillator();
  lfo.frequency.value = 5.6;
  lfo.start(t);
  lfo.stop(t + end + 0.05);
  for (const [k, v, type] of [[1, 1, 'sine'], [2.003, 0.22, 'sine'], [1.006, 0.3, 'triangle']] as const) {
    const osc = c.createOscillator();
    osc.type = type;
    osc.frequency.setValueAtTime(path[0][1] * k, t);
    for (const [s, f] of path.slice(1)) osc.frequency.exponentialRampToValueAtTime(f * k, t + s);
    const [depth, part] = [c.createGain(), c.createGain()];
    depth.gain.value = path[0][1] * k * tremble;
    part.gain.value = v;
    lfo.connect(depth).connect(osc.frequency);
    osc.connect(part).connect(env);
    osc.start(t);
    osc.stop(t + end + 0.05);
  }
  env.connect(buses.sfx);
  env.connect(hall);
}

/** A big drum, as on a stage. */
export function drum(volume: number, at = 0, pitch = 62) {
  const now = audio()?.currentTime ?? 0;
  tone(pitch * 2.1, pitch, 0.42, volume, { type: 'triangle', at: now + at });
  tone(pitch * 2.1, pitch, 0.5, volume * 0.6, { at: now + at, out: hall });
  noise(420, 110, 0.12, volume * 0.8, 'lowpass', at);
}
