// Author: Vu Le Minh
// Written by tools/cut_parents.py. Pixels in the pictures: where the feet stand, where the arm
// joins the body, the same joint in the arm picture, the weapon's tip measured from the joint,
// and each leg's hip in the body and in its own picture (front = drawn over the body).
export interface ParentArt { feet: number[]; joint: number[]; grip: number[]; tip: number[]; behind: boolean; legs: { hip: number[]; top: number[] }[]; front: boolean }
export const PARENT_ART = {
  shuttle: {"feet": [79.9, 449.2], "joint": [14.4, 199.4], "grip": [118.0, 197.9], "legs": [{"hip": [51.1, 342.2], "top": [42.9, 34.8]}, {"hip": [111.4, 341.1], "top": [17.8, 34.8]}], "front": false, "tip": [-83.2, -152.8], "behind": true},
  sword: {"feet": [101.4, 449.6], "joint": [197.9, 204.6], "grip": [20.7, 189.8], "legs": [{"hip": [57.4, 422.5], "top": [25.9, 34.8]}, {"hip": [142.4, 422.5], "top": [24.1, 34.8]}], "front": false, "tip": [39.2, -183.5], "behind": false},
  laser: {"feet": [94.3, 449.9], "joint": [176.5, 196.1], "grip": [13.7, 110.3], "legs": [{"hip": [69.6, 296.4], "top": [45.1, 34.8]}, {"hip": [117.3, 296.4], "top": [22.9, 34.8]}], "front": false, "tip": [54.8, -96.2], "behind": true},
  pan: {"feet": [81.0, 447.3], "joint": [18.9, 212.4], "grip": [122.5, 162.1], "legs": [{"hip": [49.6, 358.5], "top": [40.0, 34.8]}, {"hip": [115.1, 357.8], "top": [24.1, 34.8]}], "front": false, "tip": [-74.7, -109.9], "behind": false},
  fire: {"feet": [122.5, 447.3], "joint": [237.9, 206.8], "grip": [38.5, 169.1], "legs": [{"hip": [97.7, 336.0], "top": [46.6, 8.9]}, {"hip": [152.8, 336.0], "top": [31.4, 8.9]}], "front": true, "tip": [8.5, -108.0], "behind": false},
  ice: {"feet": [117.7, 447.3], "joint": [232.4, 206.8], "grip": [37.7, 139.5], "legs": [{"hip": [90.3, 353.4], "top": [33.3, 34.8]}, {"hip": [149.1, 354.5], "top": [25.2, 34.8]}], "front": false, "tip": [17.4, -100.6], "behind": false},
} satisfies Record<string, ParentArt>;
