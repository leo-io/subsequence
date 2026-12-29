"""Didactic example 03 - p.signal vs p.c.get sampling granularity.

Demonstrates bar-level sampling (``p.signal(name)``) versus intra-bar
sampling (``p.c.get(name, p.start_beat + beat)``) using a 4-beat sawtooth LFO
across G-minor harmony.

Renders 16 bars to ``03_p_signal.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BAR_STEP_CHANNEL = 1
BEAT_RAMP_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="G", scale="minor", seed=33)
composition.harmony(style="aeolian_minor", cycle_beats=8, key_pull=0.3)
composition.conductor.lfo(name="bar_ramp", shape="saw", cycle_beats=4.0, min_val=0.1, max_val=0.9, phase=0.0)


def _vel (level: float) -> int:

	"""Map a normalised signal value to MIDI velocity."""

	return round(36 + level * 80)


@composition.pattern(channel=BAR_STEP_CHANNEL, beats=4)
def bar_step_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sample bar_ramp once at bar start with p.signal()."""

	vel = _vel(p.signal("bar_ramp"))
	low = chord.bass_note(48, octave_offset=-1)
	p.repeat(low, spacing=1.0, duration=0.65, velocity=vel)


@composition.pattern(channel=BEAT_RAMP_CHANNEL, beats=4)
def beat_ramp_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sample bar_ramp per attack with p.c.get(name, p.start_beat + beat)."""

	tones = chord.tones(root=67, count=4)
	for i, beat in enumerate((0.0, 1.0, 2.0, 3.0)):
		vel = _vel(p.c.get("bar_ramp", p.start_beat + beat))
		p.note(tones[i % len(tones)], beat=beat, duration=0.65, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
