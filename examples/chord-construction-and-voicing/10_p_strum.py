"""Didactic example 10 - p.strum: staggered chord attacks and directions.

Demonstrates ``PatternBuilder.strum()`` across its four directions
(``"forward"``, ``"reverse"``, ``"low_to_high"``, ``"high_to_low"``), varying
``spacing``, ``count``, automatic ``voice_leading=True``, and release
policies (``sustain=True``, ``legato=0.9``, ``detached=0.15``).

An unsorted pitch list opens the first section so input-order and pitch-sorted
directions contrast immediately; later sections strum the active harmony chord.

Renders 16 bars to ``10_p_strum.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STRUM_CHANNEL = 1
BASS_CHANNEL = 2

UNSORTED_VOICING = [67, 60, 71, 64]
DIRECTIONS = ["forward", "reverse", "low_to_high", "high_to_low"]
PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

composition = subsequence.Composition(bpm=88, key="C", scale="ionian", seed=10)
composition.form([
	subsequence.Section("tight_unsorted", bars=4),
	subsequence.Section("wide_unsorted", bars=4),
	subsequence.Section("harmony_voicings", bars=4),
	subsequence.Section("release_policies", bars=4),
], loop=True)
composition.harmony(progression=PROG, cycle_beats=4)


@composition.pattern(channel=STRUM_CHANNEL, beats=4, voice_leading=True)
def strums (p, chord):

	"""Contrast p.strum() directions, spacings, voicings and release policies."""

	name = p.section.name if p.section is not None else "tight_unsorted"
	deck = p.memory.get("direction_deck")
	if not deck:
		deck = su.shuffled_choices(DIRECTIONS, len(DIRECTIONS), p.rng)
	direction = deck.pop(0)
	p.memory["direction_deck"] = deck

	if name == "tight_unsorted":
		p.strum(UNSORTED_VOICING, velocity=(70, 88), spacing=0.025, direction=direction, duration=1.5, beat=0.0)
		p.strum(UNSORTED_VOICING, velocity=(64, 80), spacing=0.025, direction=direction, duration=1.5, beat=2.0)
	elif name == "wide_unsorted":
		p.strum(UNSORTED_VOICING, velocity=(70, 88), spacing=0.08, direction=direction, duration=1.6, beat=0.0)
		p.strum(UNSORTED_VOICING, velocity=(62, 78), spacing=0.08, direction="high_to_low", duration=1.4, beat=2.0)
	elif name == "harmony_voicings":
		p.strum(chord, root=60, count=4, velocity=(68, 86), spacing=0.05, direction="low_to_high", legato=0.9, beat=0.0)
		p.strum(chord, root=60, count=4, velocity=(64, 80), spacing=0.05, direction="high_to_low", legato=0.9, beat=2.0)
	else:
		if p.cycle % 2 == 0:
			p.strum(chord, root=60, count=5, velocity=(66, 84), spacing=0.06, direction="low_to_high", sustain=True, beat=0.0)
		else:
			p.strum(chord, root=60, count=4, velocity=(66, 84), spacing=0.06, direction="high_to_low", detached=0.15, beat=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Provide a soft low root pulse underneath the strums."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(82, 92), duration=3.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
