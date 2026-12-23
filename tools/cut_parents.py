"""Cut Mom and Dad out of the original artwork, with the weapon arm as its own picture.

Author: Vu Le Minh

Each parent becomes four pictures: the body, two legs, and the arm (or hand) with the weapon,
which turns around a joint in the game. Also writes src/config/parents.ts.

Usage:  python tools/cut_parents.py [path/to/Origins]
Needs:  Pillow, numpy, scipy.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Origins"
sys.argv = sys.argv[:1]
from cut_assets import border, pale, reachable  # noqa: E402

OUT = ROOT / "public" / "assets"
SCALE = 0.37

# All points are pixels of the sheet.
#   box: the part of the sheet; arm: outline of the moving part; pivot: the joint it turns around
#   joint: radius around the pivot that both pictures keep, so no gap opens when the arm turns
#   sleeve: (colour, radius) of a round end hidden under the sleeve; then the arm is drawn behind the body
#   glow: painted light to remove, as (box, darkest channel must be above this)
#   gap: a point where paper shows between an arm and the body
#   patch: (polygon, colour, edge) painted on the body where the weapon used to be; edge = points of a new outline
FORMS = {
    "shuttle": dict(sheet="dad", box=(100, 130, 1010, 1400), pivot=(437, 703), sleeve=((240, 165, 120), 44), feet=(614, 1378), tip=(212, 290),
                    arm=[(100, 130), (420, 130), (400, 640), (396, 660), (402, 672), (460, 744), (420, 800), (250, 800), (100, 700)]),
    "sword": dict(sheet="dad", box=(1060, 130, 1765, 1400), pivot=(1606, 716), joint=46, feet=(1345, 1378), tip=(1712, 220),
                  arm=[(1765, 130), (1690, 180), (1560, 610), (1567, 665), (1555, 735), (1575, 750), (1550, 800), (1556, 832), (1600, 836), (1620, 770), (1665, 770), (1765, 700)],
                  patch=([(1575, 745), (1545, 830), (1592, 850), (1622, 768), (1600, 745)], (35, 46, 78), [(1626, 760), (1612, 810), (1594, 850)])),
    "laser": dict(sheet="dad", box=(1820, 130, 2640, 1400), pivot=(2312, 692), sleeve=((240, 165, 120), 38), feet=(2090, 1378), tip=(2460, 432),
                  glow=((2230, 280, 2640, 620), 95),
                  arm=[(2640, 130), (2250, 300), (2250, 590), (2293, 640), (2291, 655), (2296, 680), (2312, 712), (2330, 734), (2420, 700), (2640, 640)]),
    "pan": dict(sheet="mom", gap=(757, 746), box=(110, 130, 905, 1400), pivot=(462, 727), joint=52, feet=(630, 1362), tip=(260, 430),
                arm=[(110, 130), (400, 260), (400, 560), (434, 676), (470, 740), (486, 790), (400, 830), (110, 800)]),
    "fire": dict(sheet="mom", gap=(1562, 850), box=(985, 130, 1764, 1400), pivot=(1642, 712), joint=44, feet=(1330, 1362), tip=(1665, 420),
                 glow=((1520, 200, 1764, 620), 125),
                 arm=[(1764, 130), (1540, 200), (1540, 480), (1608, 560), (1606, 660), (1590, 700), (1592, 758), (1596, 800), (1592, 860), (1574, 930),
                      (1572, 1030), (1562, 1110), (1552, 1230), (1530, 1340), (1590, 1360), (1764, 1000)], edge=True),
    "ice": dict(sheet="mom", box=(1764, 130, 2600, 1400), pivot=(2400, 712), joint=52, feet=(2090, 1362), tip=(2447, 440),
                glow=((2300, 260, 2600, 640), 150),
                arm=[(2600, 130), (2300, 300), (2300, 520), (2390, 600), (2385, 660), (2372, 690), (2378, 735), (2382, 765), (2364, 828), (2334, 1040), (2316, 1140),
                     (2286, 1260), (2280, 1362), (2330, 1362), (2600, 900)],
                patch=([(2374, 745), (2372, 812), (2410, 804), (2420, 770), (2420, 745)], (201, 207, 230), [(2372, 815), (2396, 810), (2412, 798), (2422, 772)])),
}
# Legs: outline of the left and of the right one, and the colour that continues behind the clothes.
# Without a colour the legs are drawn in front of the body, because the cape hangs behind them.
LEGS = {
    "shuttle": ([(475, 1061), (614, 1089), (629, 1089), (629, 1409), (397, 1409), (397, 1061)], [(645, 1089), (767, 1056), (835, 1056), (835, 1409), (637, 1409)], (244, 170, 125)),
    "sword": ([(1177, 1278), (1271, 1308), (1294, 1308), (1294, 1404), (1143, 1404), (1143, 1303)], [(1377, 1308), (1398, 1307), (1505, 1274), (1565, 1303), (1565, 1404), (1377, 1404)], (248, 248, 250)),
    "laser": ([(1878, 939), (2090, 939), (2090, 1409), (1878, 1409)], [(2090, 939), (2317, 939), (2317, 1409), (2090, 1409)], (70, 76, 92)),
    "pan": ([(417, 1092), (626, 1110), (626, 1398), (417, 1398)], [(631, 1110), (753, 1096), (824, 1096), (824, 1398), (631, 1398)], (52, 82, 122)),
    "fire": ([(1188, 1050), (1299, 1066), (1339, 1037), (1339, 1148), (1321, 1169), (1321, 1388), (1137, 1388), (1137, 1125), (1188, 1125)], [(1339, 1037), (1432, 1066), (1486, 1044), (1486, 1125), (1515, 1132), (1515, 1388), (1327, 1388), (1327, 1158), (1339, 1148)], None),
    "ice": ([(1941, 1081), (2095, 1102), (2095, 1388), (1899, 1388), (1899, 1117)], [(2100, 1102), (2244, 1085), (2285, 1117), (2285, 1388), (2100, 1388)], (55, 72, 100)),
}
CAPE = (150, 44, 54)
SHUTTLECOCK = (850, 180, 1010, 350)
OUTLINE = (52, 30, 28)


def polygon(size, points, offset):
    im = Image.new("1", size)
    ImageDraw.Draw(im).polygon([(x - offset[0], y - offset[1]) for x, y in points], fill=1)
    return np.asarray(im)


def biggest(mask):
    labels, n = ndi.label(mask)
    return labels == (int(np.argmax(ndi.sum(mask, labels, range(1, n + 1)))) + 1)


def solid_part(rgb, glow=None, offset=(0, 0), gap=None):
    air = pale(rgb)
    if glow:
        (x0, y0, x1, y1), floor = glow
        part = np.zeros(air.shape, bool)
        part[y0 - offset[1]:y1 - offset[1], x0 - offset[0]:x1 - offset[0]] = True
        air |= part & (rgb.min(2) > floor) & (rgb.max(2) > 200)
    seeds = border(air.shape)
    if gap:
        assert air[gap[1] - offset[1], gap[0] - offset[0]], f"no paper at {gap}"
        seeds[gap[1] - offset[1], gap[0] - offset[0]] = True
    solid = ~reachable(air, seeds)
    return ndi.binary_erosion(biggest(solid), iterations=2)


def save(rgb, alpha, name):
    """Returns the top left corner of the picture inside `rgb`."""
    ys, xs = np.where(alpha > 0)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    a = alpha.astype(np.float32)[..., None]
    im = Image.fromarray(np.dstack([rgb * a, a * 255]).astype(np.uint8), "RGBa").crop(box)
    im = im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS).convert("RGBA")
    im.save(OUT / f"{name}.png", optimize=True)
    print(name, im.size)
    return box[:2], im.size


def cut(key, f):
    x0, y0, x1, y1 = f["box"]
    rgb = np.asarray(Image.open(SRC / "Chars" / f"{f['sheet']}.jpeg").convert("RGB").crop(f["box"])).copy()
    size = (x1 - x0, y1 - y0)
    solid = solid_part(rgb, f.get("glow"), (x0, y0), f.get("gap"))
    region = polygon(size, f["arm"], (x0, y0))
    yy, xx = np.mgrid[:size[1], :size[0]]
    from_pivot = np.hypot(xx - (f["pivot"][0] - x0), yy - (f["pivot"][1] - y0))
    arm, body = solid & region, solid & ~region
    arm_rgb, body_rgb = rgb.copy(), rgb.copy()
    if "sleeve" in f:
        color, radius = f["sleeve"]
        disc = (from_pivot < radius) & ~arm & body
        arm_rgb[disc] = color
        arm |= disc
    else:
        joint = solid & (from_pivot < f["joint"])
        arm |= joint
        body |= joint
        # Drop crumbs that the cut leaves on the wrong side.
        arm = biggest(arm)
    body = biggest(body)
    if f.get("edge"):  # the cape gets a new outline where the staff covered it
        rim = body & ndi.binary_dilation(solid & ~body, iterations=7) & (from_pivot > f["joint"])
        body_rgb[rim] = OUTLINE
    if "patch" in f:
        points, color, line = f["patch"]
        im = Image.fromarray(body_rgb)
        d = ImageDraw.Draw(im)
        shape = polygon(size, points, (x0, y0)) & ~body
        keep = body_rgb.copy()
        body_rgb[shape] = color
        im = Image.fromarray(body_rgb)
        ImageDraw.Draw(im).line([(x - x0, y - y0) for x, y in line], fill=OUTLINE, width=8, joint="curve")
        stroke = np.asarray(im) != body_rgb
        body_rgb = np.asarray(im).copy()
        body = body | shape | (stroke.any(2))
        body_rgb[(from_pivot < f["joint"]) & solid] = keep[(from_pivot < f["joint"]) & solid]
    arm_alpha = arm.astype(np.float32)
    if key == "shuttle":  # look through the strings of the racket
        air = np.abs(rgb.astype(int) - rgb[4, 4].astype(int)).max(2) < 22
        arm_alpha[air & (yy < 430 - y0 + 0)] = 0.35
        arm_alpha *= arm
    legs = []
    *shapes, color = LEGS[key]
    for side, points in zip("lr", shapes):
        leg = biggest(solid & polygon(size, points, (x0, y0)))
        leg_rgb = rgb.copy()
        ys, xs = np.where(leg)
        top = int(ys.min())
        body &= ~leg
        rows = np.where(leg[top + 30])[0]
        a, b = int(rows.min()), int(rows.max())
        pivot = ((a + b) // 2, top + 24)
        if color:  # a round thigh hidden behind the clothes
            im = Image.fromarray(leg_rgb)
            shape = Image.new("1", size)
            thigh = (a, top - 70, b, top + 60)
            ImageDraw.Draw(shape).rounded_rectangle(thigh, (b - a) // 2 - 1, fill=1)
            ImageDraw.Draw(im).rounded_rectangle(thigh, (b - a) // 2 - 1, fill=color, outline=OUTLINE, width=8)
            add = np.asarray(shape) & (yy < top + 30) & ~leg
            leg_rgb[add] = np.asarray(im)[add]
            leg = leg | add
        else:  # the cape shows where the leg was
            low = 1160 - y0
            hole = polygon(size, points, (x0, y0)) & solid & (yy < low)
            body_rgb[hole] = CAPE
            body |= hole
        at, _ = save(leg_rgb, leg.astype(np.float32), f"parent-{key}-leg-{side}")
        legs.append((pivot, at))
    body = biggest(body)
    body_at, _ = save(body_rgb, body.astype(np.float32), f"parent-{key}")
    arm_at, arm_size = save(arm_rgb, arm_alpha, f"parent-{key}-arm")
    to = lambda p, at: [round((p[0] - x0 - at[0]) * SCALE, 1), round((p[1] - y0 - at[1]) * SCALE, 1)]  # noqa: E731
    return dict(feet=to(f["feet"], body_at), joint=to(f["pivot"], body_at), grip=to(f["pivot"], arm_at),
                legs=[dict(hip=to((px + x0, py + y0), body_at), top=to((px + x0, py + y0), at)) for (px, py), at in legs], front=color is None,
                tip=[round((f["tip"][i] - f["pivot"][i]) * SCALE, 1) for i in (0, 1)], behind="sleeve" in f)


if __name__ == "__main__":
    found = {key: cut(key, f) for key, f in FORMS.items()}
    cock = np.asarray(Image.open(SRC / "Chars" / "dad.jpeg").convert("RGB").crop(SHUTTLECOCK))
    save(cock, solid_part(cock).astype(np.float32), "shuttlecock")
    lines = ",\n".join(f"  {k}: {json.dumps(v)}" for k, v in found.items())
    (ROOT / "src/config/parents.ts").write_text(
        "// Author: Vu Le Minh\n// Written by tools/cut_parents.py. Pixels in the pictures: where the feet stand, where the arm\n"
        "// joins the body, the same joint in the arm picture, the weapon's tip measured from the joint,\n// and each leg's hip in the body and in its own picture (front = drawn over the body).\n"
        "export interface ParentArt { feet: number[]; joint: number[]; grip: number[]; tip: number[]; behind: boolean; legs: { hip: number[]; top: number[] }[]; front: boolean }\n"
        f"export const PARENT_ART = {{\n{lines},\n}} satisfies Record<string, ParentArt>;\n", encoding="utf-8", newline="\n")
