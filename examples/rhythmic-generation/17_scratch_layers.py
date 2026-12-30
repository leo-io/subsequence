"""Example 17 - composing independent p.scratch() percussion layers.

Captures two independent percussion parts on separate ``p.scratch()`` builders,
transforms only the second part (rotating it in time), and places both onto
the main pattern with ``p.motif()``. A four-section form introduces layer A
alone, layer B alone, both combined, and both with a gentle kick anchor.

Listen for:
- Bars 1-2: raw Euclidean side-stick figure (layer A only).
- Bars 3-4: rotated closed-hat figure (layer B only).
- Bars 5-6: both independent layers interlocked.
- Bars 7-8: both layers over a sparse kick anchor.

Run: ``uv run python examples/rhythmic-generation/17_scratch_layers.py``
Inputs: none.
Expected output: renders 8 bars to ``17_scratch_layers.mid``.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("layer_a", bars=2, energy=0.45),
	subsequence.Section("layer_b", bars=2, energy=0.55),
	subsequence.Section("combined", bars=2, energy=0.75),
	subsequence.Section("anchored", bars=2, energy=0.90),
], loop=True)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def percussion (p):

	"""Build two scratch layers, transform one, and place by section."""

	scratch_a = p.scratch("rim_layer")
	scratch_a.euclidean("side_stick", 5, velocity=(74, 90), duration=0.12)
	layer_a = scratch_a.capture(0.0, 4.0)

	scratch_b = p.scratch("hat_layer")
	scratch_b.euclidean("hi_hat_closed", 7, velocity=(60, 78), duration=0.08)
	layer_b = scratch_b.capture(0.0, 4.0).rotate(0.5)

	section = p.section.name if p.section else "combined"

	if section in ("layer_a", "combined", "anchored"):
		p.motif(layer_a)

	if section in ("layer_b", "combined", "anchored"):
		p.motif(layer_b)

	if section == "anchored":
		p.hit_steps("kick_1", [0, 8], velocity=(96, 108), duration=0.2)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
