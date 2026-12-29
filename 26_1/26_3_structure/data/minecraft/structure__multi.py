"""26.3 overlay for the ruined portal setup weights.

26.3 changed the standard ruined portal's `on_land_surface` setup
(`air_pocket_probability` 0.5 -> 0.0), so the main pack's copy, built from the
1.19 baseline, would be stale there. The overlay reweights the 26.3 definition;
the knobs come from `patch_lib/tuning.py`, the same ones the main pack uses, so
the two cannot drift. The directory name and its format range are declared in
26_1/pack___mcmeta.py.
"""

from pathlib import Path

from patch_lib import tuning, worldgen

TYPE = 'json'

VANILLA_DIR = Path('vanilla/26_3')

# Targets are relative to the pack root, which is this overlay directory, so the
# output lands under 26_3_structure/data/... .
STRUCTURE_DIR = Path('data/minecraft/worldgen/structure')
STRUCTURE_SET_DIR = Path('data/minecraft/worldgen/structure_set')

# Only the ruined portal definition is reweighted here; structure sets keep the
# main pack's scaling.
reference_file, process_single, process_multi = worldgen.structure(
    vanilla_dir=VANILLA_DIR,
    structure_dir=STRUCTURE_DIR,
    structure_set_dir=STRUCTURE_SET_DIR,
    dimension_sets={},
    dimension_scales=tuning.DIMENSION_SCALES,
    special_field_overrides={},
    structure_field_overrides={},
    structure_setup_weights=tuning.STRUCTURE_SETUP_WEIGHTS,
)
