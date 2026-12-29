"""Guide example 12 - triggering a quantised one-bar tom fill off the beat.

Requests a one-bar tom fill mid-bar via ``composition.trigger(..., quantize=4)``.
The fill waits until the next four-beat boundary, plays exactly once, and
never repeats.

Run: ``uv run python examples/performing/03_quantised_fill.py``
Inputs: none.
Expected output: renders 4 bars to ``03_quantised_fill.mid`` with a single
one-bar tom fill starting cleanly on the bar 3 downbeat.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.form(
	sections=[
		subsequence.Section("intro", bars=4),
		subsequence.Section("build", bars=8),
		subsequence.Section("drop", bars=8),
		subsequence.Section("outro", bars=4),
	],
)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def groove (p: subsequence.PatternBuilder) -> None:

	"""Core kick and closed-hat groove."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.1)


def tom_fill (p: subsequence.PatternBuilder) -> None:

	"""Descending one-bar tom fill executed once on the next bar boundary."""

	p.sequence(
		steps=[0, 2, 4, 6, 8, 10, 12, 14],
		pitches=["high_tom", "high_tom", "high_mid_tom", "high_mid_tom", "low_mid_tom", "low_mid_tom", "low_tom", "low_tom"],
		grid=16,
		velocities=(82, 104),
		durations=0.2,
	)


def cue_fill (p: object) -> None:

	"""Request the fill off the beat (beat 5, halfway into bar 2)."""

	cycle = getattr(p, "cycle", 0)
	if cycle == 5:
		composition.trigger(tom_fill, channel=10, beats=4, quantize=4, drum_note_map=gm_drums.GM_DRUM_MAP)


composition.schedule(cue_fill, cycle_beats=1)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 4 bars (quantised tom fill on bar 3) to {OUTPUT_MIDI}")
