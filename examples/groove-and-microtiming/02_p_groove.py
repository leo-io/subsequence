"""Didactic example 02 - p.groove and Groove.from_agr template import.

Focuses exclusively on ``PatternBuilder.groove()`` and ``Groove.from_agr()``:

- ``path``: Path to an Ableton ``.agr`` groove XML file, resolved relative to
  ``__file__`` (``examples/assets/Swing 16ths 57.agr``) so the script runs
  regardless of working directory.
- ``grid``: Grid size in beats. ``None`` infers the grid as
  ``clip length / note count`` (``0.25`` for ``Swing 16ths 57.agr``); passing
  ``grid=0.25`` explicitly yields the identical template.
- ``template``: The imported ``Groove`` instance. For ``Swing 16ths 57.agr``,
  ``len(offsets) == 16``, alternating offsets are ``~0.0`` and ``~0.035``
  beats, and ``velocities is None`` (timing-only template).
- ``strength``: Scales the groove's timing offsets (and velocity deviation if
  present) proportionally - ``0.5`` for half strength, ``1.0`` for full feel.

Renders 16 bars to ``02_p_groove.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
AGR_PATH = str(pathlib.Path(__file__).resolve().parents[1] / "assets" / "Swing 16ths 57.agr")

DRUM_CHANNEL = 10

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)

inferred_groove = subsequence.Groove.from_agr(AGR_PATH)
explicit_groove = subsequence.Groove.from_agr(AGR_PATH, grid=0.25)


def _check_agr_contracts () -> None:

	"""Assert inferred and explicit grid match and match Swing 16ths 57 properties."""

	assert inferred_groove.grid == 0.25
	assert explicit_groove.grid == 0.25
	assert len(inferred_groove.offsets) == 16
	assert inferred_groove.offsets == explicit_groove.offsets
	assert inferred_groove.velocities is None
	assert explicit_groove.velocities is None

	for index, offset in enumerate(inferred_groove.offsets):
		expected = 0.0 if index % 2 == 0 else 0.035
		assert abs(offset - expected) < 0.002, f"Unexpected offset at slot {index}: {offset}"


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def agr_groove_demo (p: subsequence.PatternBuilder) -> None:

	"""Compare inferred vs explicit grid and strength 0.5 vs 1.0 over 16 bars."""

	phase = (p.cycle // 4) % 4
	p.hit_steps(36, [0, 8], velocity=96)
	p.hit_steps(42, range(16), velocity=80)

	if phase == 0:
		p.groove(inferred_groove, strength=0.5)
	elif phase == 1:
		p.groove(inferred_groove, strength=1.0)
	elif phase == 2:
		p.groove(explicit_groove, strength=0.5)
	else:
		p.groove(explicit_groove, strength=1.0)


if __name__ == "__main__":

	_check_agr_contracts()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
