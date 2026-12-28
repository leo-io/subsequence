"""Didactic example 06 - p.recaman irregular reflected melodic trajectories.

Focuses exclusively on ``PatternBuilder.recaman()`` over 16 bars with a fixed
one-octave C minor pitch pool and ``count=16``:

- ``pitches``: One-octave pitch pool indexed by ``value % len(pitches)``.
  Empty list raises ``ValueError``.
- ``count``: Number of notes to place (defaults to ``p.grid``).
- ``start``: Initial value of the sequence (default ``0``).
- ``skip``: Number of initial terms discarded before rebasing the window on
  its minimum value.
- ``octave_span``: Maximum octave displacement before folding back via
  ``su.fold(..., mode="reflect")``. ``0`` disables octave displacement.
- ``spacing``: ``None`` auto-fits the sequence across the bar; a positive float
  uses fixed beat spacing.
- ``mapping``: Optional callable ``(value, index) -> (pitch, velocity, duration)``
  or ``None`` for a rest, overriding ``velocity`` and ``duration``.
- ``velocity`` and ``duration``: Fixed MIDI velocity and gate length in beats.
- ``seed`` and ``rng``: Fix velocity draws (precedence ``rng > seed > p.rng``).

Phases (16 bars total):
1. Bars 1-3: baseline ``start=0, skip=0, octave_span=2``.
2. Bars 4-6: ``skip=12`` entering the sequence further along.
3. Bars 7-9: shifted ``start=3, skip=0``.
4. Bars 10-12: ``octave_span=0`` vs ``octave_span=1`` vs ``octave_span=2``.
5. Bars 13-16: custom ``mapping(value, index)`` for the same ``count=16``.

Renders 16 bars to ``06_p_recaman.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 77
POOL = [60, 62, 63, 65, 67, 68, 70]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)


def _bar (cycle: int = 0) -> typing.Tuple[subsequence.pattern.Pattern, subsequence.pattern_builder.PatternBuilder]:

	"""Return a detached 4-beat pattern and builder for off-line assertions."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=24)
	builder = subsequence.pattern_builder.PatternBuilder(pattern=pattern, cycle=cycle, default_grid=16, data={})

	return pattern, builder


def _notes (pattern: subsequence.pattern.Pattern) -> typing.List[typing.Tuple[int, int]]:

	"""Return the placed notes as sorted ``(pulse, pitch)`` pairs."""

	return sorted((pulse, note.pitch) for pulse, step in pattern.steps.items() for note in step.notes)


def _custom_mapping (value: int, index: int) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map rebased Recaman values to pitches with velocity and duration shaping."""

	if index % 5 == 4:
		return None

	pitch = POOL[value % len(POOL)]
	velocity = 65 + (index % 4) * 12
	duration = 0.24 if value % 2 == 0 else 0.14

	return (pitch, velocity, duration)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Isolate skip, start, octave_span reflection and custom mapping."""

	if p.cycle < 3:
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	elif p.cycle < 6:
		p.recaman(POOL, count=16, start=0, skip=12, octave_span=2, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	elif p.cycle < 9:
		p.recaman(POOL, count=16, start=3, skip=0, octave_span=2, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	elif p.cycle < 12:
		span = p.cycle - 9
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=span, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	else:
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, mapping=_custom_mapping, velocity=86, duration=0.2, seed=SEED)


def _check_contracts () -> None:

	"""Assert the documented recaman() invariants on detached bars."""

	# Empty pitches raises ValueError.
	try:
		_bar()[1].recaman([])
		raise AssertionError("recaman() accepted empty pitches")
	except ValueError:
		pass

	# octave_span=0 keeps all pitches within the base pool.
	p_flat, b_flat = _bar()
	b_flat.recaman(POOL, count=16, start=0, skip=0, octave_span=0, spacing=0.25, seed=SEED)
	assert all(pitch in POOL for _, pitch in _notes(p_flat))

	# octave_span=2 allows reflected octave displacements up to +24 semitones.
	p_wide, b_wide = _bar()
	b_wide.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, seed=SEED)
	max_pitch = max(pitch for _, pitch in _notes(p_wide))
	assert max_pitch > max(POOL)
	assert max_pitch <= max(POOL) + 24

	# Custom mapping can return None for rests.
	p_map, b_map = _bar()
	b_map.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, mapping=_custom_mapping, seed=SEED)
	assert len(_notes(p_map)) == 13


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
