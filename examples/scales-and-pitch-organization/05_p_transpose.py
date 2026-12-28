"""Didactic example 05 - p.transpose chromatic shift and range filtering.

Focuses exclusively on ``PatternBuilder.transpose()`` and its parameters:

- ``semitones``: Signed integer chromatic shift (e.g. ``+7``, ``-7``).
- ``within``: Optional inclusive ``(low, high)`` MIDI range (or list of valid
  bounds). Notes whose transposed pitch falls outside ``within`` are
  **excluded/dropped**, NOT clamped or octave-folded (contrast with
  ``su.fold_to_midi_range()``, which preserves pitch class by octave shifting).

Places a mixed-register pattern spanning MIDI ``43..79`` and compares:
- Bars 1-4: ``semitones=+7, within=None`` (all notes survive).
- Bars 5-8: ``semitones=+7, within=(48, 72)`` (notes above 72 are dropped).
- Bars 9-12: ``semitones=-7, within=None`` (all notes survive).
- Bars 13-16: ``semitones=-7, within=(48, 72)`` (notes below 48 are dropped).

Renders 16 bars to ``05_p_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

TRANSPOSED_CHANNEL = 1
BOUNDARY_CHANNEL = 2

SOURCE_PITCHES = [43, 48, 55, 60, 64, 67, 72, 79]
WITHIN_RANGE = (48, 72)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)


@composition.pattern(channel=TRANSPOSED_CHANNEL, beats=4)
def transposed_line (p: subsequence.PatternBuilder) -> None:

	"""Compare semitones=+7/-7 with within=None vs within=(48, 72)."""

	for i, pitch in enumerate(SOURCE_PITCHES):
		p.note(pitch, beat=i * 0.5, duration=0.4, velocity=82)

	phase = p.cycle // 4
	if phase == 0:
		p.transpose(semitones=7, within=None)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == [pitch + 7 for pitch in SOURCE_PITCHES]
	elif phase == 1:
		p.transpose(semitones=7, within=WITHIN_RANGE)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		expected = [pitch + 7 for pitch in SOURCE_PITCHES if WITHIN_RANGE[0] <= pitch + 7 <= WITHIN_RANGE[1]]
		assert placed == expected
		assert len(placed) < len(SOURCE_PITCHES)
	elif phase == 2:
		p.transpose(semitones=-7, within=None)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == [pitch - 7 for pitch in SOURCE_PITCHES]
	else:
		p.transpose(semitones=-7, within=WITHIN_RANGE)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		expected = [pitch - 7 for pitch in SOURCE_PITCHES if WITHIN_RANGE[0] <= pitch - 7 <= WITHIN_RANGE[1]]
		assert placed == expected
		assert len(placed) < len(SOURCE_PITCHES)


@composition.pattern(channel=BOUNDARY_CHANNEL, beats=4)
def range_markers (p: subsequence.PatternBuilder) -> None:

	"""Sound subtle boundary tones at MIDI 48 and 72 to frame the within window."""

	p.note(48, beat=0.0, duration=3.5, velocity=48)
	p.note(72, beat=0.0, duration=3.5, velocity=48)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
