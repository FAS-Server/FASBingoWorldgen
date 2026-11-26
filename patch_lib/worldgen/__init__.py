"""Shared implementation of the density-function generation of worldgen.

This is the data model 1.18 introduced and every later version keeps: the
climate axes are noise nodes referenced from `noise_router`, the relief is a
set of cubic splines, and structures and placed features live in their own
directories. Versions differ in spelling and in which files exist, not in the
model, so the same functions serve every version that keeps it.

A version patch only lists target paths and passes the values from
`patch_lib/tuning.py`, so it imports the flat names re-exported here:

    from patch_lib import worldgen

    worldgen.structure(...)

The modules behind them:

- `sources`: target path -> baseline name under `common/vanilla/<version>/`.
- `climate`: frequency of the climate axes.
- `relief`: the offset, factor and jaggedness splines.
- `smoothing`: the box average of `factor` over its neighbouring quarts.
- `structure`: structure set spacing and separation.
- `placed_feature`: the monster room count and height cap, and the lava lake
  rarity.
- `carver`: the cave and canyon start probability.
- `terrain`: the climate and relief patch of the plain layout.

The pre-1.18 layout is different enough to live in `patch_lib/worldgen_legacy`.
"""

from .carver import carver
from .climate import nether_climate, noise_frequency, overworld_climate
from .placed_feature import placed_feature
from .relief import (
    relief_above_one,
    relief_positive,
    relief_scale,
    terrain_shaper_reference,
    unchanged,
)
from .sources import source_name
from .smoothing import (
    FOLDED as SMOOTHING_FOLDED,
    baseline_name as smoothing_baseline_name,
    shifted_axis,
    shifted_ridges_folded,
    smoothed_factor,
    smoothing_targets,
)
from .structure import structure
from .terrain import terrain

__all__ = [
    'SMOOTHING_FOLDED',
    'carver',
    'nether_climate',
    'noise_frequency',
    'overworld_climate',
    'placed_feature',
    'relief_above_one',
    'relief_positive',
    'relief_scale',
    'shifted_axis',
    'shifted_ridges_folded',
    'smoothed_factor',
    'smoothing_baseline_name',
    'smoothing_targets',
    'source_name',
    'structure',
    'terrain',
    'terrain_shaper_reference',
    'unchanged',
]

