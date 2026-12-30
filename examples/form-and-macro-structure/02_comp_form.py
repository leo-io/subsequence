"""Didactic example 02 - comp.form weighted graph transitions.

Demonstrates ``Composition.form()`` running a weighted transition graph with
``start="intro"`` and form-level ``key="D", scale="dorian"`` defaults, paired
with voice-led chords, bass, and a five-note Euclidean melody.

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

MOTIF = subsequence.Motif.generate(
	rhythm=subsequence.Motif.euclidean(5, 8, pitch=1, length=4.0).onsets(),
	scale="dorian",
	contour="arch",
	durations=0.55,
	seed=42,
)

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=42)
composition.form(GRAPH, start="intro", key="D", scale="dorian")
composition.section_chords("intro", subsequence.Progression.generate(style="dorian_minor", bars=2, seed=41))
composition.section_chords("verse", subsequence.Progression.generate(style="dorian_minor", bars=4, seed=42))
composition.section_chords("chorus", subsequence.Progression.generate(style="dorian_minor", bars=4, seed=43))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

	"""Play the motif inside the graph form's D-dorian tonal default."""

	p.motif(MOTIF, root=60, velocity=(72, 84), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm voice-led chords tracking the graph traversal."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Adapt Euclidean bass density to the active graph node."""

	pulses_by_section = {"intro": 2, "verse": 3, "chorus": 5}
	pulses = pulses_by_section.get(p.section.name if p.section else "intro", 2)
	p.euclidean(chord.bass_note(48, octave_offset=-1), pulses, velocity=(78, 92), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
