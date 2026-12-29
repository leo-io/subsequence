"""Didactic example 04 - su.perlin_1d and su.perlin_1d_sequence.

Demonstrates ``subsequence.sequence_utils.perlin_1d_sequence()`` generating
continuous gradient-noise trajectories across bar boundaries, comparing fine
(``spacing=0.05``) drift against coarse (``spacing=0.6``) modulation over
C-minor harmony and bass.

Renders 16 bars to ``04_su_perlin_1d.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 7
PITCHES = [60, 62, 63, 65, 67, 70, 72]

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("fine_drift", bars=8),
	subsequence.Section("coarse_modulation", bars=8),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def perlin_line (p: subsequence.PatternBuilder) -> None:

	"""Compare fine (0.05) and coarse (0.6) Perlin 1D trajectories."""

	coarse = p.section is not None and p.section.name == "coarse_modulation"
	spacing = 0.6 if coarse else 0.05
	start = p.memory.get("x", 0.0)
	p.memory["x"] = start + p.grid * spacing
	curve = su.perlin_1d_sequence(start=start, spacing=spacing, count=p.grid, seed=SEED)

	for i, val in enumerate(curve):
		pitch = PITCHES[min(len(PITCHES) - 1, int(val * len(PITCHES)))]
		p.note(pitch=pitch, beat=i * 0.25, velocity=round(50 + val * 62), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the Perlin contour."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	level = su.perlin_1d(p.bar * 0.15, seed=SEED)
	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=round(76 + 20 * level))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
