"""Didactic example 07 - su.fold modulo wrap vs triangular reflect.

Demonstrates ``subsequence.sequence_utils.fold(sequence, low, high, mode)``
contrasting ``mode="wrap"`` (half-open ``[low, high)``) against
``mode="reflect"`` (closed ``[low, high]``).

Both modes fold an expanding melodic contour into a single octave above C4
over a soft bass pedal and sustained octave frame.

Renders 16 bars to ``07_su_fold.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FOLD_CHANNEL = 1
FRAME_CHANNEL = 2
BASS_CHANNEL = 3

RAW_OFFSETS = [-15, -1, 0, 4, 7, 11, 12, 13, 19, 24, 27]
WRAPPED = su.fold(RAW_OFFSETS, low=0, high=12, mode="wrap")
REFLECTED = su.fold(RAW_OFFSETS, low=0, high=12, mode="reflect")

composition = subsequence.Composition(bpm=112, key="C", scale="chromatic", seed=42)
composition.form([
	subsequence.Section("wrap_mode", bars=8),
	subsequence.Section("reflect_mode", bars=8),
], loop=True)
composition.harmony(style="suspended", cycle_beats=4)


@composition.pattern(channel=FOLD_CHANNEL, beats=4)
def folded_line (p: subsequence.PatternBuilder) -> None:

	"""Alternate wrapped and reflected contours with dynamic phrasing."""

	in_reflect = p.section is not None and p.section.name == "reflect_mode"
	values = REFLECTED if in_reflect else WRAPPED
	spacing = 4.0 / len(values)
	for i, val in enumerate(values):
		accent = (78, 92) if val in (0, 12) else (62, 76)
		p.note(60 + val, beat=i * spacing, duration=spacing * 0.85, velocity=accent)


@composition.pattern(channel=FRAME_CHANNEL, beats=4)
def octave_frame (p: subsequence.PatternBuilder) -> None:

	"""Frame the [0, 12] folding span with quiet C4 and C5 tones."""

	p.note(60, beat=0.0, duration=3.5, velocity=(40, 48))
	p.note(72, beat=0.0, duration=3.5, velocity=(40, 48))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground the folded melody with a slow harmonic bass."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.3, velocity=(74, 84))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
