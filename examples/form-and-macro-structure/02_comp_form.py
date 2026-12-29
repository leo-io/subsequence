"""Didactic example 02 - comp.form end modes and weighted graph forms.

Demonstrates ``Composition.form()`` running a weighted transition graph with
``start="intro"`` and form-level ``key="D", scale="dorian"`` defaults, paired
with voice-led chords, bass, and energy-scaled melody.

Renders 16 bars to ``02_comp_form.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

GRAPH = {
	"intro": (4, [("verse", 1)]),
	"verse": (4, [("chorus", 2), ("verse", 1)]),
	"chorus": (4, [("verse", 1)]),
}

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=86, duration=0.75),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=78, duration=0.75),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=84, duration=0.75),
		subsequence.MotifEvent(3.0, subsequence.Degree(4), velocity=76, duration=0.75),
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=42)
composition.form(GRAPH, start="intro", key="D", scale="dorian")
composition.section_chords("intro", ["i", "VII"])
composition.section_chords("verse", ["i", "IV", "i", "VII"])
composition.section_chords("chorus", ["III", "VII", "i", "IV"])


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play the motif inside the graph form's D-dorian tonal default."""

	vel = round(64 + 28 * p.energy)
	p.motif(MOTIF, root=60, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm voice-led chords tracking the graph traversal."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
