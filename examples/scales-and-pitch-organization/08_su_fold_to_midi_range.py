"""Didactic example 08 - su.fold_to_midi_range octave-displacement folding.

Demonstrates ``subsequence.sequence_utils.fold_to_midi_range(pitch, low, high)``
keeping extreme MIDI pitches inside ``[low, high]`` while preserving
pitch-class identity whenever the span is at least one octave wide.

Folded chord tones play across the middle octave while subtle reference notes
echo the wide source contour in the second half.

Renders 16 bars to ``08_su_fold_to_midi_range.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FOLDED_CHANNEL = 1
REFERENCE_CHANNEL = 2
BASS_CHANNEL = 3

LOW = 54
HIGH = 69
EXTREME_PITCHES = [12, 36, 48, 52, 55, 60, 64, 79, 96, 108, 120]
FOLDED = [su.fold_to_midi_range(pitch, low=LOW, high=HIGH) for pitch in EXTREME_PITCHES]

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=FOLDED_CHANNEL, beats=4)
def folded_register (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Fold wide chord-tone stacks cleanly into [54, 69]."""

	raw = [tone + (i - 2) * 12 for i, tone in enumerate(chord.tones(root=60, count=5))]
	folded = [su.fold_to_midi_range(pitch, low=LOW, high=HIGH) for pitch in raw]
	p.arpeggio(folded, beat=0.0, span=3.5, spacing=0.5, velocity=(66, 86), direction="low_to_high_and_back")


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def folded_source_echo (p: subsequence.PatternBuilder) -> None:

	"""Echo the folded extreme-pitch motif during the second half."""

	if p.cycle >= 8:
		spacing = 4.0 / len(FOLDED)
		for i, pitch in enumerate(FOLDED):
			p.note(pitch, beat=i * spacing, duration=spacing * 0.65, velocity=(50, 66))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support the folded register with a grounded bass line."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
