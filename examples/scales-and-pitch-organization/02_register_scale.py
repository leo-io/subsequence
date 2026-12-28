"""Didactic example 02 - register_scale custom scale definitions.

Focuses exclusively on ``subsequence.register_scale()`` and its parameters:

- ``name``: Unique scale name string. Built-in names cannot be overwritten
  (raises ``ValueError``), whereas custom names may be re-registered freely
  for live-reload safety.
- ``intervals``: List of integer semitone offsets starting at ``0``, strictly
  ascending, within ``0..11``.
- ``qualities``: Optional list of diatonic chord quality strings, one per
  scale degree (same length as ``intervals``).

Registers two custom scales:
1. ``"custom_pent"``: intervals only (``[0, 2, 5, 7, 10]``).
2. ``"custom_hepta"``: intervals plus one diatonic chord quality per degree
   (``[0, 2, 3, 6, 7, 8, 11]``).

Verifies ``scale_notes``, ``intervals.scale_pitch_classes``,
``p.snap_to_scale``, and degree-chord resolution via ``Chord``.

Renders 16 bars to ``02_register_scale.mid``.
"""

import pathlib

import subsequence
from subsequence import intervals as iv

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MELODY_CHANNEL = 1
CHORD_CHANNEL = 2

CUSTOM_PENT_INTERVALS = [0, 2, 5, 7, 10]
CUSTOM_HEPTA_INTERVALS = [0, 2, 3, 6, 7, 8, 11]
CUSTOM_HEPTA_QUALITIES = ["minor", "diminished", "major", "diminished", "major", "major", "diminished"]

# 1. Intervals only.
subsequence.register_scale("custom_pent", CUSTOM_PENT_INTERVALS)

# 2. Intervals + one diatonic chord quality per degree.
subsequence.register_scale("custom_hepta", CUSTOM_HEPTA_INTERVALS, qualities=CUSTOM_HEPTA_QUALITIES)

# Built-in scale names cannot be overwritten.
try:
	subsequence.register_scale("ionian", [0, 2, 4, 5, 7, 9, 11])
except ValueError:
	pass
else:
	raise AssertionError("Expected ValueError when overwriting built-in scale 'ionian'")

# Custom names may be re-registered freely (live-reload safe).
subsequence.register_scale("custom_pent", CUSTOM_PENT_INTERVALS)

# Verify scale_notes and intervals.scale_pitch_classes agree on C.
pent_pcs = iv.scale_pitch_classes(0, "custom_pent")
hepta_pcs = iv.scale_pitch_classes(0, "custom_hepta")
assert pent_pcs == CUSTOM_PENT_INTERVALS
assert hepta_pcs == CUSTOM_HEPTA_INTERVALS

pent_notes = subsequence.scale_notes("C", mode="custom_pent", low=60, high=72)
hepta_notes = subsequence.scale_notes("C", mode="custom_hepta", low=60, high=72)
assert sorted({n % 12 for n in pent_notes}) == pent_pcs
assert sorted({n % 12 for n in hepta_notes}) == hepta_pcs

# Verify degree-chord resolution using Chord(root, quality).
degree_chords = [
	subsequence.Chord(48 + CUSTOM_HEPTA_INTERVALS[i], CUSTOM_HEPTA_QUALITIES[i])
	for i in range(len(CUSTOM_HEPTA_INTERVALS))
]

composition = subsequence.Composition(bpm=108, key="C", scale="custom_hepta", seed=42)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def custom_melody (p: subsequence.PatternBuilder) -> None:

	"""Snap a chromatic line into custom_pent (bars 1-8) and custom_hepta (bars 9-16)."""

	mode = "custom_pent" if p.cycle < 8 else "custom_hepta"
	for i in range(8):
		p.note(60 + i * 2 % 12, beat=i * 0.5, duration=0.4, velocity=82)
	p.snap_to_scale(key="C", mode=mode, strength=1.0)

	expected_pcs = set(iv.scale_pitch_classes(0, mode))
	for pulse in sorted(p._pattern.steps):
		for note in p._pattern.steps[pulse].notes:
			assert note.pitch % 12 in expected_pcs


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def custom_chords (p: subsequence.PatternBuilder) -> None:

	"""Play diatonic triads from custom_hepta qualities across the 7 degrees."""

	chord = degree_chords[p.cycle % len(degree_chords)]
	for pitch in chord.tones(root=48, count=3):
		p.note(pitch, beat=0.0, duration=3.5, velocity=62)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
