"""Didactic example 05 - p.cellular_2d Life-like cellular automata.

Focuses on ``PatternBuilder.cellular_2d()`` with 4 pitches (one per row):

- ``pitches``: Sequence of 4 drum pitches mapped to CA rows.
- ``rule``: Life-like rule string comparing Conway Life (``"B3/S23"``),
  HighLife (``"B36/S23"``), and the default ``"B368/S245"``.
- ``generation``: ``None`` to advance with ``p.cycle`` across bars.
- ``velocity`` / ``velocities``: Default scalar vs per-row velocity list.
- ``duration``: Gate length in beats (default ``0.1``).
- ``no_overlap``: Default ``False``.
- ``probability``: Default ``1.0``.
- ``initial_state``: ``"random"`` (with ``density=0.25`` vs ``0.65``),
  ``"center"``, and an explicit 2D binary matrix (glider-like seed).
- ``seed`` and ``rng``: Fixed seed for deterministic random initial states.

Renders 16 bars to ``05_p_cellular_2d.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PITCHES = [36, 38, 42, 46]
VELOCITIES = [110, 90, 72, 64]
GRID = 16
SEED = 42

# Explicit 4 x 16 binary grid containing a blinker and small glider-like cluster.
EXPLICIT_STATE = [
	[0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
	[0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
	[0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0],
	[0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0],
]

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)

# Sanity check that cellular_2d emits events with per-row velocities.
_pat_probe = subsequence.pattern.Pattern(channel=9, length=4)
_probe = subsequence.PatternBuilder(_pat_probe, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_probe.cellular_2d(PITCHES, rule="B3/S23", initial_state=EXPLICIT_STATE, velocities=VELOCITIES, duration=0.1, seed=SEED)
_probe_notes = [n for step in _pat_probe.steps.values() for n in step.notes]
assert len(_probe_notes) > 0
assert all(n.velocity in VELOCITIES for n in _probe_notes)


@composition.pattern(channel=10, beats=4)
def cellular_2d_study (p: subsequence.PatternBuilder) -> None:

	"""Compare density, initial_state modes, rule strings, and per-row velocities."""

	phase = p.cycle % 4

	if phase == 0:
		# Random initial state, low density=0.25, default rule B368/S245.
		p.cellular_2d(PITCHES, rule="B368/S245", initial_state="random", density=0.25, velocities=VELOCITIES, duration=0.1, seed=SEED)

	elif phase == 1:
		# Random initial state, high density=0.65, Conway Life B3/S23.
		p.cellular_2d(PITCHES, rule="B3/S23", initial_state="random", density=0.65, velocities=VELOCITIES, duration=0.1, seed=SEED)

	elif phase == 2:
		# Center initial state with HighLife B36/S23.
		p.cellular_2d(PITCHES, rule="B36/S23", initial_state="center", velocities=VELOCITIES, duration=0.1, seed=SEED)

	else:
		# Explicit 2D binary matrix with Conway Life B3/S23.
		p.cellular_2d(PITCHES, rule="B3/S23", initial_state=EXPLICIT_STATE, velocities=VELOCITIES, duration=0.1, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
