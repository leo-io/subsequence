"""Didactic example 06 - p.invert chromatic reflection around a pivot.

Demonstrates ``PatternBuilder.invert(pivot=60)`` reflecting every note
chromatically as ``2 * pivot - pitch``. Because reflection is an involution,
applying ``p.invert()`` twice restores the original phrase verbatim.

Four sections present the original line, its single inversion, double
inversion, and bar-by-bar mirror dialogue against a soft middle-C axis drone.

Renders 16 bars to ``06_p_invert.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PHRASE_CHANNEL = 1
PIVOT_CHANNEL = 2
CHORD_CHANNEL = 3

PIVOT = 60
MOTIF = subsequence.motif(
	[
		subsequence.Degree(1),
		subsequence.Degree(3),
		subsequence.Degree(5),
		subsequence.Degree(2),
		subsequence.Degree(5, octave=-1),
		subsequence.Degree(6, octave=-1),
		subsequence.Degree(1),
		subsequence.Degree(7),
	],
	beats=[i * 0.5 for i in range(8)],
	durations=0.42,
	velocities=[88, 74, 80, 72, 76, 70, 86, 78],
	length=4.0,
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("original", bars=4),
	subsequence.Section("inverted", bars=4),
	subsequence.Section("restored", bars=4),
	subsequence.Section("mirror_dialogue", bars=4),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=PHRASE_CHANNEL, beats=4)
def inverted_phrase (p: subsequence.PatternBuilder) -> None:

	"""Compare original, single inversion, double inversion, and alternation."""

	p.motif(MOTIF, root=PIVOT, fit=0.0)

	sec_name = p.section.name if p.section is not None else "original"
	if sec_name == "inverted":
		p.invert(pivot=PIVOT)
	elif sec_name == "restored":
		p.invert(pivot=PIVOT)
		p.invert(pivot=PIVOT)
	elif sec_name == "mirror_dialogue" and p.cycle % 2 == 1:
		p.invert(pivot=PIVOT)


@composition.pattern(channel=PIVOT_CHANNEL, beats=4)
def pivot_drone (p: subsequence.PatternBuilder) -> None:

	"""Hold the middle-C pivot softly as an audible mirror axis."""

	p.note(PIVOT, beat=0.0, duration=3.5, velocity=(44, 54))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support the mirror dialogue with gentle voice-led chords."""

	p.chord(chord, root=48, count=3, velocity=(50, 62), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
