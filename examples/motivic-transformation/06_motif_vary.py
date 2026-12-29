"""Didactic example 06 - Motif.vary controlled pitch variation.

Demonstrates ``Motif.vary(notes, position, keep_contour, seed, rng)`` cycling
variations across ``"start"``, ``"end"``, and ``"anywhere"`` positions and
contrasting free nudges with ``keep_contour=True`` over C-dorian harmony.

Renders 16 bars to ``06_motif_vary.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)

SOURCE = subsequence.Motif.degrees(
	[1, 3, 5, 4, 6, 5, 2, 1],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[92, 76, 86, 74, 90, 82, 72, 84],
	durations=0.42,
	length=4.0,
)
VARIANTS = [
	SOURCE,
	SOURCE.vary(notes=1, position="end", seed=42),
	SOURCE.vary(notes=3, position="end", seed=42),
	SOURCE.vary(notes=2, position="start", seed=42),
	SOURCE.vary(notes=2, position="end", seed=42),
	SOURCE.vary(notes=2, position="anywhere", seed=42),
	SOURCE.vary(notes=3, position="anywhere", keep_contour=False, seed=42),
	SOURCE.vary(notes=3, position="anywhere", keep_contour=True, seed=42),
]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def varied_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source and each vary() configuration across 16 bars."""

	p.motif(VARIANTS[p.cycle % len(VARIANTS)], root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-dorian chords beneath the evolving variations."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
