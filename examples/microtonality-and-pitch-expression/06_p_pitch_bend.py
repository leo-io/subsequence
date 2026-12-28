"""Didactic example 06 - p.pitch_bend and p.pitch_bend_ramp manual automation.

Focuses on direct pitch-wheel messages and shaped pitch-bend ramps:

- ``pitch_bend(value: float, beat: float = 0.0)``: Writes a single normalised
  pitch-bend message (``-1.0..1.0``, centre ``0.0``) at ``beat``.
- ``pitch_bend_ramp(start, end, beat_start=0.0, beat_end=None, resolution=1,
  shape="linear")``: Interpolates pitch bend over ``[beat_start, beat_end]``
  (``beat_end=None`` defaults to pattern length).

Manual pitch-wheel messages do **not** auto-reset, so the ramped bars place an
explicit ``p.pitch_bend(0.0, beat=3.75)`` before the next bar's attack.

Renders 16 bars to ``06_p_pitch_bend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)


@composition.pattern(channel=1, beats=4)
def pitch_bend_automation (p: subsequence.PatternBuilder) -> None:

	"""Compare discrete pitch_bend writes against s_curve ramps (resolution 1 vs 4)."""

	p.note(pitch=60, beat=0.0, duration=3.5, velocity=86)

	phase = p.cycle % 3
	if phase == 0:
		# Discrete pitch-wheel steps at beats 0.0, 1.0, 2.0.
		p.pitch_bend(-1.0, beat=0.0)
		p.pitch_bend(0.0, beat=1.0)
		p.pitch_bend(1.0, beat=2.0)
		p.pitch_bend(0.0, beat=3.75)
	elif phase == 1:
		# Smooth s_curve ramp (resolution=1) with explicit reset.
		p.pitch_bend_ramp(
			start=-0.5,
			end=0.5,
			beat_start=0.0,
			beat_end=3.0,
			resolution=1,
			shape="s_curve",
		)
		p.pitch_bend(0.0, beat=3.75)
	else:
		# Stepped s_curve ramp (resolution=4) with explicit reset.
		p.pitch_bend_ramp(
			start=-0.5,
			end=0.5,
			beat_start=0.0,
			beat_end=3.0,
			resolution=4,
			shape="s_curve",
		)
		p.pitch_bend(0.0, beat=3.75)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
