"""Didactic example 01 - Composition tempo, time signature, and bar duration.

Demonstrates ``Composition(bpm, time_signature)`` governing bar length
(``comp.bar_beats == numerator * 4 / denominator``) and wall-clock duration
across a musical 4/4 pulse paired with C-major harmony and bass.

Renders 16 bars to ``01_composition.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PULSE_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=PULSE_CHANNEL, bars=1)
def metric_pulse (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Accent the downbeat and pulse quarter notes across p.bar_beats."""

	tones = chord.tones(root=60, count=4)
	beat = 0.0
	idx = 0
	while beat < p.bar_beats:
		vel = (92, 104) if beat == 0.0 else (66, 78)
		pitch = tones[-1] + 12 if beat == 0.0 else tones[idx % len(tones)]
		p.note(pitch, beat=beat, duration=min(0.5, p.bar_beats - beat), velocity=vel)
		beat += 1.0
		idx += 1


@composition.pattern(channel=CHORD_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=min(3.2, p.bar_beats - 0.2), velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
