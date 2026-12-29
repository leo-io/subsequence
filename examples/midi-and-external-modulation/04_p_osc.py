"""Didactic example 04 - p.osc and p.osc_ramp Open Sound Control messages.

Demonstrates ``PatternBuilder.osc()`` and ``PatternBuilder.osc_ramp()``
scheduling typed OSC messages and shaped float ramps alongside voice-led
F-minor harmony and bass.

Renders 16 bars to ``04_p_osc.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="F", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, voice_leading=True)
def osc_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Schedule discrete typed OSC messages and varied float OSC ramps."""

	p.strum(chord, root=53, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.9)

	phase = p.cycle % 4
	if phase == 0:
		p.osc("/synth/mode", "saw", 1, 0.75, beat=0.5)
	elif phase == 1:
		p.osc_ramp("/synth/cutoff", 200.0, 4800.0, beat_start=0.0, beat_end=3.0, resolution=4, shape="exponential")
	elif phase == 2:
		p.osc_ramp("/synth/cutoff", 4800.0, 300.0, beat_start=0.5, beat_end=3.5, resolution=2, shape="linear")
	else:
		p.osc_ramp("/synth/resonance", 0.1, 0.85, beat_start=0.0, beat_end=None, resolution=8, shape="ease_in_out")


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
