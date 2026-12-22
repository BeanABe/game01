// Author: Vu Le Minh
// Joint positions inside each doll frame, written by tools/cut_kids.py.
export const DOLL_FRAME = { w: 170, h: 295, feetX: 85, feetY: 290 };

export const DOLLS: Record<string, { left: [number, number]; right: [number, number]; hip: number; top: number }> = {
  'bean-1': { left: [52.2, 148], right: [117, 148], hip: 219, top: 33.5 },
  'bean-2': { left: [62.5, 149.2], right: [111, 149.2], hip: 213, top: 38.5 },
  'bean-3': { left: [60.2, 151], right: [112, 151], hip: 232.2, top: 35.2 },
  'bean-4': { left: [59.5, 149.5], right: [116.2, 149.5], hip: 216.2, top: 38.8 },
  'bean-5': { left: [58.5, 148.2], right: [106.5, 148.2], hip: 212.8, top: 33.8 },
  'be-1': { left: [66.2, 143.8], right: [115.5, 143.8], hip: 210, top: 21.2 },
  'be-2': { left: [61.8, 138.5], right: [109.8, 138.5], hip: 202.5, top: 27 },
  'be-3': { left: [60.2, 138.2], right: [108.8, 138.2], hip: 229.8, top: 26.8 },
  'be-4': { left: [58.5, 135.5], right: [111, 135.5], hip: 229.5, top: 23 },
  'be-5': { left: [63.2, 143.5], right: [106.2, 143.5], hip: 207.2, top: 6 },
};
