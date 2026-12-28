"""Didactic example 03 - p.branch fractal tree pitch variations.

Focuses exclusively on ``PatternBuilder.branch()`` over 16 bars with a fixed
trunk ``pitches`` sequence and fixed ``seed``:

- ``pitches``: Trunk pitch sequence from which every branch variation is
  derived deterministically (retrograde, invert, transpose, rotate, scale
  intervals).
- ``depth``: Number of binary branching levels, yielding ``2 ** depth`` unique
  paths.
- ``path``: Zero-based leaf index selecting left/right transforms at each level;
  values wrap modulo ``2 ** depth``.
- ``mutation``: Probability (``0.0..1.0``) of replacing individual notes with
  random trunk pitches after branching. ``0.0`` is purely deterministic even
  without a seed.
- ``spacing``: Beat interval between consecutive notes (default ``0.25``).
- ``velocity`` and ``duration``: Fixed MIDI velocity and gate length in beats.
- ``seed`` and ``rng``: Fix mutation draws and velocity randomisation
  (precedence ``rng > seed > p.rng``).

Phases (16 bars total):
1. Bars 1-4: ``depth=2`` (4 paths), ``path=0, 1, 2, 3`` with ``mutation=0.0``.
2. Bars 5-8: ``path=1`` replayed with ``mutation=0.0`` (bars 5-6) vs
   ``mutation=0.25`` (bars 7-8) under the same ``seed``.
3. Bars 9-16: ``depth=3`` (8 paths) stepping ``path=p.cycle`` across bars to
   expose wrap-around modulo ``2 ** depth``.

Renders 16 bars to ``03_p_branch.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 44
TRUNK = [60, 63, 67, 70, 72, 67, 63, 65]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)


def _bar (cycle: int = 0) -> typing.Tuple[subsequence.pattern.Pattern, subsequence.pattern_builder.PatternBuilder]:

	"""Return a detached 4-beat pattern and builder for off-line assertions."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=24)
	builder = subsequence.pattern_builder.PatternBuilder(pattern=pattern, cycle=cycle, default_grid=16, data={})

	return pattern, builder


def _notes (pattern: subsequence.pattern.Pattern) -> typing.List[typing.Tuple[int, int]]:

	"""Return the placed notes as sorted ``(pulse, pitch)`` pairs."""

	return sorted((pulse, note.pitch) for pulse, step in pattern.steps.items() for note in step.notes)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Walk depth=2 paths, compare mutation=0.0 vs 0.25, then step depth=3."""

	if p.cycle < 4:
		# Phase 1: depth=2, paths 0..3 with no mutation.
		p.branch(TRUNK, depth=2, path=p.cycle, mutation=0.0, spacing=0.5, velocity=86, duration=0.4, seed=SEED)

	elif p.cycle < 8:
		# Phase 2: path=1 with mutation=0.0 (bars 5-6) vs mutation=0.25 (bars 7-8).
		mut = 0.0 if p.cycle < 6 else 0.25
		p.branch(TRUNK, depth=2, path=1, mutation=mut, spacing=0.5, velocity=86, duration=0.4, seed=SEED)

	else:
		# Phase 3: depth=3 (8 paths) stepping path=p.cycle across bars 9-16.
		p.branch(TRUNK, depth=3, path=p.cycle, mutation=0.0, spacing=0.5, velocity=86, duration=0.4, seed=SEED)


def _check_contracts () -> None:

	"""Assert the documented branch() invariants on detached bars."""

	# Empty pitches raises ValueError.
	try:
		_bar()[1].branch([])
		raise AssertionError("branch() accepted empty pitches")
	except ValueError:
		pass

	# mutation=0.0 is purely deterministic even without a seed.
	p_a, b_a = _bar()
	b_a.branch(TRUNK, depth=2, path=1, mutation=0.0, spacing=0.5)
	p_b, b_b = _bar()
	b_b.branch(TRUNK, depth=2, path=1, mutation=0.0, spacing=0.5)
	assert _notes(p_a) == _notes(p_b)

	# Path wraps modulo 2 ** depth.
	p_0, b_0 = _bar()
	b_0.branch(TRUNK, depth=2, path=0, mutation=0.0, spacing=0.5, seed=SEED)
	p_4, b_4 = _bar()
	b_4.branch(TRUNK, depth=2, path=4, mutation=0.0, spacing=0.5, seed=SEED)
	assert _notes(p_0) == _notes(p_4)

	p_3_0, b_3_0 = _bar()
	b_3_0.branch(TRUNK, depth=3, path=0, mutation=0.0, spacing=0.5, seed=SEED)
	p_3_8, b_3_8 = _bar()
	b_3_8.branch(TRUNK, depth=3, path=8, mutation=0.0, spacing=0.5, seed=SEED)
	assert _notes(p_3_0) == _notes(p_3_8)

	# mutation > 0 substitutes pitches stochastically under a fixed seed.
	p_m1, b_m1 = _bar()
	b_m1.branch(TRUNK, depth=2, path=1, mutation=0.25, spacing=0.5, seed=SEED)
	p_m2, b_m2 = _bar()
	b_m2.branch(TRUNK, depth=2, path=1, mutation=0.25, spacing=0.5, seed=SEED)
	assert _notes(p_m1) == _notes(p_m2)


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
