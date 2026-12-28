"""Didactic example 04 - p.portamento continuous pitch glides.

Focuses on ``PatternBuilder.portamento()`` parameters on a monophonic 4-note
sequence:

- ``time``: Fraction of each note's duration used for the glide (NOT beats).
  Compared here as ``time=0.1`` (short tail glide) vs ``time=0.45`` (long glide).
- ``shape``: Easing curve name (``"linear"`` vs ``"ease_in_out"``).
- ``resolution``: Control steps between pitch-bend messages (``1`` = dense).
- ``bend_range``: Instrument's pitch-wheel range in semitones. Pairs with
  intervals larger than ``bend_range`` are skipped. ``bend_range <= 0`` raises
  ``ValueError``; ``bend_range=None`` disables range checking.
- ``wrap``: When ``True`` (default), glides from the last note toward the first
  note of the next cycle; when ``False``, ends cleanly with no wrap glide.

Renders 16 bars to ``04_p_portamento.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS = [0, 4, 8, 12]
NARROW_PITCHES = [60, 62, 60, 61]  # intervals <= 2 semitones
WIDE_PITCHES = [60, 67, 62, 72]    # intervals up to 10 semitones

composition = subsequence.Composition(bpm=100, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=1, beats=4)
def portamento_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare time, shape, wrap, and bend_range (2.0, 12.0, and None)."""

	if p.cycle == 0:
		try:
			p.portamento(bend_range=0.0)
			raise AssertionError("Expected ValueError for bend_range <= 0")
		except ValueError:
			pass

	phase = p.cycle % 6
	if phase < 4:
		p.sequence(steps=STEPS, pitches=NARROW_PITCHES, velocity=86, durations=0.95)
		if phase == 0:
			p.portamento(time=0.1, shape="linear", resolution=1, bend_range=2.0, wrap=True)
		elif phase == 1:
			p.portamento(time=0.45, shape="linear", resolution=1, bend_range=2.0, wrap=True)
		elif phase == 2:
			p.portamento(time=0.45, shape="ease_in_out", resolution=1, bend_range=2.0, wrap=True)
		else:
			p.portamento(time=0.45, shape="ease_in_out", resolution=1, bend_range=2.0, wrap=False)
	elif phase == 4:
		p.sequence(steps=STEPS, pitches=WIDE_PITCHES, velocity=86, durations=0.95)
		p.portamento(time=0.35, shape="linear", resolution=1, bend_range=12.0, wrap=True)
	else:
		p.sequence(steps=STEPS, pitches=WIDE_PITCHES, velocity=86, durations=0.95)
		p.portamento(time=0.35, shape="linear", resolution=1, bend_range=None, wrap=True)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
