"""Didactic example 08 - su.fold_to_midi_range octave-displacement folding.

Focuses exclusively on ``subsequence.sequence_utils.fold_to_midi_range()`` and
its parameters:

- ``pitch``: Integer MIDI pitch (may lie far outside ``low..high`` or even
  outside ``0..127``).
- ``low``: Inclusive lower bound (default ``0``).
- ``high``: Inclusive upper bound (default ``127``).

Octave-displacement folding keeps every result inside ``[low, high]`` while
preserving pitch-class identity (``result % 12 == pitch % 12``) whenever the
range is at least one octave wide (``high - low >= 12``). Ranges narrower than
an octave fall back to clamping as a last resort.

Renders 16 bars to ``08_su_fold_to_midi_range.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FOLDED_CHANNEL = 1
RAW_CHANNEL = 2

LOW = 48
HIGH = 60
EXTREME_PITCHES = [-10, 12, 36, 48, 52, 55, 60, 64, 79, 96, 120, 140]

folded_pitches = [su.fold_to_midi_range(pitch, low=LOW, high=HIGH) for pitch in EXTREME_PITCHES]

for raw, folded in zip(EXTREME_PITCHES, folded_pitches):
	assert LOW <= folded <= HIGH, f"Out of range: {raw} -> {folded}"
	assert folded % 12 == raw % 12, f"Pitch class lost: {raw} -> {folded}"

# Exact boundary notes stay unchanged.
assert su.fold_to_midi_range(LOW, low=LOW, high=HIGH) == LOW
assert su.fold_to_midi_range(HIGH, low=LOW, high=HIGH) == HIGH

composition = subsequence.Composition(bpm=108, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=FOLDED_CHANNEL, beats=4)
def folded_register (p: subsequence.PatternBuilder) -> None:

	"""Play the octave-folded pitches strictly inside MIDI 48..60."""

	spacing = 4.0 / len(folded_pitches)
	for i, pitch in enumerate(folded_pitches):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.85, velocity=84 if pitch in (LOW, HIGH) else 72)


@composition.pattern(channel=RAW_CHANNEL, beats=4)
def octave_reference (p: subsequence.PatternBuilder) -> None:

	"""Play the valid subset of source pitches (clamped to 0..127) on bars 9-16."""

	if p.cycle < 8:
		return
	playable = [max(0, min(127, pitch)) for pitch in EXTREME_PITCHES]
	spacing = 4.0 / len(playable)
	for i, pitch in enumerate(playable):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.4, velocity=48)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
