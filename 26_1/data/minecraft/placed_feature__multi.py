"""26.1 placed feature patch: which feature is retuned, and by what.

The values live in `patch_lib/tuning.py`. Only the target list, the target
directory and the baselines belong to a version.

The monster room files and the surface lava lake did not change since 1.18.2,
so they keep that baseline instead of a copy under `vanilla/26_1`. The
underground lava lake did change: 26.1 spells the air predicate as
`matching_block_tag`, so it uses the 26.1 copy. Both lava lake files stay the
same through 26.3, therefore the main pack covers all 26.x versions and no
overlay is needed.
"""

from pathlib import Path

from patch_lib import tuning, worldgen

TYPE = 'json'

VANILLA_DIR = Path('vanilla/1_18_2')
LAVA_VANILLA_DIR = Path('vanilla/26_1')

PLACED_FEATURE_DIR = Path('data/minecraft/worldgen/placed_feature')

UNDERGROUND_LAKE = PLACED_FEATURE_DIR / 'lake_lava_underground.json'

SOURCE_OVERRIDES = {
    UNDERGROUND_LAKE: LAVA_VANILLA_DIR / worldgen.source_name(UNDERGROUND_LAKE),
}

# Targets are relative to the pack root, so the same table works for the main
# pack and for an overlay.
reference_file, process_single, process_multi = worldgen.placed_feature(
    vanilla_dir=VANILLA_DIR,
    placed_feature_dir=PLACED_FEATURE_DIR,
    rules={**tuning.PLACED_FEATURE_RULES, **tuning.LAVA_LAKE_RULES},
    source_overrides=SOURCE_OVERRIDES,
)
