"""Example 07 - p.thue_morse aperiodic self-similar binary rhythm.

Showcases ``PatternBuilder.thue_morse()`` using ``popcount(i) % 2`` across
four sections, progressing from single-voice fixed offset to complementary
two-voice output, advancing block complement offsets, and a sliding window
with trigger probability - paired with voice-led harmony and bass.

Renders 16 bars to ``07_p_thue_morse.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.2)
composition.form([
	subsequence.Section("single", bars=4, energy=0.45),
	subsequence.Section("complement", bars=4, energy=0.65),
	subsequence.Section("block_flip", bars=4, energy=0.80),
	subsequence.Section("sliding", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def chords (p, chord):

	"""Voice-led chords providing harmonic lift above the binary groove."""

	low = int(52 + p.energy * 14)
	p.broken_chord(chord, root=60, order=[0, 1, 2] if p.energy < 0.65 else [0, 2, 1, 3], spacing=1.0 if p.energy < 0.65 else 0.5, velocity=(low, low + 14), duration=0.85)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Steady root-fifth bass line anchoring the aperiodic rhythm."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(84, 98))
	p.note(root + 7, beat=2.0, duration=1.0, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def thue_morse_drums (p):

	"""Contrast single-voice, complementary, block-offset, and sliding modes."""

	name = p.section.name if p.section else "single"

	if name == "single":
		p.thue_morse(KICK, velocity=(94, 106), duration=0.12, offset=0)

	elif name == "complement":
		p.thue_morse(KICK, velocity=(98, 110), duration=0.12, pitch_b=SNARE, velocity_b=74, offset=0)

	elif name == "block_flip":
		p.thue_morse(KICK, velocity=(98, 112), duration=0.12, pitch_b=SNARE, velocity_b=76, offset=p.cycle * p.grid)

	else:
		p.thue_morse(KICK, velocity=(96, 110), duration=0.12, pitch_b=SNARE, velocity_b=74, offset=p.cycle, probability=0.8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
