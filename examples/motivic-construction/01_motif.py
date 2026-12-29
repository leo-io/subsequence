"""Didactic example 01 - motif and Motif.degrees scale-relative figures.

Demonstrates ``subsequence.motif()`` and ``Motif.degrees()`` across default
beat spacing, syncopated rests (``None``), parallel velocity/duration/
probability lists, and explicit trailing ``length``.

Paired with a tonic-fifth bass anchor and soft voice-led chords.

Renders 16 bars to ``01_motif.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
CHORD_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

SIMPLE = subsequence.motif([1, 3, 5, 3])
SYNCOPATED = subsequence.Motif.degrees(
	degrees=[1, None, 3, 5],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=(82, 100),
	durations=0.5,
	length=4.0,
)
PROBABILISTIC = subsequence.motif(
	degrees=[5, 6, 4, 2],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[104, 72, 92, 82],
	durations=[0.75, 0.35, 0.55, 0.5],
	probabilities=[1.0, 0.6, 1.0, 0.7],
	length=4.0,
)
ANCHOR = subsequence.motif(degrees=[1, 5], beats=[0.0, 2.0], velocities=(68, 82), durations=1.5, length=4.0)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Cycle simple, syncopated, and probabilistic degree motifs."""

	choices = (SIMPLE, SYNCOPATED, SIMPLE.transpose(steps=2), PROBABILISTIC)
	p.motif(choices[p.cycle % len(choices)], root=60)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass_anchor (p: subsequence.PatternBuilder) -> None:

	"""Anchor each bar with a scale-degree tonic-fifth bass motif."""

	p.motif(ANCHOR, root=48)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle voice-led chords beneath the degree motifs."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
