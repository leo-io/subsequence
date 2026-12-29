"""Didactic example 07 - Degree late resolution and chromatic alteration.

Demonstrates ``Degree(step, octave=0, chroma=0)`` resolving late across
contrasting ``ionian`` and ``aeolian`` sections while preserving octave shifts
and chromatic alterations (``#4``, ``b7``).

Renders 16 bars to ``07_degree.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
DRONE_CHANNEL = 2
CHORD_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("ionian_section", bars=8, scale="ionian"),
	subsequence.Section("aeolian_section", bars=8, scale="aeolian"),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

DEGREE_FIGURE = subsequence.Motif.degrees(
	degrees=[
		subsequence.Degree(1),
		subsequence.Degree(3, octave=1),
		subsequence.Degree(4, chroma=1),
		subsequence.Degree(7, chroma=-1),
	],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[98, 84, 94, 88],
	durations=0.8,
	length=4.0,
)
DRONE = subsequence.Motif.notes(notes=[48], beats=[0.0], velocities=(58, 70), durations=3.7, length=4.0)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def degree_lead (p: subsequence.PatternBuilder) -> None:

	"""Place the identical Degree motif with fit=0.0 across both modes."""

	p.motif(DEGREE_FIGURE, root=60, fit=0.0)


@composition.pattern(channel=DRONE_CHANNEL, beats=4)
def tonic_drone (p: subsequence.PatternBuilder) -> None:

	"""Hold a quiet C3 tonic drone framing the modal colour shift."""

	p.motif(DRONE)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Soft voice-led chords behind the late-resolved Degree motif."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
