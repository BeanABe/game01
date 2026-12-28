# Author: Vu Le Minh
"""Cuts the round Japanese font down to the letters the game shows. Run it again after changing Japanese words.
Needs:  npm install,  pip install fonttools brotli.     Usage: python tools/pack_font.py"""
import json
import re
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parents[1]
words = (ROOT / 'src/config/text.ts').read_text(encoding='utf8')
for mascot in json.loads((ROOT / 'src/config/mascots.json').read_text(encoding='utf8')):
    words += mascot['regionJa'] + mascot['introJa']
letters = ''.join(sorted(set(re.findall(r'[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]', words))))
out = ROOT / 'src/fonts/m-plus-rounded-ja-700.woff2'
out.parent.mkdir(exist_ok=True)
subset.main([str(ROOT / 'node_modules/@fontsource/m-plus-rounded-1c/files/m-plus-rounded-1c-japanese-700-normal.woff2'), f'--text={letters}', '--flavor=woff2', '--layout-features=', f'--output-file={out}'])
print(len(letters), 'letters,', out.stat().st_size // 1024, 'KB')
