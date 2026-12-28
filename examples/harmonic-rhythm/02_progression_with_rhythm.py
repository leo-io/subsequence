"""Didactic example 02 - Progression.with_rhythm duration reshaping.

Focuses on ``Progression.with_rhythm(beats)`` applied to a single 4-chord
source progression (``["I", "vi", "IV", "V"]`` resolved in C major):

- ``beats`` (scalar ``float``): ``source.with_rhythm(2.0)`` assigns 2 beats to
  every span, giving total ``.length == 8.0``.
- ``beats`` (cycling ``list``): ``source.with_rhythm([4.0, 2.0, 2.0])`` is
  shorter than the 4-chord progression, so slot 4 wraps back to ``4.0``, giving
  total ``.length == 12.0``.

Assertions verify exact ``.length`` totals, ``.span_at(beat)`` lookups,
``.events()`` start/length boundaries, and that the source ``Progression``
remains unchanged.

Renders 16 bars to ``02_progression_with_rhythm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALAR_CHANNEL = 1
CYCLIC_CHANNEL = 2

source = subsequence.progression(["I", "vi", "IV", "V"]).resolve("C")
original_lengths = [span.beats for span in source.spans]

scalar = source.with_rhythm(2.0)
cyclic = source.with_rhythm([4.0, 2.0, 2.0])

# Source progression must remain unchanged.
assert [span.beats for span in source.spans] == original_lengths

# Exact total lengths.
assert scalar.length == 8.0
assert cyclic.length == 12.0

# Verify span_at() and events() boundaries for scalar (2, 2, 2, 2).
scalar_events = scalar.events()
assert [(ev.start, ev.length) for ev in scalar_events] == [
	(0.0, 2.0),
	(2.0, 2.0),
	(4.0, 2.0),
	(6.0, 2.0),
]
span_0, start_0, end_0 = scalar.span_at(0.0)
assert (start_0, end_0) == (0.0, 2.0)
assert span_0.label() == "C"

# Verify span_at() and events() boundaries for cyclic ([4, 2, 2] -> [4, 2, 2, 4]).
cyclic_events = cyclic.events()
assert [(ev.start, ev.length) for ev in cyclic_events] == [
	(0.0, 4.0),
	(4.0, 2.0),
	(6.0, 2.0),
	(8.0, 4.0),
]
span_last, start_last, end_last = cyclic.span_at(9.0)
assert (start_last, end_last) == (8.0, 12.0)
assert span_last.label() == "G"

print("Scalar:", [(ev.chord.name(), ev.start, ev.length) for ev in scalar_events])
print("Cyclic:", [(ev.chord.name(), ev.start, ev.length) for ev in cyclic_events])

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=20)


@composition.pattern(channel=SCALAR_CHANNEL, beats=8)
def scalar_part (p: subsequence.PatternBuilder) -> None:

	"""Play the uniform 2-beat harmonic rhythm (8 beats per cycle)."""

	for chord, start, length in scalar.events():
		p.chord(chord, root=60, beat=start, duration=length - 0.1, velocity=82)


@composition.pattern(channel=CYCLIC_CHANNEL, beats=12)
def cyclic_part (p: subsequence.PatternBuilder) -> None:

	"""Play the cycling [4.0, 2.0, 2.0, 4.0] harmonic rhythm (12 beats per cycle)."""

	for chord, start, length in cyclic.events():
		p.chord(chord, root=48, beat=start, duration=length - 0.1, velocity=78)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
