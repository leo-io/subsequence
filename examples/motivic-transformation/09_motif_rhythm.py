"""Didactic example 09 - Motif.rhythm and Motif.onsets skeleton extraction.

Demonstrates ``Motif.rhythm()`` stripping pitches and controls while keeping
timing, durations, velocities, and probabilities so the skeleton can be
repitched. After eight bars, use only the onsets to generate a new line.

Renders 16 bars to ``09_motif_rhythm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MELODY_CHANNEL = 1
SKELETON_CHANNEL = 2
CHORD_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

SOURCE = (
	subsequence.Motif.degrees(
		[1, 3, 5, 4, 2, 6, 5],
		beats=[0.0, 0.5, 1.25, 1.75, 2.5, 3.0, 3.5],
		velocities=[94, 74, 86, 80, 72, 90, 82],
		durations=[0.4, 0.5, 0.35, 0.5, 0.4, 0.35, 0.4],
		probabilities=[1.0, 0.95, 1.0, 0.9, 1.0, 0.95, 1.0],
		length=4.0,
	)
	& subsequence.Motif.cc_ramp(74, 20, 118, beat_start=0.0, beat_end=4.0, length=4.0)
)
SKELETON = SOURCE.rhythm()
REPITCHED = SKELETON.pitched(subsequence.Degree(1))


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def melodic_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original melody with its embedded CC74 sweep."""

	p.motif(SOURCE, root=62, fit=0.0)


@composition.pattern(channel=SKELETON_CHANNEL, beats=4)
def skeleton_part (p: subsequence.PatternBuilder) -> None:

	"""Contrast a fixed degree with a fresh melody on the same attacks."""

	if p.cycle < 8:
		p.motif(REPITCHED, root=50, fit=0.0)
	else:
		answer = subsequence.Motif.generate(
			rhythm=SOURCE.onsets(), length=4, scale="minor", end_on=1, rng=p.rng,
		)
		p.motif(answer, root=50, velocity=(60, 76), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle D-minor harmony tying both lines together."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
