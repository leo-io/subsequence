"""Guide example 04 - applying one shared Groove.swing to two drum patterns.

Builds a single ``Groove.swing(percent=57)`` object and applies it to two
separate drum patterns starting on bar 5 so straight and swung bars can be
compared directly. Coincident odd sixteenth-note offbeats remain locked to the
exact same tick across both patterns.

Run: ``uv run python examples/groove-and-microtiming/04_shared_swing.py``
Inputs: none.
Expected output: renders 8 bars to ``04_shared_swing.mid`` (bars 1-4 straight,
bars 5-8 swung at 57%).
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
SWING_GROOVE = subsequence.Groove.swing(percent=57)

composition = subsequence.Composition(bpm=116, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kit_accents (p: subsequence.PatternBuilder) -> None:

	"""Play kick, snare and offbeat rim accents that coincide with odd hats."""

	p.hit_steps("kick_1", [0, 8], velocity=(96, 108), duration=0.2)
	p.hit_steps("snare_1", [4, 12], velocity=(84, 96), duration=0.15)
	p.hit_steps("side_stick", [3, 7, 11, 15], velocity=(62, 74), duration=0.1)

	if p.cycle >= 4:
		p.groove(SWING_GROOVE)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Play sixteenth-note closed hats sharing the same Groove.swing object."""

	p.hit_steps("hi_hat_closed", range(16), velocity=(54, 72), duration=0.08)

	if p.cycle >= 4:
		p.groove(SWING_GROOVE)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 8 bars (4 straight, 4 swung at 57%) to {OUTPUT_MIDI}")
