"""Didactic example 05 - p.duration uniform gate override.

Demonstrates ``PatternBuilder.duration(beats)`` overwriting mixed original
note lengths with a uniform crisp (``0.25``) or quarter-note (``1.0``) gate,
paired with gentle C-major harmony and bass.

Renders 16 bars to ``05_p_duration.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BASS_CHANNEL = 2
ORIGINALS = [0.1, 0.5, 1.25, 0.25]
OVERRIDES: typing.List[typing.Optional[float]] = [None, 0.25, 1.0, 0.25]

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=CHANNEL, beats=4)
def phrase (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place mixed-duration chord tones and optionally apply p.duration()."""

	for idx, (pitch, original) in enumerate(zip(chord.tones(root=60, count=4), ORIGINALS)):
		p.note(pitch, beat=idx * 1.0, velocity=(74, 92), duration=original)

	override = OVERRIDES[(p.cycle // 4) % len(OVERRIDES)]
	if override is not None:
		p.duration(override)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
