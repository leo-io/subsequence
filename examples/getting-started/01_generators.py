"""Guide example 02 - discovering generators with subsequence.generators().

Lists every generator registered in ``subsequence.generators()``, confirms
that ``euclidean`` is present, and renders a short 4-bar Euclidean drum
demonstration to ``01_generators.mid``.

Run: ``uv run python examples/getting-started/01_generators.py``
Inputs: none.
Expected output: prints all generator names and confirms ``euclidean`` is
present; renders 4 bars with a four-on-the-floor kick, Euclidean snare, and
closed hi-hats.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
GENERATOR_NAMES: typing.List[str] = [entry["name"] for entry in subsequence.generators()]

composition = subsequence.Composition(bpm=118, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Anchor a four-beat kick with a five-pulse Euclidean snare and steady hats."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)
	p.euclidean("snare_1", 5, velocity=(74, 90), duration=0.15)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(52, 68), duration=0.1)


if __name__ == "__main__":

	print(f"Generators ({len(GENERATOR_NAMES)}): {', '.join(GENERATOR_NAMES)}")
	print(f"Euclidean present: {'euclidean' in GENERATOR_NAMES}")
	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
