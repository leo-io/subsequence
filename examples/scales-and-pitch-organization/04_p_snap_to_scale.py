"""Didactic example 04 - p.snap_to_scale probabilistic scale quantisation.

Focuses exclusively on ``PatternBuilder.snap_to_scale()`` and its parameters:

- ``key``: Tonic note name string (e.g. ``"C"``).
- ``mode``: Target scale or mode name (default ``"ionian"``).
- ``strength``: Probability in ``[0.0, 1.0]`` that each out-of-scale note is
  snapped to the nearest scale tone (default ``1.0``).
- ``seed``: Optional integer seed for deterministic per-note snapping.
- ``rng``: Optional ``random.Random`` stream.

Places a chromatic 12-note line containing both in-scale and out-of-scale
pitches. Under a fixed seed, compares:
- Bars 1-4: ``mode="ionian", strength=0.0`` (untouched chromatic line).
- Bars 5-8: ``mode="ionian", strength=0.5`` (probabilistic partial snap).
- Bars 9-12: ``mode="ionian", strength=1.0`` (all notes snapped to C ionian).
- Bars 13-16: ``mode="phrygian", strength=1.0`` (all notes snapped to C phrygian).

Renders 16 bars to ``04_p_snap_to_scale.mid``.
"""

import pathlib

import subsequence
from subsequence import intervals

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SNAP_CHANNEL = 1
REFERENCE_CHANNEL = 2

C_IONIAN_PCS = set(intervals.scale_pitch_classes(0, "ionian"))
C_PHRYGIAN_PCS = set(intervals.scale_pitch_classes(0, "phrygian"))
CHROMATIC_LINE = list(range(60, 72))

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)


@composition.pattern(channel=SNAP_CHANNEL, beats=4)
def snapped_chromatic (p: subsequence.PatternBuilder) -> None:

	"""Apply snap_to_scale with varying strength and mode across four 4-bar phases."""

	spacing = 4.0 / len(CHROMATIC_LINE)
	for i, pitch in enumerate(CHROMATIC_LINE):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.85, velocity=82)

	phase = p.cycle // 4
	if phase == 0:
		p.snap_to_scale(key="C", mode="ionian", strength=0.0, seed=17)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == CHROMATIC_LINE
	elif phase == 1:
		p.snap_to_scale(key="C", mode="ionian", strength=0.5, seed=17)
	elif phase == 2:
		p.snap_to_scale(key="C", mode="ionian", strength=1.0, seed=17)
		for pulse in sorted(p._pattern.steps):
			for note in p._pattern.steps[pulse].notes:
				assert note.pitch % 12 in C_IONIAN_PCS
	else:
		p.snap_to_scale(key="C", mode="phrygian", strength=1.0, seed=17)
		for pulse in sorted(p._pattern.steps):
			for note in p._pattern.steps[pulse].notes:
				assert note.pitch % 12 in C_PHRYGIAN_PCS


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def tonic_drone (p: subsequence.PatternBuilder) -> None:

	"""Play a quiet C3 tonic pulse to anchor the ear during quantisation."""

	p.note(48, beat=0.0, duration=3.5, velocity=56)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
