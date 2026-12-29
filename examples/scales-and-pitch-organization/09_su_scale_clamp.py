"""Didactic example 09 - su.scale_clamp, su.clamp, and su.flip range utilities.

Demonstrates three range utilities from ``subsequence.sequence_utils``:

- ``scale_clamp(value, in_min, in_max, out_min, out_max)``: linear remap with
  clamping (supports inverted ranges).
- ``clamp(value, low, high)``: hard bounds for scalars or lists.
- ``flip(value, low, high)``: midpoint reflection without clamping.

Mapped values drive dynamic velocity swells and harmonic register contours over
a live modal progression.

Renders 16 bars to ``09_su_scale_clamp.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
COUNTER_CHANNEL = 2
BASS_CHANNEL = 3

RAW_CURVE = [-0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25]

composition = subsequence.Composition(bpm=108, key="C", scale="major_pentatonic", seed=42)
composition.form([
	subsequence.Section("rising_dynamics", bars=8),
	subsequence.Section("falling_dynamics", bars=8),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def mapped_dynamics (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Drive velocity with rising vs falling su.scale_clamp() curves."""

	falling = p.section is not None and p.section.name == "falling_dynamics"
	out_lo, out_hi = (104.0, 48.0) if falling else (48.0, 104.0)
	tones = chord.tones(root=60, count=len(RAW_CURVE))
	spacing = 4.0 / len(RAW_CURVE)

	for i, (pitch, raw) in enumerate(zip(tones, RAW_CURVE)):
		vel = round(su.scale_clamp(raw, 0.0, 1.0, out_lo, out_hi))
		p.note(pitch, beat=i * spacing, duration=spacing * 0.82, velocity=vel)


@composition.pattern(channel=COUNTER_CHANNEL, beats=4)
def flipped_contour (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Use su.flip() + su.clamp() to invert a companion inner contour."""

	tones = chord.tones(root=48, count=len(RAW_CURVE))
	spacing = 4.0 / len(RAW_CURVE)
	for i, raw in enumerate(RAW_CURVE):
		shaped = su.clamp(su.flip(raw, 0.0, 1.0), 0.0, 1.0) if p.cycle % 2 == 1 else su.clamp(raw, 0.0, 1.0)
		idx = min(len(tones) - 1, round(shaped * (len(tones) - 1)))
		p.note(tones[idx], beat=i * spacing, duration=spacing * 0.65, velocity=(54, 68))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.2, velocity=(82, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
