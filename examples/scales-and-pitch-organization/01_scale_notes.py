"""Didactic example 01 - scale_notes bounded pitch collections.

Focuses exclusively on ``subsequence.scale_notes()`` and every one of its
parameters:

- ``key``: Tonic note name string (e.g. ``"D"``, ``"G"``).
- ``mode``: Named scale or mode (here ``"dorian"``).
- ``low``: **Inclusive** lower MIDI pitch bound (default ``60``).
- ``high``: **Inclusive** upper MIDI pitch bound (default ``72``).
- ``count``: Optional fixed cardinality (default ``None``). When specified,
  ``count`` overrides ``high`` and returns exactly ``count`` ascending scale
  pitches starting at or above ``low``.

Compares ``"dorian"`` in two keys (``"D"`` and ``"G"``) over the inclusive
range ``low=58, high=74``, and contrasts bounded-range generation
(``high=74, count=None``) with fixed-cardinality generation
(``low=58, count=8``).

Renders 16 bars to ``01_scale_notes.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BOUNDED_CHANNEL = 1
COUNT_CHANNEL = 2

LOW = 58
HIGH = 74
COUNT = 8

d_dorian_bounded = subsequence.scale_notes(key="D", mode="dorian", low=LOW, high=HIGH, count=None)
g_dorian_bounded = subsequence.scale_notes(key="G", mode="dorian", low=LOW, high=HIGH, count=None)
d_dorian_count = subsequence.scale_notes(key="D", mode="dorian", low=LOW, high=HIGH, count=COUNT)
g_dorian_count = subsequence.scale_notes(key="G", mode="dorian", low=LOW, high=HIGH, count=COUNT)

# Inclusive bounds: every note lies in [LOW, HIGH] and both endpoints are allowed.
assert d_dorian_bounded[0] >= LOW and d_dorian_bounded[-1] <= HIGH
assert g_dorian_bounded[0] >= LOW and g_dorian_bounded[-1] <= HIGH
# D dorian contains Bb? No, D dorian has B natural (59, 71), D (62, 74) -> 74 IS included!
assert 74 in d_dorian_bounded
# G dorian contains Bb (58, 70) -> 58 IS included!
assert 58 in g_dorian_bounded

# Fixed cardinality: count overrides high and returns exactly COUNT notes.
assert len(d_dorian_count) == COUNT
assert len(g_dorian_count) == COUNT
assert d_dorian_count[0] >= LOW
assert g_dorian_count[0] >= LOW
assert d_dorian_count == d_dorian_bounded[:COUNT]
assert g_dorian_count == g_dorian_bounded[:COUNT]

# Confirm exact D dorian pitch classes: {D=2, E=4, F=5, G=7, A=9, B=11, C=0}.
assert {p % 12 for p in d_dorian_bounded} == {0, 2, 4, 5, 7, 9, 11}
# Confirm exact G dorian pitch classes: {G=7, A=9, Bb=10, C=0, D=2, E=4, F=5}.
assert {p % 12 for p in g_dorian_bounded} == {0, 2, 4, 5, 7, 9, 10}

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=42)


@composition.pattern(channel=BOUNDED_CHANNEL, beats=4)
def bounded_line (p: subsequence.PatternBuilder) -> None:

	"""Play bounded low..high D dorian (bars 1-8) and G dorian (bars 9-16)."""

	notes = d_dorian_bounded if p.cycle < 8 else g_dorian_bounded
	step = p.cycle % 2
	phrase = notes if step == 0 else list(reversed(notes))
	spacing = 4.0 / len(phrase)
	for i, pitch in enumerate(phrase):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.85, velocity=86 if i == 0 else 72)


@composition.pattern(channel=COUNT_CHANNEL, beats=4)
def fixed_count_line (p: subsequence.PatternBuilder) -> None:

	"""Play fixed count=8 ascending arpeggiated scale notes (overrides high)."""

	notes = d_dorian_count if p.cycle < 8 else g_dorian_count
	for i, pitch in enumerate(notes):
		p.note(pitch, beat=i * 0.5, duration=0.4, velocity=78 if i % 2 == 0 else 64)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
