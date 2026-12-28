# Author: Vu Le Minh
"""Bean and his little sister Be, each in five outfits."""
from kit import blob, hoop, oval, patch
from people import *  # noqa: F403

GREY, GREY_TOP = '#8d95a5', '#a3a9b6'
BE = Build(size=0.95)  # Be is a little smaller


def bean(n, title, hat=False, **pieces):
    top = {'Head': head(), 'Face': face(), 'Glasses': glasses(), 'Hair': hair_short(hat=hat)}
    return person(f'bean-{n}', f'Bean, {title}', {**top, **pieces, 'Hands': hands()})


def be(n, title, hat=False, hood=False, **pieces):
    top = {'Head': head(), 'Face': face(brow=0.006, eye=(0.022, 0.034)), 'Hair': hair_long(hat=hat, hood=hood)}
    return person(f'be-{n}', f'Be, {title}', {**top, **pieces, 'Hands': hands()}, BE)


def bean_1():
    c = '#41785d'
    return bean(1, 'green jacket', True, Cap=cap('#fbfaf8', '#43444f'), Jacket=shirt(c, '#2f5a49') + sleeves(c, '#2f5a49') + hood_down(c) + zipper('#244639') + pockets('#244639'),
                Shirt=undershirt(), Backpack=backpack('#bb9ce0', '#9a79c6'), Trousers=trousers('#d9c08d'), Shoes=shoes(GREY, GREY_TOP))


def bean_2():
    c, navy = '#2f7fdb', '#24427c'
    panel = lambda x, y, z: WHITE if abs(x) > 0.112 and z < 0.6 else c
    badge = [patch((0.06, 0.585), oval(0.02, 0.023, 3), body_y, WHITE, 'spine', 0.003, 3, 16)]
    return bean(2, 'football kit', Shirt=[*shirt(panel), *collar(WHITE), *badge, *short_sleeves(c, WHITE)], Arms=bare_arms(), Shorts=shorts(navy, trim='#5b8fe0'),
                Legs=bare_legs(), Socks=socks(WHITE, c), Shoes=shoes('#2f6fd0'))


def raincoat(c, dark, button, toggles=False):
    parts = shirt(c) + coat_skirt(c) + sleeves(c, dark) + [on_chest([(0, 0.4 + 0.06 * i, 0.0045) for i in range(5)], dark, waist)]
    for z in (0.46, 0.54, 0.62):
        parts.append(blob((0.022, body_y(0.022, z) - 0.004, z), (0.011, 0.006, 0.011), button, waist, seg=12, rows=8, outline=0.5))
    for k in (1, -1):
        parts.append(patch((0.088 * k, 0.4), oval(0.036, 0.03, 5), lambda x, z: body_y(x, max(z, 0.42)) - 0.012, dark, 'hips', 0.004, 4, 24))
        parts.append(patch((0.088 * k, 0.396), oval(0.032, 0.024, 5), lambda x, z: body_y(x, max(z, 0.42)) - 0.012, c, 'hips', 0.0065, 4, 24))
    return parts


def bean_3():
    c, dark = '#fbd02f', '#e0ab1c'
    return bean(3, 'yellow raincoat', True, Hood=hood_up(c, dark), Raincoat=raincoat(c, dark, '#fff1b0'), Shorts=shorts('#3b4660'), Legs=bare_legs(), Boots=boots('#4fa24b', '#6bbb5f'))


def bean_4():
    c = '#2f4a86'
    badge = [patch((0.062, 0.575), star_shape(0.032), body_y, '#ffd34a', 'spine', 0.003, 4, 40)]
    return bean(4, 'hero cape', Hoodie=shirt(c, '#253a6b') + sleeves(c, '#253a6b') + hood_down('#c93a3a') + belly_pocket('#1d2f59') + strings('#f4efe4') + badge, Shirt=undershirt(c),
                Cape=cape('#d64545'), Trousers=trousers('#cfae78'), Shoes=shoes('#d64545'))


def bean_5():
    c, sand = '#5fb0e2', '#c9a973'
    flaps = [blob((0.158 * k, 0, 0.285), (0.012, 0.035, 0.032), '#b7955f', f'legUp{s}', 4, 14, 10, outline=0.8) for k, s in SIDES]
    return bean(5, 'summer', True, Cap=cap('#fbfaf8', '#43444f'), Shirt=shirt(c) + collar('#4a98c9') + short_sleeves(c, '#4a98c9'), Arms=bare_arms(), Shorts=shorts(sand, 0.205, '#b7955f') + flaps,
                Legs=bare_legs(), Socks=socks('#f4f4f4', high=0.12), Shoes=shoes(GREY, GREY_TOP))


PINK, PINK_IN, ROSE = '#fbb6c6', '#ec94aa', '#ee8ba2'


def be_1():
    return be(1, 'pink jacket', True, Cap=cap(PINK, PINK, WHITE), Jacket=shirt(PINK, PINK_IN) + sleeves(PINK, PINK_IN) + hood_down(PINK) + zipper('#c56f87') + pockets('#c56f87'),
              Shirt=undershirt('#fff3e6'), Trousers=trousers('#454d70', '#7d92bf'), Shoes=shoes(ROSE))


def be_2():
    c = '#f0686d'
    chevron = [on_chest([(-0.135, 0.585, 0.017), (-0.07, 0.56, 0.018), (0, 0.525, 0.018), (0.07, 0.56, 0.018), (0.135, 0.585, 0.017)], WHITE, flat=0.3, lift=0.0035)]
    neck = [hoop((0, 0.0, 0.7), (0.072, 0.066), 0.02, c, 'spine', outline=0.8)]
    return be(2, 'track suit', Clip=hair_clip(), Jacket=shirt(c, '#d9535a') + sleeves(c, '#d9535a', WHITE) + zipper(WHITE) + chevron + neck + pockets('#b23f49'), Shorts=shorts('#343c5e'),
              Legs=bare_legs(), Socks=socks(WHITE, PINK), Shoes=shoes(ROSE))


def be_3():
    c = '#b99ae0'
    badge = [patch((0, 0.535), star_shape(0.05), body_y, '#ffd34a', 'spine', 0.003, 5, 40)]
    return be(3, 'star hoodie', Hoodie=shirt(c, '#9c7bc8') + sleeves(c, '#9c7bc8') + hood_down(c) + belly_pocket('#8a69b8') + strings('#fff6e8') + badge, Shirt=undershirt(c),
              Skirt=pleated_skirt('#f59db5'), Leggings=trousers('#3f3a4b', slim=0.8, low=0.09), Shoes=shoes(ROSE))


def be_4():
    c, dark = '#8fd8bd', '#6cbd9f'
    return be(4, 'mint raincoat', True, True, Hood=hood_up(c, '#f59db5'), Raincoat=raincoat(c, dark, '#ffd34a'), Leggings=trousers('#3b4660', slim=0.8, low=0.12), Boots=boots('#f28fa8', '#f9b9c8'))


def be_5():
    c, dark, patchy = '#fbd77e', '#e3b553', '#f59db5'
    two = lambda x, y, z: c if z < 0.47 else '#fff7ec'
    bib = [patch((0, 0.52), oval(0.083, 0.075, 6), body_y, c, 'spine', 0.007, 6, 32), patch((0, 0.525), oval(0.042, 0.033, 6), body_y, patchy, 'spine', 0.0105, 4, 24)]
    straps = []
    for k in (1, -1):
        line = [(0.068 * k, body_y(0.068, 0.585) - 0.006, 0.585, 0.016), (0.078 * k, -0.07, 0.67, 0.016), (0.075 * k, 0.02, 0.7, 0.016), (0.05 * k, 0.1, 0.65, 0.016), (0.03 * k, 0.126, 0.5, 0.016)]
        straps += [tube(line, c, 'spine', 10, 0.35, outline=0.7), blob((0.068 * k, body_y(0.068, 0.58) - 0.013, 0.578), (0.011, 0.006, 0.011), WHITE, 'spine', seg=12, rows=8, outline=0.5)]
    knees = [patch((0.082 * k, 0.215), oval(0.032, 0.03, 5), lambda x, z, k=k: -0.064 * max(0.2, 1 - ((x - 0.082 * k) / 0.07) ** 2) ** 0.5, patchy, f'legUp{s}', 0.006, 4, 24) for k, s in SIDES]
    return be(5, 'dungarees', True, Hat=bobble_hat(), Shirt=shirt(two) + sleeves('#fff7ec', '#eadfce') + collar('#eadfce'), Dungarees=bib + straps + trousers(c, dark) + knees, Shoes=shoes(ROSE))


MODELS = {f.__name__.replace('_', '-'): f for f in (bean_1, bean_2, bean_3, bean_4, bean_5, be_1, be_2, be_3, be_4, be_5)}
