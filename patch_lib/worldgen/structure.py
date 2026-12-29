"""Structure set spacing of the density-function generation.

Placement lives in `worldgen/structure_set/`, one file per set, and a set is
scaled by the factors of its dimension. `DIMENSION_SCALES` cannot express every
field, so a version patch may pin final values per set, and a structure whose
own fields change is patched in `worldgen/structure/`. A structure whose
`setups` list is reweighted is patched there as well.
"""

from pathlib import Path
import math
import typing as ty

from .. import dispatch
from .sources import resolve


def _scale(value: int, factor: float, minimum: int) -> int:
    '''Rounds half up and clamps to `minimum`; round() is banker's rounding.'''
    return max(minimum, int(math.floor(value * factor + 0.5)))


def _fit_placement(relative: Path, placement: ty.Dict) -> None:
    '''
    Makes sure separation stays strictly below spacing.

    Spacing and separation are rounded independently, so a set whose vanilla
    gap is small can land on separation == spacing once the grid is scaled. The
    offset a `random_spread` cell draws is `spacing - separation` wide, so that
    pair leaves no room left. Lowering separation keeps the scaled grid and only
    widens the offset, which is the density the scaling asked for.
    '''
    spacing = placement.get('spacing')
    separation = placement.get('separation')
    if spacing is None or separation is None:
        return
    if spacing < 1:
        raise ValueError(f'{relative}: spacing {spacing} must be at least 1')
    if separation >= spacing:
        placement['separation'] = spacing - 1


def structure(
        *,
        vanilla_dir: Path,
        dimension_sets: ty.Mapping[str, ty.Iterable[str]],
        dimension_scales: ty.Mapping[str, ty.Mapping[str, float]],
        special_field_overrides: ty.Mapping[str, ty.Dict],
        structure_field_overrides: ty.Mapping[str, ty.Dict],
        structure_setup_weights: ty.Mapping[str, ty.Mapping[str, float]],
        scaled_exclusion_zones: ty.Iterable[str] = (),
        structure_dir: Path = Path('data/minecraft/worldgen/structure'),
        structure_set_dir: Path = Path('data/minecraft/worldgen/structure_set'),
        source_overrides: ty.Mapping[Path, Path] = {},
    ) -> ty.Tuple[ty.Callable, ty.Callable, ty.Callable]:
    '''
    Builds the structure patch: every listed set is scaled by the factors of its
    dimension, then the pinned fields are applied.

    dimension_sets lists the vanilla sets of each dimension, so scaling covers
    the whole dimension instead of a hand-picked list of values. The override
    tables are keyed by plain name (`strongholds`, `ancient_city`) so a version
    patch only contributes the directories, which differ between versions.

    structure_setup_weights maps a structure name to placement -> weight and
    rewrites the `weight` of each matching entry in its `setups` list. Every
    placement named there must exist in the baseline; the rest of the setup
    entry stays as the version ships it.

    scaled_exclusion_zones names the sets whose exclusion-zone radius follows
    the grid: the count is a distance in chunks, so it is scaled by the same
    `spacing` factor as the spacing and separation. Only a baseline that already
    carries a zone can be scaled, because a set that predates the zone has no
    `other_set` to keep; such a version leaves the table out.
    '''
    unknown_dimensions = set(dimension_sets) - set(dimension_scales)
    if unknown_dimensions:
        raise KeyError(f'No scale for dimension(s): {sorted(unknown_dimensions)}')

    target_dimension = {
        structure_set_dir / f'{name}.json': dimension
        for dimension, names in dimension_sets.items()
        for name in names
    }
    pinned_fields = {
        structure_set_dir / f'{name}.json': fields
        for name, fields in special_field_overrides.items()
    }
    structure_fields = {
        structure_dir / f'{name}.json': fields
        for name, fields in structure_field_overrides.items()
    }
    setup_weights = {
        structure_dir / f'{name}.json': weights
        for name, weights in structure_setup_weights.items()
    }
    exclusion_zones = {
        structure_set_dir / f'{name}.json' for name in scaled_exclusion_zones
    }
    unscaled = exclusion_zones - set(target_dimension)
    if unscaled:
        raise KeyError(
            f'Exclusion zone set is not scaled by any dimension: {sorted(unscaled)}'
        )

    def patch_structure(relative: Path, json_content: ty.Dict) -> ty.Dict:
        json_content.update(structure_fields.get(relative, {}))
        weights = setup_weights.get(relative)
        if weights is not None:
            setups = json_content.get('setups')
            if not isinstance(setups, list):
                raise KeyError(f'{relative}: baseline has no setups list to reweight')
            by_placement = {setup.get('placement'): setup for setup in setups}
            missing = set(weights) - set(by_placement)
            if missing:
                raise KeyError(
                    f'{relative}: no setup for placement(s) {sorted(missing)}'
                )
            for placement, weight in weights.items():
                by_placement[placement]['weight'] = weight
        return json_content

    def patch_structure_set(relative: Path, json_content: ty.Dict) -> ty.Dict:
        placement = json_content['placement']
        placement_type = placement.get('type')
        if placement_type == 'minecraft:random_spread':
            scales = dimension_scales[target_dimension[relative]]
            # Vanilla has separation 0 with spacing 1, so only spacing is floored to 1.
            placement['spacing'] = _scale(placement['spacing'], scales['spacing'], minimum=1)
            placement['separation'] = _scale(
                placement['separation'], scales['separation'], minimum=0
            )
            if relative in exclusion_zones:
                zone = placement.get('exclusion_zone')
                if zone is None:
                    raise KeyError(
                        f'{relative}: baseline has no exclusion_zone to scale'
                    )
                # A radius of 0 rejects nothing, so the floor stays at 0.
                zone['chunk_count'] = _scale(
                    zone['chunk_count'], scales['spacing'], minimum=0
                )
        elif placement_type != 'minecraft:concentric_rings':
            raise ValueError(f'{relative}: unsupported placement type {placement_type}')
        placement.update(pinned_fields.get(relative, {}))
        _fit_placement(relative, placement)
        return json_content

    structure_targets = list(dict.fromkeys([*structure_fields, *setup_weights]))
    targets = structure_targets + list(target_dimension)
    patchers: ty.Dict[Path, dispatch.Patcher] = {
        relative: patch_structure for relative in structure_targets
    }
    patchers.update({
        relative: patch_structure_set for relative in target_dimension
    })
    return dispatch.make(resolve(vanilla_dir, targets, source_overrides), patchers)
