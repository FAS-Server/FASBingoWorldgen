"""1.18.2 placed feature patch: which feature is retuned, and by what.

The values live in `patch_lib/tuning.py`. 1.18.2 splits the monster room into
the same shallow and deep placed features as 26.x, and spells the underground
lava lake with `matching_blocks`, which every version up to 1.21.11 keeps, so
one 1.18.2 baseline covers all those placed features.
"""

from pathlib import Path

from patch_lib import tuning, worldgen

TYPE = 'json'

VANILLA_DIR = Path('vanilla/1_18_2')

PLACED_FEATURE_DIR = Path('data/minecraft/worldgen/placed_feature')

reference_file, process_single, process_multi = worldgen.placed_feature(
    vanilla_dir=VANILLA_DIR,
    placed_feature_dir=PLACED_FEATURE_DIR,
    rules={**tuning.PLACED_FEATURE_RULES, **tuning.LAVA_LAKE_RULES},
)
