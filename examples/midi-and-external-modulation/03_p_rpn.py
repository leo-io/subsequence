"""Didactic example 03 - p.rpn and p.rpn_ramp registered MIDI parameters.

Demonstrates ``PatternBuilder.rpn()`` and ``PatternBuilder.rpn_ramp()`` with
standard named RPNs (``"pitch_bend_sensitivity"``, ``"channel_coarse_tuning"``,
``"channel_fine_tuning"``) over A-minor harmony and bass.

Renders 16 bars to ``03_p_rpn.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, voice_leading=True)
def rpn_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Configure pitch bend sensitivity, coarse tuning, and fine-tuning ramps."""

	p.strum(chord, root=57, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.9)

	phase = p.cycle % 4
	if phase == 0:
		p.rpn("pitch_bend_sensitivity", 4 * 128 + 50, beat=0.0, fine=True)
	elif phase == 1:
		p.rpn("channel_coarse_tuning", 64, beat=0.0)
	elif phase == 2:
		p.rpn_ramp("channel_fine_tuning", 4096, 12288, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True)
	else:
		p.rpn_ramp("channel_fine_tuning", 12288, 8192, beat_start=0.0, beat_end=3.0, resolution=4, shape="ease_in_out", null_reset=False)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
