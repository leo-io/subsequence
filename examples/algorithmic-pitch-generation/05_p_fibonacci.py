"""Didactic example 05 - p.fibonacci modular Pisano melodic cycles.

Focuses exclusively on ``PatternBuilder.fibonacci()`` over four 4-bar phases
with a fixed 5-note minor pentatonic pitch pool:

- ``pitches``: Pitch pool indexed by each modular Fibonacci value. Empty list
  raises ``ValueError``.
- ``modulus``: Reduces values into ``[0, modulus)`` independently of ``count``.
  Defaults to ``len(pitches)``. When ``modulus > len(pitches)``, default
  indexing wraps modulo ``len(pitches)`` while ``mapping`` sees the full
  ``[0, modulus)`` range.
- ``count``: Number of notes to emit. Omitting ``count=None`` produces one
  complete Pisano period for the active ``modulus``.
- ``a`` and ``b``: Starting pair of the recurrence. Defaults are ``a=1, b=1``,
  NOT ``(0, 1)``.
- ``spacing``: ``None`` auto-fits the sequence across the bar; a positive float
  uses fixed beat spacing.
- ``mapping``: Optional callable ``(value, index) -> (pitch, velocity, duration)``
  or ``None`` for a rest, overriding ``velocity`` and ``duration``.
- ``velocity`` and ``duration``: Fixed MIDI velocity and gate length in beats.
- ``seed`` and ``rng``: Fix velocity draws (precedence ``rng > seed > p.rng``).

Renders 16 bars to ``05_p_fibonacci.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder
import subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 66
POOL = [60, 63, 65, 67, 70]

composition = subsequence.Composition(bpm=112, key="C", scale="minor_pentatonic", seed=SEED)


def _bar (cycle: int = 0) -> typing.Tuple[subsequence.pattern.Pattern, subsequence.pattern_builder.PatternBuilder]:

	"""Return a detached 4-beat pattern and builder for off-line assertions."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=24)
	builder = subsequence.pattern_builder.PatternBuilder(pattern=pattern, cycle=cycle, default_grid=16, data={})

	return pattern, builder


def _notes (pattern: subsequence.pattern.Pattern) -> typing.List[typing.Tuple[int, int]]:

	"""Return the placed notes as sorted ``(pulse, pitch)`` pairs."""

	return sorted((pulse, note.pitch) for pulse, step in pattern.steps.items() for note in step.notes)


def _custom_mapping (value: int, index: int) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map Fibonacci values to pitches with dynamic velocity and occasional rests."""

	if index % 4 == 3:
		return None

	pitch = POOL[value % len(POOL)] + (12 if value >= len(POOL) else 0)
	velocity = 68 + (value % 5) * 10
	duration = 0.22 if index % 2 == 0 else 0.14

	return (pitch, velocity, duration)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Compare starting pairs, modulus, natural Pisano length and custom mapping."""

	phase = (p.cycle // 4) % 4

	if phase == 0:
		# Starting pair (a=0, b=1) vs default (a=1, b=1).
		a_val = 0 if (p.cycle % 4) < 2 else 1
		p.fibonacci(POOL, count=16, a=a_val, b=1, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	elif phase == 1:
		# Vary modulus independently of count=16: 3, 5, 7, 7.
		mod = (3, 5, 7, 7)[p.cycle % 4]
		p.fibonacci(POOL, modulus=mod, count=16, spacing=0.25, velocity=86, duration=0.2, seed=SEED)

	elif phase == 2:
		# Omit count=None to hear natural Pisano period length per modulus.
		mod = (3, 5, 7, 5)[p.cycle % 4]
		p.fibonacci(POOL, modulus=mod, count=None, spacing=None, velocity=86, duration=0.18, seed=SEED)

	else:
		# Default indexed playback (bars 13-14) vs custom mapping (bars 15-16).
		if (p.cycle % 4) < 2:
			p.fibonacci(POOL, modulus=7, count=16, spacing=0.25, velocity=86, duration=0.2, seed=SEED)
		else:
			p.fibonacci(POOL, modulus=7, count=16, spacing=0.25, mapping=_custom_mapping, velocity=86, duration=0.2, seed=SEED)


def _check_contracts () -> None:

	"""Assert the documented fibonacci() invariants on detached bars."""

	# Empty pitches raises ValueError.
	try:
		_bar()[1].fibonacci([])
		raise AssertionError("fibonacci() accepted empty pitches")
	except ValueError:
		pass

	# Default seeds are a=1, b=1, not (0, 1).
	p_def, b_def = _bar()
	b_def.fibonacci(POOL, count=8, spacing=0.5, seed=SEED)
	p_11, b_11 = _bar()
	b_11.fibonacci(POOL, count=8, a=1, b=1, spacing=0.5, seed=SEED)
	p_01, b_01 = _bar()
	b_01.fibonacci(POOL, count=8, a=0, b=1, spacing=0.5, seed=SEED)
	assert _notes(p_def) == _notes(p_11)
	assert _notes(p_def) != _notes(p_01)

	# Natural Pisano cycle lengths differ by modulus (3 -> 8, 5 -> 20, 7 -> 16).
	assert len(subsequence.sequence_utils.fibonacci(count=None, modulus=3)) == 8
	assert len(subsequence.sequence_utils.fibonacci(count=None, modulus=5)) == 20
	assert len(subsequence.sequence_utils.fibonacci(count=None, modulus=7)) == 16

	# Custom mapping can return None for rests and overrides velocity/duration.
	p_map, b_map = _bar()
	b_map.fibonacci(POOL, modulus=7, count=16, spacing=0.25, mapping=_custom_mapping, seed=SEED)
	assert len(_notes(p_map)) == 12


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
