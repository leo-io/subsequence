"""Guide example 12 - triggering a quantised one-bar tom fill off the beat.

Requests a one-bar tom fill mid-bar via ``composition.trigger(..., quantize=4)``.
Elapsed beats are zero-based in 4/4:

- Bar 1: elapsed beats ``0, 1, 2, 3``
- Bar 2: elapsed beats ``4, 5, 6, 7`` (beat ``5`` is beat 2 of bar 2)
- Bar 3: elapsed beats ``8, 9, 10, 11`` (beat ``8`` is the next 4-beat boundary)

The fill is requested at elapsed beat ``5``, waits until the next four-beat
quantisation boundary (elapsed beat ``8``, bar 3 downbeat), plays exactly once,
and never repeats.

Run: ``uv run python examples/performing/03_quantised_fill.py``
Inputs: none.
Expected output: renders 4 bars to ``03_quantised_fill.mid`` with a single
one-bar tom fill starting on the bar 3 downbeat (elapsed beat 8.0).
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def groove (p):

	"""Core kick and closed-hat groove."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.1)


def tom_fill (p: subsequence.PatternBuilder) -> None:

	"""Descending one-bar tom fill executed once on the next bar boundary."""

	toms = ["high_tom", "high_mid_tom", "low_mid_tom", "low_tom"]
	steps = range(0, 16, 2)
	pitches = [toms[min(len(toms) - 1, i * len(toms) // len(steps))] for i in range(len(steps))]
	p.sequence(
		steps=steps,
		pitches=pitches,
		grid=16,
		velocities=(82, 104),
		durations=0.2,
	)


def cue_fill (p: object) -> None:

	"""Request the fill at zero-based elapsed beat 5 (bar 2, beat 2)."""

	cycle = getattr(p, "cycle", 0)
	if cycle == 5:
		composition.trigger(tom_fill, channel=10, beats=4, quantize=4, drum_note_map=gm_drums.GM_DRUM_MAP)


composition.schedule(cue_fill, cycle_beats=1)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
