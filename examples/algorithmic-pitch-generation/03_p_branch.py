"""Didactic example 03 - p.branch fractal tree pitch variations.

Demonstrates ``PatternBuilder.branch(pitches, depth, path, mutation, spacing,
velocity, duration, seed, rng)`` walking binary variation trees over a
C-minor trunk motif with gentle harmony and bass.

Renders 16 bars to ``03_p_branch.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 44
TRUNK = [60, 63, 67, 70, 72, 67, 63, 65]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("depth_two", bars=4),
	subsequence.Section("mutation_contrast", bars=4),
	subsequence.Section("depth_three", bars=8),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Walk depth=2 paths, compare mutation rates, then step depth=3."""

	sec = p.section.name if p.section is not None else "depth_two"
	if sec == "depth_two":
		p.branch(TRUNK, depth=2, path=p.cycle, mutation=0.0, spacing=0.5, velocity=(72, 90), duration=0.4)
	elif sec == "mutation_contrast":
		mut = 0.0 if (p.cycle % 4) < 2 else 0.25
		p.branch(TRUNK, depth=2, path=1, mutation=mut, spacing=0.5, velocity=(72, 90), duration=0.4)
	else:
		p.branch(TRUNK, depth=3, path=p.cycle, mutation=0.0, spacing=0.5, velocity=(72, 90), duration=0.4)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor chords beneath the branching variations."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
