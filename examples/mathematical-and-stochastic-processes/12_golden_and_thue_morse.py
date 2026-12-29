"""Didactic example 12 - su.golden_rhythm and su.thue_morse.

Demonstrates ``subsequence.sequence_utils.golden_rhythm()`` (irrational beat
placement) and ``subsequence.sequence_utils.thue_morse()`` (aperiodic binary
accent stream) over C-minor harmony and bass.

Renders 16 bars to ``12_golden_and_thue_morse.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
PITCHES = [60, 62, 63, 65, 67, 70, 72]

GR_4 = su.golden_rhythm(count=5, length=4.0)
GR_8 = su.golden_rhythm(count=5, length=8.0)
TM_0 = su.thue_morse(n=16, offset=0)
TM_16 = su.thue_morse(n=16, offset=16)
TM_1 = su.thue_morse(n=16, offset=1)

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=1)
composition.form([
	subsequence.Section("golden_4", bars=4),
	subsequence.Section("golden_8", bars=4),
	subsequence.Section("thue_morse_comp", bars=4),
	subsequence.Section("thue_morse_shift", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def golden_and_tm (p: subsequence.PatternBuilder) -> None:

	"""Alternate golden-ratio onsets and Thue-Morse accent streams."""

	sec = p.section.name if p.section is not None else "golden_4"
	if sec == "golden_4":
		for i, beat in enumerate(GR_4):
			p.note(pitch=PITCHES[i % len(PITCHES)], beat=beat, velocity=(78, 94), duration=0.45)
	elif sec == "golden_8":
		bar_start = 0.0 if p.cycle % 2 == 0 else 4.0
		for i, beat in enumerate(GR_8):
			if bar_start <= beat < bar_start + 4.0:
				p.note(pitch=PITCHES[i % len(PITCHES)], beat=beat - bar_start, velocity=(80, 96), duration=0.5)
	else:
		bits = (TM_0 if p.cycle % 2 == 0 else TM_16) if sec == "thue_morse_comp" else TM_1
		for i, bit in enumerate(bits):
			p.note(pitch=PITCHES[i % len(PITCHES)], beat=i * 0.25, velocity=(92, 108) if bit else (50, 64), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the golden and Thue-Morse lines."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
