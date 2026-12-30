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

SOURCE = subsequence.Motif.generate(
	rhythm=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	length=4.0,
	scale="dorian",
	contour="valley",
	velocities=[92, 76, 86, 74, 90, 82, 72, 84],
	durations=0.42,
	seed=42,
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
def varied_line (p):

	"""Cycle source and each vary() configuration across 16 bars."""

	p.motif(VARIANTS[p.cycle % len(VARIANTS)], root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle C-dorian chords beneath the evolving variations."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.arpeggio(chord, root=36, count=3, spacing=1.0, duration=0.65, velocity=(78, 90), direction="low_to_high")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
