"""Didactic example 04 - p.de_bruijn exhaustive n-tuple pitch traversal.

Focuses exclusively on ``PatternBuilder.de_bruijn()`` over four 4-bar phases
covering ``(k, n)`` pairs ``(2, 2)``, ``(2, 3)``, ``(3, 2)`` and ``(3, 3)``:

- ``pitches``: Pitch alphabet of size ``k = len(pitches)``. Empty list raises
  ``ValueError``.
- ``window``: Subsequence length ``n``. The complete de Bruijn sequence
  ``B(k, n)`` has exact length ``k ** n`` and contains every distinct
  ``n``-tuple over ``k`` symbols exactly once cyclically (including windows
  that wrap from the end back to the start).
- ``spacing``: ``None`` auto-fits the full sequence across the bar; a positive
  float uses fixed beat spacing and truncates if the bar is too short.
- ``velocity`` and ``duration``: Fixed MIDI velocity and gate length in beats.
- ``seed`` and ``rng``: Fix velocity draws (note order itself is deterministic;
  precedence ``rng > seed > p.rng``).

For ``(k=3, n=3)`` (length 27), fixed spacing uses an 8-beat window or
``spacing=0.125`` (32 onsets in 4 beats) so all 27 events fit without
truncation.

Renders 16 bars to ``04_p_de_bruijn.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder
import subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 55

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=SEED)

POOL_2 = [60, 67]
POOL_3 = [60, 63, 67]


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

	"""Play B(2,2), B(2,3), B(3,2) and B(3,3) with auto-fit vs fixed spacing."""

	phase = (p.cycle // 4) % 4
	auto_fit = (p.cycle % 4) < 2

	if phase == 0:
		# B(2, 2): length 4.
		spacing = None if auto_fit else 0.5
		p.de_bruijn(POOL_2, window=2, spacing=spacing, velocity=86, duration=0.35, seed=SEED)

	elif phase == 1:
		# B(2, 3): length 8.
		spacing = None if auto_fit else 0.5
		p.de_bruijn(POOL_2, window=3, spacing=spacing, velocity=86, duration=0.3, seed=SEED)

	elif phase == 2:
		# B(3, 2): length 9.
		spacing = None if auto_fit else 0.25
		p.de_bruijn(POOL_3, window=2, spacing=spacing, velocity=86, duration=0.2, seed=SEED)

	else:
		# B(3, 3): length 27 (spacing=0.125 allocates 32 slots in 4 beats).
		spacing = None if auto_fit else 0.125
		p.de_bruijn(POOL_3, window=3, spacing=spacing, velocity=86, duration=0.1, seed=SEED)


def _check_contracts () -> None:

	"""Assert B(k, n) length, cyclic uniqueness and pattern placement invariants."""

	# Empty pitches raises ValueError.
	try:
		_bar()[1].de_bruijn([])
		raise AssertionError("de_bruijn() accepted empty pitches")
	except ValueError:
		pass

	for k, n in ((2, 2), (2, 3), (3, 2), (3, 3)):
		seq = subsequence.sequence_utils.de_bruijn(k, n)
		assert len(seq) == k ** n
		doubled = seq + seq
		cyclic_windows = [tuple(doubled[i:i + n]) for i in range(len(seq))]
		assert len(cyclic_windows) == k ** n
		assert len(set(cyclic_windows)) == k ** n

	# Auto-fit places all 27 notes of B(3, 3) in a 4-beat bar.
	p_full, b_full = _bar()
	b_full.de_bruijn(POOL_3, window=3, spacing=None, seed=SEED)
	assert len(_notes(p_full)) == 27

	# Fixed spacing=0.125 also accommodates all 27 notes in 4 beats.
	p_fixed, b_fixed = _bar()
	b_fixed.de_bruijn(POOL_3, window=3, spacing=0.125, seed=SEED)
	assert len(_notes(p_fixed)) == 27


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
