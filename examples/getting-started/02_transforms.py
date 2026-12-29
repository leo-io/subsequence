"""Guide example 03 - discovering transforms and comparing rotation.

Lists every transform registered in ``subsequence.transforms()``, rotates a
rhythmic motif by two sixteenth-note steps, and prints the onset positions
before and after rotation.

Run: ``uv run python examples/getting-started/02_transforms.py``
Inputs: none.
Expected output: prints all transform names plus onset positions before and
after ``p.rotate(2, grid=16)``; renders 8 bars (4 unrotated, 4 rotated) to
``02_transforms.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
TRANSFORM_NAMES: typing.List[str] = [entry["name"] for entry in subsequence.transforms()]
BEFORE_ONSETS: typing.List[float] = []
AFTER_ONSETS: typing.List[float] = []

composition = subsequence.Composition(bpm=118, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def rotated_snare (p: subsequence.PatternBuilder) -> None:

	"""Compare a five-pulse Euclidean snare before and after a two-step rotation."""

	p.euclidean("snare_1", 5, velocity=(76, 92), duration=0.15)

	if p.cycle == 0 and not BEFORE_ONSETS:
		BEFORE_ONSETS.extend(round(note.position, 4) for note in p.placed())

	if p.cycle >= 4:
		p.rotate(2, grid=16)
		if p.cycle == 4 and not AFTER_ONSETS:
			AFTER_ONSETS.extend(round(note.position, 4) for note in p.placed())


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def pulse (p: subsequence.PatternBuilder) -> None:

	"""Provide a steady kick reference so the rotation shift is audible."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)


if __name__ == "__main__":

	print(f"Transforms ({len(TRANSFORM_NAMES)}): {', '.join(TRANSFORM_NAMES)}")
	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Before rotate: {BEFORE_ONSETS}")
	print(f"After rotate:  {AFTER_ONSETS}")
