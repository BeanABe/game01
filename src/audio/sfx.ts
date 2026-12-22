// Author: Vu Le Minh
import type { WeaponId } from '../config/tuning';

// Tiny synthesised sounds, so the game ships without audio files.

const KEY = 'phd-muted';
let ctx: AudioContext | null = null;
let muted = false;
try { muted = localStorage.getItem(KEY) === '1'; } catch { /* storage may be blocked */ }

export const isMuted = () => muted;
export function toggleMute() {
  muted = !muted;
  try { localStorage.setItem(KEY, muted ? '1' : '0'); } catch { /* not important */ }
  return muted;
}

/** Browsers allow sound only after a tap or key press. */
export function unlockAudio() {
  try {
    ctx ??= new AudioContext();
    if (ctx.state === 'suspended') void ctx.resume();
  } catch { ctx = null; }
}

function tone(from: number, to: number, time: number, volume = 0.12, type: OscillatorType = 'sine', delay = 0) {
  if (!ctx || muted || ctx.state !== 'running') return;
  const t = ctx.currentTime + delay;
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(from, t);
  osc.frequency.exponentialRampToValueAtTime(to, t + time);
  gain.gain.setValueAtTime(volume, t);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + time);
  osc.connect(gain).connect(ctx.destination);
  osc.start(t);
  osc.stop(t + time);
}

const tune = (notes: number[], step = 0.12) => notes.forEach((n, i) => tone(n, n, step * 2, 0.12, 'triangle', i * step));

export const sfx = {
  attack: (weapon: WeaponId) => {
    if (weapon === 'blaster') tone(900, 380, 0.08, 0.035);
    else if (weapon === 'marble') tone(1100, 900, 0.05, 0.04, 'triangle');
    else if (weapon === 'bubble') tone(420, 900, 0.12, 0.05);
    else if (weapon === 'bow') tone(240, 520, 0.12, 0.09, 'triangle');
    else tone(520, 180, 0.16, 0.08); // whoosh
  },
  tower: (id: 'tower' | 'cannon') => (id === 'tower' ? tone(260, 540, 0.1, 0.05, 'triangle') : tone(140, 60, 0.25, 0.18, 'triangle')),
  boom: () => tone(110, 45, 0.3, 0.2, 'triangle'),
  boss: () => tune([196, 185, 175, 131], 0.22),
  crash: () => { tone(160, 50, 0.35, 0.28, 'triangle'); tone(900, 500, 0.3, 0.05, 'sine', 0.1); },
  splat: () => tone(260, 90, 0.16, 0.14, 'triangle'),
  call: () => tune([392, 523, 392], 0.1),
  ring: () => tone(700, 1300, 0.25, 0.05),
  hit: () => tone(420, 220, 0.09, 0.07),
  pop: () => { tone(200, 700, 0.12, 0.14); tone(900, 1200, 0.1, 0.06, 'sine', 0.08); },
  coin: () => { tone(988, 988, 0.07, 0.07, 'triangle'); tone(1319, 1319, 0.16, 0.07, 'triangle', 0.06); },
  milk: () => tune([523, 659, 784], 0.07),
  gate: () => tone(150, 70, 0.18, 0.25, 'triangle'),
  jump: () => tone(300, 620, 0.2, 0.08),
  steal: () => tone(700, 300, 0.25, 0.08, 'triangle'),
  bump: () => tone(330, 160, 0.2, 0.12, 'triangle'),
  spray: () => tone(1200, 500, 0.15, 0.03),
  tap: () => tone(600, 800, 0.07, 0.1),
  upgrade: () => tune([523, 659, 784, 1047], 0.08),
  clear: () => tune([523, 587, 659, 784, 1047]),
  timeout: () => tune([523, 440, 392], 0.2),
  win: () => tune([523, 523, 659, 784, 659, 784, 1047, 1047], 0.13),
};
