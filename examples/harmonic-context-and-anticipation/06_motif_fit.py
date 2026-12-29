"""Didactic example 06 - p.motif harmonic fitting (fit, fit_weights, root).

Demonstrates ``PatternBuilder.motif()`` harmonic fitting parameters across four
4-bar sections:

- ``fit=0.0``: exact written degrees, no chord-tone snapping.
- ``fit=0.5``: probabilistic snapping on strong metric positions.
- ``fit=1.0``: deterministic snapping on default strong beats.
- ``fit=1.0`` with shifted ``fit_weights``: snaps beats 2 and 4 instead.

Renders 16 bars to ``06_motif_fit.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

TEST_MOTIF = subsequence.motif(
	[subsequence.Degree(2), subsequence.Degree(4), subsequence.Degree(7), subsequence.Degree(2)],
	beats=[0.0, 1.0, 2.0, 3.0],
	durations=0.85,
	velocities=[86, 80, 88, 78],
	length=4.0,
)
SHIFTED_WEIGHTS = [0.2, 0.1, 0.9, 0.1, 0.2, 0.1, 0.8, 0.1]

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("fit_zero", bars=4),
	subsequence.Section("fit_half", bars=4),
	subsequence.Section("fit_full", bars=4),
	subsequence.Section("shifted_weights", bars=4),
], loop=True)
composition.harmony(progression=[1, 6, 4, 5], cycle_beats=4)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def fitted_motif (p: subsequence.PatternBuilder) -> None:

	"""Replay the non-chord-tone motif under each fitting regime."""

	sec_name = p.section.name if p.section is not None else "fit_zero"
	if sec_name == "fit_zero":
		p.motif(TEST_MOTIF, beat=0.0, root=60, fit=0.0)
	elif sec_name == "fit_half":
		p.motif(TEST_MOTIF, beat=0.0, root=60, fit=0.5)
	elif sec_name == "fit_full":
		p.motif(TEST_MOTIF, beat=0.0, root=60, fit=1.0)
	else:
		p.motif(TEST_MOTIF, beat=0.0, root=60, fit=1.0, fit_weights=SHIFTED_WEIGHTS)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chord_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice the active harmony so snapped tones stand out clearly."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(56, 70), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
