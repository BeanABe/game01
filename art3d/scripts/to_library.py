# Author: Vu Le Minh
"""Copies the finished ver02 models into the library of all projects and adds them to its catalog.
python art3d/scripts/to_library.py [D:/SOURCES/3DChars_GAME]
Only ver02 files are written; the first models, the cards and every other entry of the catalog stay as they are."""
import json
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = Path(sys.argv[1] if len(sys.argv) > 1 else 'D:/SOURCES/3DChars_GAME')
CELL, TALL = 200, 226
ONLY = {'oni-kind-ver02': 'Kind red oni'}  # models without a first version, and their titles


def copy(part):
    """Copies a file if the library has none or an older one."""
    a, b = ROOT / part, LIBRARY / part
    if b.exists() and b.stat().st_size == a.stat().st_size and b.stat().st_mtime >= a.stat().st_mtime:
        return 0
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(a, b)
    if b.stat().st_size != a.stat().st_size:
        sys.exit(f'{part} was not copied completely')
    return 1


def read(path):
    with path.open('rb') as f:
        head = f.read(20)
        return json.loads(f.read(struct.unpack('<I', head[12:16])[0]))


def triangles(info):
    return sum(info['accessors'][p['indices']]['count'] for m in info['meshes'] for p in m['primitives']) // 3


def entry(kind, name, first):
    info = read(ROOT / f'glb/{kind}/{name}.glb')
    acc = info['accessors']
    pos = [acc[p['attributes']['POSITION']] for m in info['meshes'] for p in m['primitives']]
    size = [round(max(p['max'][i] for p in pos) - min(p['min'][i] for p in pos), 2) for i in range(3)]
    skin = info.get('skins')
    return {
        'title': f"{first['title']}, ver02", 'category': kind, 'glb': f'glb/{kind}/{name}.glb', 'light': f'glb/{kind}/{name}-light.glb', 'blend': f'blend/{kind}/{name}.blend', 'picture': f'pictures/{kind}/{name}.png',
        'width': size[0], 'height': size[1], 'depth': size[2], 'triangles': triangles(info), 'light_triangles': triangles(read(ROOT / f'glb/{kind}/{name}-light.glb')),
        'movements': {a['name']: round(max(acc[s['input']]['max'][0] for s in a['samplers']), 2) for a in info.get('animations', [])},
        'bones': [info['nodes'][j]['name'] for j in skin[0]['joints']] if skin else [],
    }


book = json.loads((LIBRARY / 'catalog.json').read_text(encoding='utf8'))
models, copied, missing, kinds = book['models'], 0, [], {}
for blend in sorted(ROOT.glob('blend/*/*-ver02.blend')):
    kind, name = blend.parent.name, blend.stem
    if kind == 'showcase':
        copied += copy(f'blend/showcase/{blend.name}')
        continue
    parts = [f'blend/{kind}/{name}.blend', f'glb/{kind}/{name}.glb', f'glb/{kind}/{name}-light.glb', f'pictures/{kind}/{name}.png']
    if (name[:-6] not in models and name not in ONLY) or not all((ROOT / p).exists() for p in parts):
        missing.append(name)
        continue
    copied += sum(map(copy, parts))
    models[name] = entry(kind, name, models.get(name[:-6]) or {'title': ONLY[name]})
    kinds.setdefault(kind, []).append(name)
(LIBRARY / 'catalog.json').write_text(json.dumps(book, indent=1), encoding='utf8')
for script in sorted((ROOT / 'scripts').glob('*.py')):
    copied += copy(f'scripts/{script.name}')
for name in ('palette.json', 'palette.png'):
    copied += copy(name)

font = ImageFont.truetype('arial.ttf', 17)
for kind, names in kinds.items():
    wide = min(8, len(names))
    sheet = Image.new('RGB', (CELL * wide, TALL * -(-len(names) // wide)), (222, 238, 200))
    draw = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        shot = Image.open(ROOT / f'pictures/{kind}/{n}.png').convert('RGBA').resize((CELL - 16, CELL - 16), Image.LANCZOS)
        x, y = i % wide * CELL, i // wide * TALL
        sheet.paste(shot, (x + 8, y + 6), shot)
        draw.text((x + CELL / 2, y + CELL + 6), n[:-6], (50, 40, 34), font, 'mm')
    sheet.save(ROOT / f'pictures/{kind}-ver02.png', optimize=True)
    copied += copy(f'pictures/{kind}-ver02.png')
print(copied, 'files copied;', ', '.join(f'{len(v)} {k}' for k, v in kinds.items()), '; the catalog now has', len(models), 'models')
if missing:
    print('not finished, left out:', *missing)
