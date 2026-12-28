"""Didactic example 05 - Motif.slice fragmentation and window extraction.

Focuses on ``Motif.slice(start, end)``:

- ``start: float``: Inclusive start beat of the extraction window.
- ``end: float``: Exclusive end beat of the extraction window.

Uses half-open window semantics ``[start, end)``: events starting inside the
window are kept and shifted by ``-start``. A note sitting exactly on the split
boundary ``beat=2.0`` appears exclusively in the second slice ``[2.0, 4.0)`` at
local beat ``0.0``. ``m.slice(0.0, m.length)`` preserves every event.

Renders 16 bars to ``05_motif_slice.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=114, key="E", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

source = subsequence.Motif.degrees(
	[1, 3, 5, 6, 5, 4, 2],
	beats=[0.0, 0.75, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[94, 78, 86, 102, 84, 76, 82],
	durations=[0.6, 0.5, 0.45, 0.45, 0.4, 0.4, 0.45],
	length=4.0,
)
original_events = source.events

first_half = source.slice(0.0, 2.0)
second_half = source.slice(2.0, 4.0)
full_slice = source.slice(0.0, source.length)

assert source.events == original_events
assert full_slice == source

# Boundary note at beat=2.0 (degree 6) belongs exclusively to [2.0, 4.0) at local beat 0.0.
assert first_half.length == 2.0
assert second_half.length == 2.0
assert first_half.onsets() == [0.0, 0.75, 1.5]
assert second_half.onsets() == [0.0, 0.5, 1.0, 1.5]
assert second_half.events[0].pitch == subsequence.Degree(6)
assert len(first_half.events) + len(second_half.events) == len(source.events)

bar_variants = [
	source,
	first_half + first_half,
	second_half + second_half,
	second_half + first_half,
]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def fragmented_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle full motif and recombined half-open slices."""

	p.phrase(bar_variants[p.cycle % 4], root=64, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
