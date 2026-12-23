// Author: Vu Le Minh
// Written by tools/cut_parents.py. Pixels in the pictures: where the feet stand, where the arm
// joins the body, the same joint in the arm picture, and the weapon's tip measured from the joint.
export interface ParentArt { feet: number[]; joint: number[]; grip: number[]; tip: number[]; behind: boolean }
export const PARENT_ART = {
  shuttle: {"feet": [79.9, 449.2], "joint": [14.4, 199.4], "grip": [118.0, 197.9], "tip": [-83.2, -152.8], "behind": true},
  sword: {"feet": [101.4, 449.6], "joint": [197.9, 204.6], "grip": [20.7, 189.8], "tip": [39.2, -183.5], "behind": false},
  laser: {"feet": [94.3, 449.9], "joint": [176.5, 196.1], "grip": [13.7, 110.3], "tip": [54.8, -96.2], "behind": true},
  pan: {"feet": [81.0, 447.3], "joint": [18.9, 212.4], "grip": [122.5, 162.1], "tip": [-74.7, -109.9], "behind": false},
  fire: {"feet": [122.5, 447.3], "joint": [237.9, 206.8], "grip": [38.5, 169.1], "tip": [8.5, -108.0], "behind": false},
  ice: {"feet": [117.7, 447.3], "joint": [232.4, 206.8], "grip": [37.7, 139.5], "tip": [17.4, -100.6], "behind": false},
} satisfies Record<string, ParentArt>;
