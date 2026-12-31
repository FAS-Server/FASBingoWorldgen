"""Tuning knobs shared by every version that builds through a patch.

Only values and rules live here. Target paths stay in the version patches,
because directory names move between versions (`loot_tables/` before 26.1,
`loot_table/` after) while the values do not. A version patch imports these
constants, so adjusting one knob here reaches every patched version at once.

Every value is the current decision, not a default. A `vanilla` figure in a
comment is the reference used to convert, not what the knob falls back to.

An included set or feature is listed in the version patch, not here: which
vanilla entries exist, and therefore which names may be listed, differs between
versions. These tables only say what happens to an entry that is included.
"""

# --- Climate frequency -------------------------------------------------------

# Overworld climate frequency. Vanilla xz_scale is 0.25, so 1.0 is 4x.
#
# temperature and vegetation are inlined in noise_router, so they are scaled
# there. continents, erosion and ridges stay as references to named density
# functions: the biome source and the terrain both read those files, so one
# value in each file covers both sides and keeps them coupled.
XZ_SCALE_OVERWORLD = 1.0

# The two climate fields noise_router inlines. The other three stay references
# and are scaled in their own files, so the biome source keeps reading the same
# density functions as the terrain.
INLINE_CLIMATE_FIELDS = ('temperature', 'vegetation')

# Same role for the nether. Vanilla xz_scale is 0.25, so 1.0 is 4x.
XZ_SCALE_NETHER = 1.0
NETHER_CLIMATE_FIELDS = ('temperature', 'vegetation')

# Base parameters of the four-axis climate noise the pre-1.18 biome source
# reads: vanilla 1.18 values of the noise files the axes map onto. That source
# has no xz_scale, so the frequency is `firstOctave` and the octave weights have
# to be spelled out. The amplitudes set the weight of each octave; collapsing
# them to two entries would change the detail of the grid.
#
# temperature, humidity, altitude and weirdness map onto the vanilla 1.18
# temperature, vegetation, continentalness and ridge noise files in that order.
#
# `firstOctave + len(amplitudes) - 1` must stay <= 0: the old noise only
# allocates levels up to octave 0, and 1.17.1 throws on anything above it. The
# trailing entries of altitude and weirdness are cut for that reason; they are
# the finest octaves, so the layout is unchanged apart from the normalisation
# factor, which is derived from the list length.
LEGACY_CLIMATE_BASE = {
    'temperature': (-10, (1.5, 0.0, 1.0, 0.0, 0.0, 0.0)),
    'humidity': (-8, (1.0, 1.0, 0.0, 0.0, 0.0, 0.0)),
    'altitude': (-9, (1.0, 1.0, 2.0, 2.0, 2.0, 1.0, 1.0)),
    'weirdness': (-7, (1.0, 2.0, 1.0, 0.0, 0.0)),
}

# Octaves added to every axis of LEGACY_CLIMATE_BASE, so this is the only knob
# for how small the legacy biomes get. One octave doubles the frequency, so 2 is
# 4x, i.e. 1/4 in the layer-scale sense, matching XZ_SCALE_OVERWORLD 1.0.
LEGACY_CLIMATE_OCTAVE_SHIFT = 2

# Tier of the projected biome table the legacy source reads. The old source
# scans the list linearly for every biome sample, so the tier bounds the
# per-chunk cost: full 2056 entries, balanced 1044, lite 128. The tables are
# generated into `common/biome_source/`; all three can be swapped wholesale.
LEGACY_BIOME_TIER = 'balanced'

# Nether climate axes of the old nether preset. Its entries only vary on
# temperature and humidity, so the other two are left alone.
LEGACY_NETHER_CLIMATE_FIELDS = ('temperature', 'humidity')

# --- Generator seed ----------------------------------------------------------

# Seed baked into each legacy dimension file, written to both `generator.seed`
# and the biome source's `seed`.
#
# Before 1.19 a dimension definition carries the generator seed, and a datapack
# dimension replaces the one of the world preset, so the world seed never
# reaches the chunk generator: the terrain noise and the biome layout are fixed
# by this value, and only structures, features and loot follow the world seed.
# 1.19 removed the field and always uses the world seed. The rest of the pack
# therefore cannot make the pre-1.18 worlds seed-dependent; see README.md.
#
# These are the seeds each release was generated with, so they differ per
# version and per dimension on purpose. Unlike the knobs above, they are not a
# target to equalise; equalising them makes two versions share one layout.
LEGACY_GENERATOR_SEEDS = {
    '1_16_5': {'overworld': -1464245863, 'the_nether': 0},
    '1_17_1': {'overworld': 69368, 'the_nether': 69368},
}

# --- Terrain relief ----------------------------------------------------------

# Peak sharpness. jaggedness is the amplitude of the jagged noise added to depth
# on low-erosion ridges; 14 of its 28 spline leaves are zero, covering oceans,
# coasts, plains and wetlands, so scaling it leaves those untouched. With the
# climate frequency raised, the same vertical amplitude would otherwise pile up
# into spikes, since peaks occur far more often than vanilla.
#
# 1.0 is vanilla; the value is the amplitude multiplier.
RELIEF_JAGGED = 0.45

# Mean surface height per climate region, driven by the offset spline. Only the
# positive half (land above sea level) is compressed: negative leaves are ocean
# depth, and leaving them alone keeps sea floors and coastlines where they are.
# 1.0 is vanilla; the value multiplies the positive leaves.
RELIEF_HIGHLAND = 0.45

# Slope steepness, driven by the factor spline. Only leaves above 1.0 are
# compressed, since those are the steep mountain and cliff regions; the ocean
# leaf of 0.625 is left as is. Lifts above the threshold are scaled, so a leaf
# of 6.3 becomes 1.0 + 5.3 * RELIEF_FACTOR. 1.0 is vanilla.
RELIEF_FACTOR = 1.0

# Box average of the factor spline over (2r+1)^2 quarts, one quart being four
# blocks. factor multiplies depth, and depth falls by 1/128 per block, so the
# surface rises by about 128 * base_3d_noise / factor; with the climate
# frequency raised, a single quart can drop to a sixth of its neighbours and
# become a pillar 40 to 60 blocks above everything around it. Averaging over
# the neighbours removes those pillars without changing any frequency, and the
# biome source never reads factor, so the biome layout is untouched.
#
# 0 is off: factor.json and the shifted copies are then left out of the pack.
# 1 is a 3x3 box, which is the value tested in game.
FACTOR_SMOOTHING_RADIUS = 1

# Depth of the underground biome layers (dripstone_caves, lush_caves, deep_dark).
# They are read from the depth axis, where one unit is 128 blocks below the
# surface, so their absolute height follows the surface. Only the highlands are
# compressed, therefore plains and oceans keep both their surface and their
# underground layers, while the layers under a lowered mountain move down
# together with the mountain. Leaving this at 1.0 keeps the depth axis vanilla.
#
# Lower it only to shorten the underground layers themselves, which also lifts
# the layers on flat land; below about 0.90 that puts deep_dark under plains.
UNDERGROUND_RELIEF = 0.9

# depth is deliberately absent from the relief knobs. The terrain density reads
# it, but so does the biome source's depth axis (dripstone_caves, lush_caves,
# deep_dark) and the deep dark test in OverworldBiomeBuilder; all of them assume
# the vanilla slope of 1/128 and a surface-relative zero point. Changing the
# interval or the end values silently moves underground biomes.

# --- Structure density -------------------------------------------------------

# Factors applied to the vanilla spacing/separation of every structure set in a
# dimension. Sets pinned in SPECIAL_FIELD_OVERRIDES keep the values given there.
DIMENSION_SCALES = {
    'overworld': {'spacing': 3/8, 'separation': 1/4},
    'nether': {'spacing': 1/2, 'separation': 1/2},
    'end': {'spacing': 1/3, 'separation': 1/3},
}

# Final values for placement fields the dimension factors cannot express, such
# as the frequency of a structure that fires without a grid. Keyed by structure
# set name; an entry wins over the scaled spacing/separation. Vanilla: frequency
# 0.01 for buried_treasures; distance 32 and spread 3 for strongholds.
SPECIAL_FIELD_OVERRIDES = {
    'buried_treasures': {'frequency': 0.03},
    'strongholds': {'distance': 10, 'spread': 6},
    # 2026-12-30 trial: scaled in the pack to 15/4; pinning 10/3 raises the
    # candidate grid density 2.25x ((15/10)^2). The set serves both the
    # overworld and the nether, so the nether portals densify by the same factor.
    'ruined_portals': {'spacing': 10, 'separation': 3},
}

# Same table for the sets a version leaves out of its dimension lists. Uncomment
# an entry, then remove the name from that version's list, to pin its fields
# while excluding it from scaling. The values are the vanilla ones, so an entry
# only restores what scaling would replace.
# SPECIAL_FIELD_OVERRIDES.update({
#     'mineshafts': {'frequency': 0.004},             # spacing 1; scaling it is a no-op.
#     'ocean_monuments': {'spacing': 32, 'separation': 5},
#     'nether_fossils': {'spacing': 2, 'separation': 1},
# })

# Structure sets whose `exclusion_zone.chunk_count` follows the scaled grid,
# named without a value: the radius is a distance in chunks, so it takes the
# same `spacing` factor as the grid it guards and needs no value of its own.
# Vanilla keeps pillager outposts 10 chunks away from villages, and the
# overworld factor 3/8 turns that into 4, so a change to DIMENSION_SCALES
# carries over by itself. Scaling the radius down is what keeps the zone from
# swallowing the set: at the vanilla radius the denser village grid rejects
# almost every candidate. A radius of 0 means no exclusion, so 0 is the floor.
# Only the radius is scaled; `other_set` stays as vanilla.
#
# 1.18.2 has no exclusion zone (its village check is hardcoded), so a version
# whose baseline predates 1.19 passes nothing.
EXCLUSION_ZONE_SCALED = (
    'pillager_outposts',
)

# Structure definitions whose own fields change, keyed by structure name.
# Vanilla max_distance_from_center is 116.
STRUCTURE_FIELD_OVERRIDES = {
    'ancient_city': {'max_distance_from_center': 96},
}

# Setup weights of a structure definition's `setups` list, keyed by structure
# name then by `placement`. The standard ruined portal shifts its weight toward
# the surface: `underground` 0.5 -> 0.2, `on_land_surface` 0.5 -> 0.8.
# Underground portals are rarely used in bingo, and the surface ones keep the
# lava in the surface lake count. The `setups` list only exists from 1.19 on;
# older versions keep the setup table in code, so the pack cannot reweight it.
STRUCTURE_SETUP_WEIGHTS = {
    'ruined_portal': {'underground': 0.2, 'on_land_surface': 0.8},
}

# --- Placed features ---------------------------------------------------------

# --- Placed features ---------------------------------------------------------

# `count` is how many times a chunk attempts the placement; vanilla 10 shallow,
# 4 deep. `max_y` caps the top of the vertical range the placement may pick,
# leaving the rest of the range at the vanilla bounds; the vanilla shallow bound
# is `below_top 0`.
PLACED_FEATURE_RULES = {
    'monster_room': {'count': 50, 'max_y': 128},
    'monster_room_deep': {'count': 20},
}

# Lava lake density, as the `rarity_filter` chance: one placement attempt per
# `chance` chunks, so a smaller number is denser. Vanilla is 200 for a surface
# lake and 9 for an underground one. Both are `placed_feature` files from 1.18.2
# on. 1.16.5 and 1.17.1 keep one decorated `lake_lava` feature that has no
# surface/underground split, so the tuning does not reach them.
#
# 2026-12-27: surface chance 100 -> 25 (4x the density of the earlier trial
# value) to bring the nether-entry cost down; re-measured after the change.
# 2026-12-28 trial: surface chance 25 -> 100 back to the earlier trial value,
# with the vanilla ruined portal templates (the 6 template overrides are
# parked), to isolate the lake chance from the template replacement.
# 2026-12-28 second trial: chance 100 -> 50 (with the vanilla templates and
# the standard ruined_portal setup weights shifted to the surface, 0.2/0.8).
# 2026-12-29 third trial: chance 50 -> 22 (vanilla templates, setups 0.2/0.8);
# the fitted lake model puts the 16->15 score threshold (940 lakes) near here.
# 2026-12-30 playtest: chance 22 was too dense and uneven (lakes clustered on
# flat ground; terrain limits them a lot), so back to 50.
LAKE_LAVA_SURFACE_CHANCE = 50
LAKE_LAVA_UNDERGROUND_CHANCE = 9

# The two lava lake placed features and the field each retunes.
LAVA_LAKE_RULES = {
    'lake_lava_surface': {'chance': LAKE_LAVA_SURFACE_CHANCE},
    'lake_lava_underground': {'chance': LAKE_LAVA_UNDERGROUND_CHANCE},
}

# --- Carvers -----------------------------------------------------------------

# `probability` is the chance per chunk that a carver places a start, so it sets
# how many caves and canyons open up. Vanilla is 0.15 for `cave` and 0.01 for
# `canyon`.
#
# `None` keeps the vanilla value: the target is dropped and a patch with no
# remaining target leaves no file in the pack. A number equal to the vanilla one
# is still emitted, so keep the sentinel until the value really changes.
CARVER_PROBABILITY = {
    'cave': None,
    'canyon': None,
}

# --- Loot tables -------------------------------------------------------------

# Endermen: vanilla drops 0..1 pearls, the project guarantees at least 1.
ENDERMAN_PEARL_MIN = 1.0

# Bartering pearls: since 1.16.2 vanilla trades 2..4 pearls at weight 10;
# 1.16.1 traded 4..8 at weight 20. Only this entry is restored, so trades added
# by later versions stay in the table.
BARTERING_PEARL = 'minecraft:ender_pearl'
BARTERING_PEARL_WEIGHT = 20
BARTERING_PEARL_MIN = 4.0
BARTERING_PEARL_MAX = 8.0
