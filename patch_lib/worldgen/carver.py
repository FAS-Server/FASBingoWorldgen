"""Carvers: how often a cave or a canyon starts, and nothing else.

`probability` sits at the top level of the file from 26.3 on and under `config`
before that, so the container is detected rather than assumed; a file without
the field raises.

A rule of `None` keeps the vanilla probability, which drops the target from the
table. A version that enables nothing therefore references no source, and the
framework skips the patch instead of emitting a copy identical to vanilla.
"""

from pathlib import Path
import typing as ty

from .. import dispatch
from .sources import resolve

PROBABILITY = 'probability'


def _container(relative: Path, json_content: ty.Dict) -> ty.Dict:
    '''Finds the mapping that holds `probability`; 26.1 and 26.2 nest it in `config`.'''
    container = json_content.get('config', json_content)
    if PROBABILITY not in container:
        raise ValueError(f'{relative}: no {PROBABILITY} entry')
    return container


def carver(
        *,
        vanilla_dir: Path,
        rules: ty.Mapping[str, ty.Optional[float]],
        carver_dir: Path = Path('data/minecraft/worldgen/carver'),
        source_overrides: ty.Mapping[Path, Path] = {},
    ) -> ty.Tuple[ty.Callable, ty.Callable, ty.Callable]:
    '''
    Builds the carver patch.

    `rules` maps a carver name to its `probability`, or to `None` to keep the
    vanilla value and leave the file out of the pack. A number equal to the
    vanilla one is still emitted, so keep the sentinel until the value really
    changes.

    `carver_dir` is the directory of the target version: 26.3 renamed
    `configured_carver/` to `carver/`. The two are separate pack roots only when
    one version ships both, which is why a rename takes two overlays rather than
    one table.
    '''
    values = {name: value for name, value in rules.items() if value is not None}
    targets = {
        carver_dir / f'{name}.json': value
        for name, value in values.items()
    }

    def patch(relative: Path, json_content: ty.Dict) -> ty.Dict:
        _container(relative, json_content)[PROBABILITY] = targets[relative]
        return json_content

    patchers: ty.Dict[Path, dispatch.Patcher] = {target: patch for target in targets}
    return dispatch.make(resolve(vanilla_dir, targets, source_overrides), patchers)
