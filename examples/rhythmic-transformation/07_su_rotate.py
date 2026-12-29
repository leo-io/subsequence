"""Example 07 - su.rotate and su.displace circular shifts.

Showcases ``subsequence.sequence_utils.rotate()`` (sparse index shifts) and
``subsequence.sequence_utils.displace()`` (dense list phase shifts) shifting
the same asymmetric rimshot rhythm across four sections - paired with
voice-led harmony and bass.

Renders 16 bars to ``07_su_rotate.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "rimshot": 37}
LENGTH = 16
INDICES = [0, 3, 14, 15]
SEQUENCE = [1 if i in INDICES else 0 for i in range(LENGTH)]
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Bb7", "Cm7"], cycle_beats=4)
composition.form([
	subsequence.Section("origin", bars=4, energy=0.50),
	subsequence.Section("shift_right", bars=4, energy=0.68),
	subsequence.Section("shift_left", bars=4, energy=0.80),
	subsequence.Section("full_cycle", bars=4, energy=0.62),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led harmonic layer supporting the shifted rimshot."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root bass anchoring the downbeat and beat 3."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.2, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.2, velocity=(76, 90))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def rotated_drums (p: subsequence.PatternBuilder) -> None:

	"""Compare sparse su.rotate and dense su.displace shifts."""

	shifts = {"origin": 0, "shift_right": 1, "shift_left": -1, "full_cycle": 16}
	name = p.section.name if p.section else "origin"
	shift = shifts[name]

	p.hit_steps("kick", [0, 4, 8, 12], velocity=(78, 90), duration=0.25, grid=LENGTH)
	hits = sorted(su.rotate(INDICES, shift, LENGTH)) if p.cycle % 2 == 0 else su.sequence_to_indices(su.displace(SEQUENCE, shift))
	p.hit_steps("rimshot", hits, velocity=(92, 106), duration=0.125, grid=LENGTH)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
