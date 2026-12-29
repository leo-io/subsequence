"""Didactic example 06 - su.threshold deterministic strict density gate.

Demonstrates ``subsequence.sequence_utils.threshold(sequence, cutoff)``
converting a continuous density ramp into deterministic binary gates at
``cutoff=0.25`` and ``cutoff=0.5`` over G-major harmony and bass.

Renders 16 bars to ``06_su_threshold.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BAR_RAMP = ([0.0, 0.25, 0.5, 0.75, 1.0] * 4)[:16]
LOW_STEPS = su.sequence_to_indices(su.threshold(BAR_RAMP, cutoff=0.25))
HIGH_STEPS = su.sequence_to_indices(su.threshold(BAR_RAMP, cutoff=0.5))

composition = subsequence.Composition(bpm=114, key="G", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def low_cutoff_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Gate the tiled ramp at cutoff=0.25 across chord tones."""

	tones = chord.tones(root=67, count=4)
	p.sequence(steps=LOW_STEPS, pitches=[tones[i % len(tones)] for i in range(len(LOW_STEPS))], velocities=(66, 82), durations=0.22)


@composition.pattern(channel=2, beats=4)
def high_cutoff_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Layer the stricter cutoff=0.5 gate an octave above."""

	tones = chord.tones(root=79, count=3)
	p.sequence(steps=HIGH_STEPS, pitches=[tones[i % len(tones)] for i in range(len(HIGH_STEPS))], velocities=(72, 90), durations=0.2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
