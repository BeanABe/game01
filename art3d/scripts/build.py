# Author: Vu Le Minh
"""Builds the library, all of it or by name:  blender --background --python art3d/scripts/build.py [-- name ...]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import bosses_beasts  # noqa: E402
import bosses_folk  # noqa: E402
import bosses_food  # noqa: E402
import buildings  # noqa: E402
import cards  # noqa: E402
import garden  # noqa: E402
import kids  # noqa: E402
import monsters  # noqa: E402
import monsters_evening  # noqa: E402
import monsters_rain  # noqa: E402
import monsters_school  # noqa: E402
import monsters_snow  # noqa: E402
import monsters_sweets  # noqa: E402
import parents  # noqa: E402
import plants  # noqa: E402
import schoolyard  # noqa: E402
import teachers  # noqa: E402
import weapons_school  # noqa: E402
import seasons  # noqa: E402
import sweetshop  # noqa: E402
import upgrades  # noqa: E402
import upgrades_weapons  # noqa: E402
import weapons  # noqa: E402

MODELS = {**kids.MODELS, **parents.MODELS, **weapons.MODELS, **buildings.MODELS, **garden.MODELS, **monsters.MODELS, **monsters_snow.MODELS, **monsters_school.MODELS, **monsters_sweets.MODELS, **monsters_rain.MODELS, **monsters_evening.MODELS, **bosses_food.MODELS, **bosses_folk.MODELS, **bosses_beasts.MODELS, **plants.MODELS, **seasons.MODELS, **sweetshop.MODELS, **schoolyard.MODELS, **teachers.MODELS, **weapons_school.MODELS, **upgrades.MODELS, **upgrades_weapons.MODELS, **cards.MODELS}
wanted = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
for name in wanted:
    info = MODELS[name]().save()
    print('BUILT', info['name'], 'size', *map(float, info['size']), 'triangles', info['triangles'])
