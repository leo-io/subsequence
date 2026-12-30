"""Didactic example 03 - p.branch fractal tree pitch variations.

Demonstrates ``PatternBuilder.branch(pitches, depth, path, mutation, spacing,
velocity, duration, seed, rng)`` walking binary variation trees over a
C-minor trunk motif with gentle harmony and bass.

Renders 16 bars to ``03_p_branch.mid``.
"""

import pathlib
import random

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 44
SCALE = subsequence.scale_notes("C", "minor", low=60, high=73)
_WALK_RNG = random.Random(SEED)
_idx = 0
TRUNK = [SCALE[_idx]]
for _ in range(7):
	_step = su.weighted_choice([(-2, 1.0), (-1, 3.0), (1, 3.0), (2, 1.0)], _WALK_RNG)
	_idx = max(0, min(len(SCALE) - 1, _idx + _step))
	TRUNK.append(SCALE[_idx])

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("depth_two", bars=4),
	subsequence.Section("mutation_contrast", bars=4),
	subsequence.Section("depth_three", bars=8),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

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
def pad (p, chord):

	"""Sustain gentle C-minor chords beneath the branching variations."""

	p.strum(chord, root=48, count=4, spacing=0.06, direction="high_to_low", velocity=(44, 56), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.bresenham(chord.bass_note(48, octave_offset=-1), pulses=3, velocity=(80, 92), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
