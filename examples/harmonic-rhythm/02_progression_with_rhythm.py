"""Didactic example 02 - Progression.with_rhythm duration reshaping.

Demonstrates ``Progression.with_rhythm(beats)`` reshaping a single resolved
progression into both a uniform scalar rhythm (``2.0`` beats each, total 8)
and a cycling list rhythm (``[4.0, 2.0, 2.0]``, wrapping to total 12).

Both timelines run simultaneously in contrasting registers so their polyrhythmic
3:2 relationship is clearly audible.

Renders 16 bars to ``02_progression_with_rhythm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALAR_CHANNEL = 1
CYCLIC_CHANNEL = 2
BASS_CHANNEL = 3

SOURCE = subsequence.progression(["I", "vi", "IV", "V"]).resolve("C")
SCALAR = SOURCE.with_rhythm(2.0)
CYCLIC = SOURCE.with_rhythm([4.0, 2.0, 2.0])

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=20)


@composition.pattern(channel=SCALAR_CHANNEL, beats=8, voice_leading=True)
def scalar_part (p: subsequence.PatternBuilder) -> None:

	"""Play the uniform 2-beat harmonic rhythm (8 beats per cycle)."""

	for chord, start, length in SCALAR.events():
		p.strum(chord, root=60, count=4, beat=start, spacing=0.03, direction="low_to_high", duration=length - 0.15, velocity=(64, 80))


@composition.pattern(channel=CYCLIC_CHANNEL, beats=12, voice_leading=True)
def cyclic_part (p: subsequence.PatternBuilder) -> None:

	"""Play the cycling [4.0, 2.0, 2.0, 4.0] rhythm (12 beats per cycle)."""

	for chord, start, length in CYCLIC.events():
		p.chord(chord, root=48, count=3, beat=start, duration=length - 0.2, velocity=(58, 72))


@composition.pattern(channel=BASS_CHANNEL, beats=12)
def cyclic_bass (p: subsequence.PatternBuilder) -> None:

	"""Anchor the 12-beat cycling rhythm in the bass register."""

	for chord, start, length in CYCLIC.events():
		p.note(chord.bass_note(48, octave_offset=-1), beat=start, duration=length - 0.25, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
