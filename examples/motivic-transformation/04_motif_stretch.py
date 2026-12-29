"""Didactic example 04 - Motif.stretch and Motif.quantize.

Demonstrates rhythmic augmentation/diminution (``stretch(factor)``) and
round-half-up grid snapping (``quantize(grid)``) on an off-grid A-minor motif
with an embedded CC74 sweep, paired with harmony and bass.

Renders 16 bars to ``04_motif_stretch.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

SOURCE = (
	subsequence.Motif.degrees(
		[1, 3, 5, 4, 2],
		beats=[0.25, 1.12, 2.38, 3.15, 3.8],
		velocities=[92, 78, 86, 74, 84],
		durations=[0.4, 0.35, 0.45, 0.3, 0.25],
		length=4.0,
	)
	& subsequence.Motif.cc_ramp(control=74, start=32, end=112, beat_start=0.0, beat_end=4.0, length=4.0)
)
AUGMENTED = SOURCE.stretch(2.0)
DIMINISHED = SOURCE.stretch(0.5)
QUANT_8TH = SOURCE.quantize(0.5)
QUANT_16TH = SOURCE.quantize(0.25)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def rhythmic_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, double-time, half-time, and quantized variants."""

	phase = p.cycle % 4
	if phase == 0:
		p.motif(SOURCE, root=57, fit=0.0)
	elif phase == 1:
		p.phrase(DIMINISHED + DIMINISHED, root=57, fit=0.0)
	elif phase == 2:
		p.motif(AUGMENTED.slice(0.0, 4.0), root=57, fit=0.0)
	else:
		p.motif(QUANT_8TH if p.cycle < 12 else QUANT_16TH, root=57, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle A-minor harmony beneath the rhythmic transforms."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
