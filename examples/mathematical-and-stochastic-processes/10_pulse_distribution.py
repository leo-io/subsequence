"""Didactic example 10 - Euclidean and Bresenham pulse distribution.

Demonstrates ``generate_euclidean_sequence()``,
``generate_bresenham_sequence()``, and
``generate_bresenham_sequence_weighted()`` driving both drums and harmonic
bass/chord motion across 16 bars.

Renders 16 bars to ``10_pulse_distribution.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
HARMONY_CHANNEL = 1
BASS_CHANNEL = 2
STEPS = 16
VOICE_PITCHES = [36, 38, 42]

EUCLID = {p: su.generate_euclidean_sequence(STEPS, p) for p in (3, 5, 7)}
BRES = {p: su.generate_bresenham_sequence(STEPS, p) for p in (3, 5, 7)}
W_UNDER = su.generate_bresenham_sequence_weighted(STEPS, [0.5, 0.25])
W_OVER = su.generate_bresenham_sequence_weighted(STEPS, [0.6, 0.6, 0.2])

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def pulse_demo (p: subsequence.PatternBuilder) -> None:

	"""Compare Euclidean, Bresenham, and weighted Bresenham rhythms."""

	if p.cycle < 12:
		pulses = (3, 5, 7)[p.cycle // 4]
		seq = EUCLID[pulses] if p.cycle % 2 == 0 else BRES[pulses]
		pitch = 36 if p.cycle % 2 == 0 else 38
		for i, hit in enumerate(seq):
			if hit:
				p.note(pitch=pitch, beat=i * 0.25, velocity=(84, 102), duration=0.12)
	else:
		assigned = W_UNDER if p.cycle < 14 else W_OVER
		for i, voice_idx in enumerate(assigned):
			p.note(pitch=VOICE_PITCHES[voice_idx], beat=i * 0.25, velocity=(74, 92), duration=0.12)


@composition.pattern(channel=HARMONY_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm C-minor harmony framing the pulse distributions."""

	p.chord(chord, root=60, count=3, velocity=(48, 62), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Articulate the active Euclidean bass pulse on chord.bass_note()."""

	pulses = (3, 5, 7)[min(2, p.cycle // 4)]
	low = chord.bass_note(48, octave_offset=-1)
	for i, hit in enumerate(EUCLID[pulses]):
		if hit:
			p.note(low, beat=i * 0.25, velocity=(78, 92), duration=0.22)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
