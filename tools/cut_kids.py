"""Turn the outfit sheets into jointed paper dolls.

Author: Vu Le Minh

The artwork shows each outfit in one pose, waving. For every outfit this script
writes a full picture for the menus and a strip of five parts for the game:
body, left leg, right leg, arm, cape (empty for most outfits). The painted arms are cut away along the seams
listed in OUTFITS, the cut is outlined again, and a plain arm in the sleeve
colour is drawn so the game can point it at whatever the kid is holding.

Usage:  python tools/cut_kids.py [path/to/Origins]
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from cut_assets import OUT, SRC, border, pale, reachable

FRAME = (680, 1180)  # working frame; the feet stand at (340, 1160)
FEET = (340, 1160)
SCALE = 0.25

# Coordinates are pixels inside each figure's bounding box.
#   box: the figure on its sheet      neck: above this line everything is head
#   head: x limits of the head        torso: body below the neck, without arms
#   hip: legs start here              gap: line between the legs
#   legs: x limits of the legs        sleeve: "long" or "short"
#   arm: where to sample the sleeve colour
OUTFITS = {
    "bean-1": dict(sheet="boy_cos", box=(53, 258, 654, 1285), neck=400, head=(90, 478), hip=722, legs=(100, 490),
                   torso=[(140, 395), (150, 440), (195, 480), (205, 560), (176, 620), (172, 700), (185, 730), (437, 730),
                          (441, 640), (437, 540), (425, 470), (435, 395)],
                   gap=[(312, 700), (300, 1040)], sleeve="long", arm=(120, 560)),
    "bean-2": dict(sheet="boy_cos", box=(651, 276, 1161, 1283), neck=385, head=(15, 390), hip=678, legs=(84, 395),
                   torso=[(150, 380), (118, 420), (108, 470), (108, 540), (93, 660), (98, 686), (336, 686), (330, 540),
                          (322, 440), (290, 400), (270, 380)],
                   gap=[(215, 660), (215, 1010)], sleeve="short", arm=(75, 480)),
    "bean-3": dict(sheet="boy_cos", box=(1086, 259, 1635, 1279), neck=405, head=(70, 480), hip=768, legs=(95, 455),
                   torso=[(140, 400), (165, 435), (160, 540), (145, 640), (120, 700), (112, 778), (275, 790), (440, 778),
                          (435, 700), (410, 640), (395, 540), (390, 435), (415, 400)],
                   gap=[(277, 760), (277, 1025)], sleeve="long", arm=(110, 560)),
    "bean-4": dict(sheet="boy_cos", box=(1649, 278, 2156, 1284), neck=385, head=(35, 412), hip=690, legs=(20, 425),
                   torso=[(105, 380), (105, 430), (100, 520), (95, 620), (90, 702), (337, 702), (345, 620), (350, 520),
                          (355, 430), (355, 380)],
                   gap=[(222, 680), (226, 1010)], sleeve="long", arm=(40, 510),
                   left=[(92, 680), (97, 800), (90, 880), (20, 900), (20, 1010), (215, 1010), (192, 900), (226, 745), (226, 680)],
                   right=[(226, 680), (226, 745), (266, 890), (255, 1010), (420, 1010), (405, 890), (362, 880), (347, 780), (338, 680)],
                   patch=[(285, 545), (352, 545), (352, 655), (285, 655)], cape=True),
    "bean-5": dict(sheet="boy_cos", box=(2086, 258, 2568, 1284), neck=400, head=(80, 480), hip=696, legs=(120, 482),
                   torso=[(210, 395), (190, 430), (180, 470), (182, 580), (168, 690), (290, 704), (400, 692), (406, 600),
                          (400, 470), (385, 430), (355, 395)],
                   gap=[(300, 680), (300, 1030)], sleeve="short", arm=(155, 500)),
    "be-1": dict(sheet="girl_cos", box=(55, 248, 640, 1324), neck=432, head=(70, 468), hip=735, legs=(110, 440),
                 torso=[(150, 425), (185, 470), (195, 560), (167, 650), (157, 700), (165, 747), (410, 747), (418, 690),
                        (410, 560), (402, 480), (420, 425)],
                 gap=[(302, 730), (298, 770), (252, 960), (252, 1080)], sleeve="long", arm=(120, 590)),
    "be-2": dict(sheet="girl_cos", box=(641, 260, 1073, 1313), neck=388, head=(10, 420), hip=682, legs=(50, 390),
                 torso=[(110, 380), (108, 440), (112, 560), (95, 640), (92, 692), (345, 692), (342, 640), (325, 560),
                        (328, 440), (325, 380)],
                 gap=[(216, 670), (216, 1055)], sleeve="long", arm=(60, 570)),
    "be-3": dict(sheet="girl_cos", box=(1135, 260, 1578, 1314), neck=388, head=(10, 420), hip=792, legs=(80, 370),
                 torso=[(110, 380), (108, 450), (115, 560), (102, 620), (92, 690), (72, 720), (50, 785), (60, 803),
                        (225, 815), (385, 800), (390, 785), (366, 720), (350, 690), (340, 620), (325, 560), (330, 450), (330, 380)],
                 gap=[(222, 780), (222, 1055)], sleeve="long", arm=(60, 570)),
    "be-4": dict(sheet="girl_cos", box=(1624, 244, 2108, 1313), neck=392, head=(40, 445), hip=806, legs=(80, 405),
                 torso=[(120, 385), (140, 450), (122, 560), (108, 640), (88, 700), (72, 805), (240, 822), (412, 805),
                        (396, 700), (374, 640), (360, 560), (345, 450), (365, 385)],
                 gap=[(238, 790), (238, 1070)], sleeve="long", arm=(80, 560)),
    "be-5": dict(sheet="girl_cos", box=(2154, 176, 2588, 1313), neck=492, head=(20, 415), hip=785, legs=(30, 400),
                 torso=[(100, 485), (115, 520), (118, 600), (98, 690), (84, 790), (90, 802), (350, 802), (352, 790),
                        (338, 690), (312, 600), (315, 520), (330, 485)],
                 gap=[(217, 770), (217, 1140)], sleeve="long", arm=(70, 620)),
}
SKIN = (253, 200, 152)
SKIN_LINE = (110, 48, 34)


def polygon(shape, points):
    im = Image.new("1", (shape[1], shape[0]))
    ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
    return np.asarray(im)


def largest(mask):
    labels, n = ndi.label(mask)
    return labels == (int(np.argmax(ndi.sum(mask, labels, range(1, n + 1)))) + 1)


def outlined(rgb, part, whole, colour, width=9):
    """Paint an outline where a part was separated from the rest of the figure."""
    rest = whole & ~part
    near = ndi.distance_transform_edt(~rest) <= width
    out = rgb.copy()
    out[part & near] = colour
    return out


def place(rgb, mask, dx, dy):
    """Put a part into the shared frame, premultiplied so shrinking keeps clean edges."""
    mask = ndi.binary_erosion(mask, iterations=2)
    a = mask.astype(np.float32)[..., None]
    im = Image.fromarray(np.dstack([rgb * a, a * 255]).astype(np.uint8), "RGBa")
    frame = Image.new("RGBa", FRAME)
    frame.paste(im, (dx, dy))
    return frame


def with_thigh(rgb, part, top, height=110, take=26, line=(74, 53, 40)):
    """Grow a leg upwards behind the clothes, so no gap opens at the hip when it swings.

    The rows just under the cut can hold bits of the hem, so they are painted over as well.
    """
    row = top + take
    xs = np.where(part[row:row + 6].any(0))[0]
    x0, x1 = int(xs.min()), int(xs.max())
    inner = rgb[row:row + 14, x0 + 12:x1 - 11][part[row:row + 14, x0 + 12:x1 - 11]]
    im = Image.fromarray(rgb)
    shape = Image.new("1", im.size)
    box = (x0, row - height, x1, row + 40)
    ImageDraw.Draw(shape).rounded_rectangle(box, (x1 - x0) // 2 - 1, fill=1)
    ImageDraw.Draw(im).rounded_rectangle(box, (x1 - x0) // 2 - 1, fill=tuple(int(v) for v in np.median(inner, 0)), outline=line, width=8)
    above = np.arange(rgb.shape[0])[:, None] < row
    grown = np.where((above & np.asarray(shape))[..., None], np.asarray(im), rgb)
    return grown, (part & ~above) | (above & np.asarray(shape))


def draw_arm(sleeve, line, short):
    """An arm pointing right from a shoulder at (60, 60)."""
    im = Image.new("RGBA", FRAME)
    d = ImageDraw.Draw(im)

    def limb(x0, x1, r, fill, edge):
        d.rounded_rectangle((x0 - 8, 60 - r - 8, x1 + 8, 60 + r + 8), r + 8, fill=edge)
        d.rounded_rectangle((x0, 60 - r, x1, 60 + r), r, fill=fill)

    limb(200, 268, 29, SKIN, SKIN_LINE)  # hand
    limb(222, 250, 11, SKIN, SKIN_LINE)
    d.ellipse((216, 40, 260, 80), fill=SKIN)
    if short:
        limb(60, 226, 24, SKIN, SKIN_LINE)
        d.rounded_rectangle((190, 38, 240, 82), 20, fill=SKIN)
        limb(28, 135, 37, sleeve, line)
    else:
        limb(28, 212, 36, sleeve, line)
        d.line((184, 28, 184, 92), fill=line, width=7)
    return im.convert("RGBa")


def make(name):
    o = OUTFITS[name]
    x0, y0, x1, y1 = o["box"]
    sheet = np.asarray(Image.open(SRC / "Chars" / f"{o['sheet']}.jpeg").convert("RGB"))
    window = (slice(y0 - 6, y1 + 6), slice(max(0, x0 - 6), x1 + 6))
    rgb = sheet[window]
    ox, oy = x0 - max(0, x0 - 6), 6
    solid = ~reachable(pale(rgb), border(rgb.shape[:2]))
    solid = largest(solid)
    shift = lambda pts: [(x + ox, y + oy) for x, y in pts]
    h, w = solid.shape
    yy, xx = np.mgrid[0:h, 0:w]

    # Full picture for menus.
    full = ndi.binary_erosion(solid, iterations=2)
    a = full.astype(np.float32)[..., None]
    pic = Image.fromarray(np.dstack([rgb * a, a * 255]).astype(np.uint8), "RGBa")
    pic.resize((round(w * 400 / h), 400), Image.LANCZOS).convert("RGBA").save(OUT / f"{name}.png", optimize=True)

    ax, ay = o["arm"]
    sample = rgb[ay + oy - 8:ay + oy + 8, ax + ox - 8:ax + ox + 8].reshape(-1, 3)
    sleeve = tuple(int(v) for v in np.median(sample, 0))
    line = tuple(int(v * 0.42) for v in sleeve)

    art = rgb.copy()
    if "patch" in o:  # a hand painted over the front of the clothes
        art[polygon(solid.shape, shift(o["patch"])) & solid] = sleeve
    head = (yy < o["neck"] + oy) & (xx >= o["head"][0] + ox) & (xx < o["head"][1] + ox)
    body = solid & (head | polygon(solid.shape, shift(o["torso"])))
    body = largest(body)
    torso_only = body & (yy > o["neck"] + oy - 6)
    seam = solid & ~body & (yy < o["hip"] + oy + 25)
    body_art = outlined(art, torso_only, torso_only | seam, line)
    body_art[~torso_only] = art[~torso_only]

    gap = shift(o["gap"])
    side = np.interp(yy[:, 0], [p[1] for p in gap], [p[0] for p in gap])[:, None]
    beside = (xx < o["legs"][0] + ox) | (xx > o["legs"][1] + ox)  # hanging hands
    below = largest(solid & (yy > o["hip"] + oy) & ~(beside & (yy < o["hip"] + oy + 100)))
    if "left" in o:
        left = solid & polygon(solid.shape, shift(o["left"]))
        right = solid & polygon(solid.shape, shift(o["right"]))
    else:
        left, right = below & (xx < side), below & (xx >= side)
    leg_line = (74, 53, 40)
    left_art = outlined(art, left, left | right, leg_line, 6)
    right_art = outlined(art, right, left | right, leg_line, 6)
    cut_at = max(int(np.where(left)[0].min()), int(np.where(right)[0].min()))
    left_art, left = with_thigh(left_art, left, cut_at)
    right_art, right = with_thigh(right_art, right, cut_at)

    feet = np.where(left | right)
    dx = FEET[0] - (int(feet[1].min()) + int(feet[1].max())) // 2
    dy = FEET[1] - int(feet[0].max())
    body_im = place(body_art, body, dx, dy)
    cape = Image.new("RGBA", FRAME)
    if o.get("cape"):
        d = ImageDraw.Draw(cape)
        pts = [(x + dx + ox, y + dy + oy) for x, y in
               [(110, 420), (40, 640), (5, 800), (60, 785), (120, 830), (222, 805), (325, 830), (390, 785), (450, 800), (410, 640), (345, 420)]]
        d.polygon(pts, fill=(206, 52, 48))
        d.line(pts + [pts[0]], fill=(110, 22, 26), width=10, joint="curve")
    parts = [body_im, place(left_art, left, dx, dy), place(right_art, right, dx, dy), draw_arm(sleeve, line, o["sleeve"] == "short"), cape.convert("RGBa")]
    fw, fh = round(FRAME[0] * SCALE), round(FRAME[1] * SCALE)
    strip = Image.new("RGBA", (fw * len(parts), fh))
    for i, part in enumerate(parts):
        strip.paste(part.resize((fw, fh), Image.LANCZOS).convert("RGBA"), (i * fw, 0))
    strip.save(OUT / f"{name}-parts.png", optimize=True)

    # Joint positions in frame pixels, for src/config/dolls.ts.
    j = lambda x, y: (round((x + ox + dx) * SCALE, 1), round((y + oy + dy) * SCALE, 1))
    t = o["torso"]
    shoulder_y = o["neck"] + 58
    lx = min(p[0] for p in t if p[1] < shoulder_y + 120 and p[1] > o["neck"] + 20) + 14
    rx = max(p[0] for p in t if p[1] < shoulder_y + 120 and p[1] > o["neck"] + 20) - 14
    return name, dict(left=j(lx, shoulder_y), right=j(rx, shoulder_y), hip=j(0, o["hip"] + 20)[1],
                      top=j(0, 0)[1])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=5) as pool:
        joints = dict(pool.map(make, OUTFITS))
    lines = ["// Author: Vu Le Minh", "// Joint positions inside each doll frame, written by tools/cut_kids.py.",
             f"export const DOLL_FRAME = {{ w: {round(FRAME[0] * SCALE)}, h: {round(FRAME[1] * SCALE)}, feetX: {FEET[0] * SCALE:g}, feetY: {FEET[1] * SCALE:g} }};", "",
             "export const DOLLS: Record<string, { left: [number, number]; right: [number, number]; hip: number; top: number }> = {"]
    for name, v in joints.items():
        lines.append(f"  '{name}': {{ left: [{v['left'][0]:g}, {v['left'][1]:g}], right: [{v['right'][0]:g}, {v['right'][1]:g}], hip: {v['hip']:g}, top: {v['top']:g} }},")
    lines += ["};", ""]
    (OUT.parent.parent / "src" / "config" / "dolls.ts").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines[5:-2]))
