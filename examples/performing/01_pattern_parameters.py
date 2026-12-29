"""Guide example 10 - tweaking pattern parameters live with p.param() and tweak().

Reads the Euclidean snare density via ``p.param("pulses", default=5)`` and
calls ``composition.tweak("snare", pulses=7)`` halfway through an eight-bar
render so the snare shifts cleanly from five to seven hits per cycle.

Run: ``uv run python examples/performing/01_pattern_parameters.py``
Inputs: none.
Expected output: renders 8 bars to ``01_pattern_parameters.mid`` (5 snare hits
per bar in bars 1-4, 7 snare hits per bar in bars 5-8).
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
def kick (p: subsequence.PatternBuilder) -> None:

	"""Steady four-on-the-floor kick foundation."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def snare (p: subsequence.PatternBuilder) -> None:

	"""Euclidean snare whose pulse count is steered via composition.tweak()."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(74, 90), duration=0.14)


def cue_tweak (p: object) -> None:

	"""Increase snare density from five to seven pulses on bar 5."""

	cycle = getattr(p, "cycle", 0)
	if cycle == 4:
		composition.tweak("snare", pulses=7)


composition.schedule(cue_tweak, cycle_beats=4)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 8 bars (snare 5 -> 7 pulses at bar 5) to {OUTPUT_MIDI}")
