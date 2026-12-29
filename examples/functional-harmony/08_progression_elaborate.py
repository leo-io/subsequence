"""Didactic example 08 - Progression.elaborate fifths-based elaboration.

Demonstrates ``Progression.elaborate(depth=1, seed=None)`` applying recursive
fifths-based approach chords inside a fixed total progression duration:

- ``depth=0``: Identity.
- ``depth=1``: Splits targets into ``[V7/X, X]``.
- ``depth=2``: Expands into ``[ii/X, V7/X, X]``.
- ``depth=3``: Deeper chain with seeded tritone substitutions.

Using ``p.progression()`` ensures every subdivided approach chord is heard at
its true carved-out timing across the 16-bar build.

Renders 16 bars to ``08_progression_elaborate.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

BASE = subsequence.progression(["C", "Am", "Dm", "G"], beats=4.0)
ELABORATIONS = [
	BASE.elaborate(depth=0, seed=42),
	BASE.elaborate(depth=1, seed=42),
	BASE.elaborate(depth=2, seed=42),
	BASE.elaborate(depth=3, seed=42),
]

composition = subsequence.Composition(bpm=100, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("depth_0", bars=4),
	subsequence.Section("depth_1", bars=4),
	subsequence.Section("depth_2", bars=4),
	subsequence.Section("depth_3", bars=4),
], loop=True)
composition.harmony(progression=BASE, cycle_beats=4)


def _active_elaboration (p: subsequence.PatternBuilder) -> subsequence.Progression:

	"""Return the elaborated progression matching the current section."""

	names = ("depth_0", "depth_1", "depth_2", "depth_3")
	name = p.section.name if p.section is not None else "depth_0"
	return ELABORATIONS[names.index(name)]


@composition.pattern(channel=CHORD_CHANNEL, bars=4, voice_leading=True)
def chords (p: subsequence.PatternBuilder) -> None:

	"""Place every approach and target chord at its exact elaborated timing."""

	for event in _active_elaboration(p).events():
		p.strum(event.chord, root=60, count=4, beat=event.start, spacing=0.03, direction="low_to_high", velocity=(64, 84), duration=max(0.25, event.length - 0.1))


@composition.pattern(channel=BASS_CHANNEL, bars=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Walk the root of each elaborated secondary dominant and target."""

	for event in _active_elaboration(p).events():
		p.note(event.chord.bass_note(48, octave_offset=-1), beat=event.start, velocity=(82, 94), duration=max(0.25, event.length - 0.15))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
