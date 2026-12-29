"""Guide example 19 - loading shared note, channel and CC names from YAML.

Loads ``examples/assets/field_kit.yaml`` relative to this script using
``subsequence.load_definitions()`` and plays a kit pattern using only the
named notes, channel and CC definitions from the shared file.

Run: ``uv run python examples/midi-and-external-modulation/08_shared_definitions.py``
Inputs: ``examples/assets/field_kit.yaml``.
Expected output: renders 4 bars to ``08_shared_definitions.mid`` using the
MIDI note, channel and CC numbers defined in ``field_kit.yaml``.
"""

import pathlib

import subsequence

ASSET_PATH = pathlib.Path(__file__).resolve().parent.parent / "assets" / "field_kit.yaml"
OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
KIT = subsequence.load_definitions(ASSET_PATH)

composition = subsequence.Composition(bpm=118, key="E", scale="minor", seed=42)


@composition.pattern(
	channel=KIT.channels["kit"],
	beats=4,
	drum_note_map=KIT.notes,
	cc_name_map=KIT.cc,
)
def field_kit (p: subsequence.PatternBuilder) -> None:

	"""Emit a groove and filter cutoff automation using shared YAML names."""

	p.hit_steps("thud_kick", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)
	p.hit_steps("field_snare", [4, 12], velocity=(80, 94), duration=0.14)
	p.hit_steps("metal_tick", range(0, 16, 2), velocity=(58, 74), duration=0.1)
	p.cc("tone_cutoff", 48 + (p.cycle % 4) * 18, beat=0.0)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 4 bars from {ASSET_PATH.name} to {OUTPUT_MIDI}")
