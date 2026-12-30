"""Didactic example 03 - composition.form_freeze non-destructive graph capture.

Demonstrates ``Composition.form_freeze(sections=4)`` capturing a deterministic
section sequence from a weighted graph form without advancing the live graph
RNG state. Use the captured section lengths to set the render duration.

Run: ``uv run python examples/form-and-macro-structure/03_comp_form_freeze.py``
Inputs: none.
Expected output: displays the frozen plan and renders 16 bars to ``03_comp_form_freeze.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

GRAPH = {
	"intro": (4, [("verse", 1)]),
	"verse": (4, [("chorus", 3), ("bridge", 1)]),
	"chorus": (4, [("verse", 2), ("bridge", 1)]),
	"bridge": (4, [("chorus", 1)]),
}

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=84, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=80, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=88, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(4), velocity=78, duration=0.8),
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=99)
composition.form(GRAPH, start="intro")

FROZEN_FORM = composition.form_freeze(sections=4)

composition.section_chords("intro", ["i", "VI"])
composition.section_chords("verse", ["i", "iv", "VII", "III"])
composition.section_chords("chorus", ["VI", "VII", "i", "i"])
composition.section_chords("bridge", ["iv", "V", "iv", "V"])


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

	"""Play the four-note motif over the current section."""

	p.motif(MOTIF, root=60, velocity=(70, 88), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm A-minor chords for each section."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	print(FROZEN_FORM.describe())
	composition.render(bars=FROZEN_FORM.bars, filename=OUTPUT_MIDI, split_channels=False)
