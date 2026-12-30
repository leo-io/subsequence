"""Didactic example 02 - comp.data and p.data shared composition state.

Demonstrates ``composition.data`` / ``p.data`` coordinating two patterns on a
shared composition-wide dictionary: ``pattern_a`` publishes its occupied
sixteenth-note steps and ``pattern_b`` fills only the complement.

Renders 16 bars to ``02_shared_data.mid``.
"""

import pathlib
import typing

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PATTERN_A_CHANNEL = 1
PATTERN_B_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)
composition.form([
	subsequence.Section("sparse", bars=4, energy=0.35),
	subsequence.Section("build", bars=4, energy=0.6),
	subsequence.Section("peak", bars=4, energy=0.9),
	subsequence.Section("settle", bars=4, energy=0.45),
], loop=True)
composition.data["steps"] = []


@composition.pattern(channel=PATTERN_A_CHANNEL, steps=16, step_duration=0.25)
def pattern_a (p, chord):

	"""Publish energy-scaled occupied steps to p.data and play upper chord tones."""

	pulses = max(3, min(11, round(3 + p.energy * 7)))
	mask = su.generate_euclidean_sequence(16, pulses) if p.cycle % 2 == 0 else su.generate_bresenham_sequence(16, pulses)
	used = su.sequence_to_indices(su.displace(mask, p.cycle % 4))
	p.data["steps"] = used
	tones = chord.tones(root=62, count=4)
	p.sequence(steps=used, pitches=[tones[s % len(tones)] for s in used], grid=16, velocities=(78, 94), durations=0.18)


@composition.pattern(channel=PATTERN_B_CHANNEL, steps=16, step_duration=0.25)
def pattern_b (p, chord):

	"""Fill the complement steps in a lower register."""

	used = p.data["steps"]
	complement = [i for i in range(16) if i not in used]
	tones = chord.tones(root=50, count=3)
	p.sequence(steps=complement, pitches=[tones[s % len(tones)] for s in complement], grid=16, velocities=(56, 70), durations=0.16)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle D-minor harmony tying the hocketing voices together."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
