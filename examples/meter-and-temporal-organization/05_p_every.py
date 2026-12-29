"""Didactic example 05 - p.every cycle-based transformations.

Demonstrates ``PatternBuilder.every(n, fn)`` stacking rotation and reversal
on both a 1-bar and a 2-bar pattern over C-major harmony and bass.

Renders 16 bars to ``05_p_every.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


def _place_motif (p: subsequence.PatternBuilder, chord: subsequence.Chord, root: int) -> None:

	"""Place an asymmetric four-note chord-tone motif."""

	tones = chord.tones(root=root, count=4)
	for idx, offset in enumerate((0.0, 0.5, 1.5, 2.5)):
		p.note(tones[idx % len(tones)], beat=offset, duration=0.38, velocity=(70 + idx * 5, 82 + idx * 5))


@composition.pattern(channel=1, bars=1)
def one_bar_every (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Rotate every 2 cycles and reverse every 4 cycles on a 1-bar pattern."""

	_place_motif(p, chord, root=60)
	p.every(2, lambda builder: builder.rotate(1))
	p.every(4, lambda builder: builder.reverse())


@composition.pattern(channel=2, bars=2)
def two_bar_every (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply the same cycle intervals to a 2-bar pattern in a lower register."""

	_place_motif(p, chord, root=48)
	p.every(2, lambda builder: builder.rotate(1))
	p.every(4, lambda builder: builder.reverse())


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
