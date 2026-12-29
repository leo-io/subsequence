"""Guide example 05 - three-step hi-hats creating a 3:4 polyrhythm.

Sets both ``beats=0.75`` and ``reschedule_lookahead=0.75`` on the hi-hat
pattern against a four-beat kick. Over three 4/4 bars (12 beats) the hats
strike 16 evenly spaced times and realign with the kick on bar four.

Run: ``uv run python examples/meter-and-temporal-organization/08_three_step_hats.py``
Inputs: none.
Expected output: renders 4 bars to ``08_three_step_hats.mid`` with 16 evenly
spaced hat hits in bars 1-3 and downbeat realignment at bar 4.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kick (p: subsequence.PatternBuilder) -> None:

	"""Steady four-on-the-floor kick reference."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)


@composition.pattern(channel=10, beats=0.75, reschedule_lookahead=0.75, drum_note_map=gm_drums.GM_DRUM_MAP)
def three_step_hats (p: subsequence.PatternBuilder) -> None:

	"""One hat hit every three sixteenth notes (0.75 beats)."""

	p.note("hi_hat_closed", beat=0.0, velocity=(68, 84), duration=0.1)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 4 bars (16 evenly spaced hat hits across bars 1-3, realigned on bar 4) to {OUTPUT_MIDI}")
