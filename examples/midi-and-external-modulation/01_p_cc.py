"""Didactic example 01 - p.cc and p.cc_ramp discrete and continuous MIDI CC.

Demonstrates ``PatternBuilder.cc()`` and ``PatternBuilder.cc_ramp()`` using
both numeric CC numbers and ``cc_name_map`` aliases over voice-led C-minor
harmony and bass.

Renders 16 bars to ``01_p_cc.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
CC_MAP = {"cutoff": 74}

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4, cc_name_map=CC_MAP, voice_leading=True)
def filter_sweep (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Pair voice-led chords with discrete CC writes and varied CC ramps."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.9)

	phase = p.cycle % 4
	if phase == 0:
		p.cc("cutoff", 32, beat=0.0)
		p.cc(74, 80, beat=1.5)
		p.cc("cutoff", 110, beat=3.25)
	elif phase == 1:
		p.cc_ramp("cutoff", 20, 115, beat_start=0.5, beat_end=3.5, resolution=1, shape="linear")
	elif phase == 2:
		p.cc_ramp(74, 20, 115, beat_start=0.5, beat_end=3.5, resolution=8, shape="exponential")
	else:
		p.cc_ramp("cutoff", 115, 20, beat_start=0.5, beat_end=None, resolution=4, shape="linear")


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
