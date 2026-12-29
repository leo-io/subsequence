"""Didactic example 10 - p.motif placement options and control ramps.

Demonstrates ``PatternBuilder.motif()`` options (``beat``, ``span``, ``root``,
``velocity``, ``fit``, ``fit_weights``, and ``resolution``) on a motif carrying
an embedded CC74 filter ramp, paired with voice-led harmony and bass.

Renders 16 bars to ``10_p_motif.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

BASE_MOTIF = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=98, duration=0.5),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.Degree(2), velocity=80, duration=0.5),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(4), velocity=92, duration=0.5),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.Degree(6), velocity=86, duration=0.5),
	],
	length=4.0,
	controls=(
		subsequence.ControlEvent(
			beat=0.0,
			signal=subsequence.motifs.CC(74),
			start=20,
			end=116,
			span=4.0,
			shape="linear",
		),
	),
)
CUSTOM_WEIGHTS = [1.0, 0.25, 0.85, 0.25, 0.9, 0.25, 0.75, 0.25]


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def motif_placement (p: subsequence.PatternBuilder) -> None:

	"""Cycle beat/span, root, velocity, fit/fit_weights, and resolution."""

	phase = p.cycle % 8
	if phase == 0:
		p.motif(BASE_MOTIF, beat=0.0, span=2.0, root=60)
	elif phase == 1:
		p.motif(BASE_MOTIF, beat=1.0, span=2.0, root=60)
	elif phase == 2:
		p.motif(BASE_MOTIF, root=48)
	elif phase == 3:
		p.motif(BASE_MOTIF, root=72)
	elif phase == 4:
		p.motif(BASE_MOTIF, root=60, velocity=None)
	elif phase == 5:
		p.motif(BASE_MOTIF, root=60, velocity=84)
	elif phase == 6:
		p.motif(BASE_MOTIF, root=60, fit=0.0, fit_weights=CUSTOM_WEIGHTS, resolution=1)
	else:
		p.motif(BASE_MOTIF, root=60, fit=1.0, fit_weights=CUSTOM_WEIGHTS, resolution=8)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support the placed motifs with gentle voice-led chords."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
