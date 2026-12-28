# Author: Vu Le Minh
"""Writes catalog.json (what every model is, how big, which movements) and the overview pictures.
python scripts/catalog.py <titles.txt> <folder with one picture per model>"""
import json
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
titles = dict(json.loads(line) for line in Path(sys.argv[1]).read_text(encoding='utf8').splitlines())
shots = Path(sys.argv[2])
models = {}
for path in sorted(ROOT.glob('glb/*/*.glb')):
    raw = path.read_bytes()
    info = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]])
    prims = [p for m in info['meshes'] for p in m['primitives']]
    pos = [info['accessors'][p['attributes']['POSITION']] for p in prims]
    size = [round(max(p['max'][i] for p in pos) - min(p['min'][i] for p in pos), 2) for i in range(3)]
    name = path.stem
    skin = info.get('skins')
    models[name] = {
        'title': titles[name], 'category': path.parent.name, 'glb': f'glb/{path.parent.name}/{name}.glb', 'blend': f'blend/{path.parent.name}/{name}.blend', 'picture': f'pictures/{path.parent.name}/{name}.png',
        'width': size[0], 'height': size[1], 'depth': size[2], 'triangles': sum(info['accessors'][p['indices']]['count'] for p in prims) // 3,
        'movements': {a['name']: round(max(info['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for a in info.get('animations', [])},
        'bones': [info['nodes'][j]['name'] for j in skin[0]['joints']] if skin else [],
    }
(ROOT / 'catalog.json').write_text(json.dumps({'author': 'Vu Le Minh', 'unit': '1 = 1 metre', 'models': models}, indent=1), encoding='utf8')

font = ImageFont.truetype('arial.ttf', 17)
cell, tall = 200, 226
for category in sorted({m['category'] for m in models.values()}):
    names = [n for n, m in models.items() if m['category'] == category]
    (ROOT / 'pictures' / category).mkdir(parents=True, exist_ok=True)
    wide = min(8, len(names))
    sheet = Image.new('RGB', (cell * wide, tall * -(-len(names) // wide)), (222, 238, 200))
    draw = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        shot = Image.open(shots / f'{n}.png').convert('RGBA')
        shot.save(ROOT / 'pictures' / category / f'{n}.png', optimize=True)
        shot = shot.resize((cell - 16, cell - 16), Image.LANCZOS)
        x, y = i % wide * cell, i // wide * tall
        sheet.paste(shot, (x + 8, y + 6), shot)
        draw.text((x + cell / 2, y + cell + 6), n, (50, 40, 34), font, 'mm')
    sheet.save(ROOT / 'pictures' / f'{category}.png', optimize=True)
print(len(models), 'models')
