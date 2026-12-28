"""Didactic example 06 - Motif.vary controlled pitch variation.

Focuses on ``Motif.vary()`` and every one of its parameters:

- ``notes: int = 1``: Number of pitched notes to nudge (``notes < 0`` raises
  ``ValueError``).
- ``position: str = "end"``: Which notes to vary - exact valid literals are
  ``"end"``, ``"start"``, and ``"anywhere"`` (anything else raises
  ``ValueError``).
- ``keep_contour: bool = False``: When ``True``, filters nudges so every
  varied note keeps its CSEG rank relation with every other note.
- ``seed: Optional[int] = None``: Fixed seed for reproducible variation.
- ``rng: Optional[random.Random] = None``: Explicit random stream (overrides
  ``seed``).

Renders 16 bars to ``06_motif_vary.mid``.
"""

import pathlib
import random

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=116, key="C", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)

source = subsequence.Motif.degrees(
	[1, 3, 5, 4, 6, 5, 2, 1],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[94, 78, 88, 76, 92, 84, 74, 86],
	durations=0.42,
	length=4.0,
)
original_events = source.events

# 1. notes=1 vs notes=3.
vary_one = source.vary(notes=1, position="end", seed=42)
vary_three = source.vary(notes=3, position="end", seed=42)

# 2. All three valid position literals.
vary_end = source.vary(notes=2, position="end", seed=42)
vary_start = source.vary(notes=2, position="start", seed=42)
vary_anywhere = source.vary(notes=2, position="anywhere", seed=42)

# 3. keep_contour=False vs keep_contour=True (verify su.cseg matches source).
vary_free = source.vary(notes=3, position="anywhere", keep_contour=False, seed=42)
vary_contour = source.vary(notes=3, position="anywhere", keep_contour=True, seed=42)

source_cseg = su.cseg([e.pitch.step for e in source.events if isinstance(e.pitch, subsequence.Degree)])
contour_cseg = su.cseg([e.pitch.step for e in vary_contour.events if isinstance(e.pitch, subsequence.Degree)])
assert contour_cseg == source_cseg

# 4. Repeated seed=42 vs advancing random.Random(42); rng overrides seed.
assert source.vary(notes=2, position="anywhere", seed=42) == vary_anywhere
stream = random.Random(42)
stream_first = source.vary(notes=2, position="anywhere", seed=999, rng=stream)
stream_second = source.vary(notes=2, position="anywhere", seed=999, rng=stream)
assert stream_first == vary_anywhere
assert stream_first != stream_second

# Source immutability.
assert source.events == original_events

# Validation checks.
for bad_call in (
	lambda: source.vary(notes=-1, seed=1),
	lambda: source.vary(position="middle", seed=1),
):
	try:
		bad_call()
	except ValueError:
		pass
	else:
		raise AssertionError("Expected ValueError for invalid vary() argument")

variants = [
	source,
	vary_one,
	vary_three,
	vary_start,
	vary_end,
	vary_anywhere,
	vary_free,
	vary_contour,
]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def varied_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source and each vary() configuration across 16 bars."""

	p.motif(variants[p.cycle % len(variants)], root=60, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
