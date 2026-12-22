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
  buses.music.gain.setTargetAtTime(off.music ? 0 : LEVEL.music, t, 0.05);
  buses.voice.gain.setTargetAtTime(off.voice ? 0 : LEVEL.voice, t, 0.02);
}

/** Browsers allow sound only after a tap or key press. */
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
      applyLevels();
      const c = ctx;
      document.addEventListener('visibilitychange', () => void (document.hidden ? c.suspend() : c.resume()));
    }
    if (ctx.state === 'suspended') void ctx.resume();
  } catch { ctx = null; }
}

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
