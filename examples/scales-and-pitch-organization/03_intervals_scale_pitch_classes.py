"""Didactic example 03 - intervals.scale_pitch_classes pitch-class lookup.

Demonstrates ``subsequence.intervals.scale_pitch_classes(key_pc, mode)``
taking an integer tonic pitch class (``0..11``) and returning the mode's
pitch-class collection.

Four 4-bar sections move across C ionian, C phrygian, C dorian, and F dorian
with a clear tonic pedal and voice-led upper accompaniment.

Renders 16 bars to ``03_intervals_scale_pitch_classes.mid``.
"""

import pathlib

import subsequence
from subsequence import intervals

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
BASS_CHANNEL = 2
CHORD_CHANNEL = 3

MODES = [
	("c_ionian", 0, "C", "ionian"),
	("c_phrygian", 0, "C", "phrygian"),
	("c_dorian", 0, "C", "dorian"),
	("f_dorian", 5, "F", "dorian"),
]

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section(name, bars=4, key=key, scale=scale)
	for name, _, key, scale in MODES
], loop=True)
composition.harmony(cycle_beats=4)


@composition.pattern(channel=UPPER_CHANNEL, beats=4)
def pitch_class_line (p: subsequence.PatternBuilder) -> None:

	"""Walk each section's scale_pitch_classes() ascending and descending."""

	sec_name = p.section.name if p.section is not None else "c_ionian"
	key_pc, scale = next((k_pc, sc) for n, k_pc, _, sc in MODES if n == sec_name)
	ordered = sorted(intervals.scale_pitch_classes(key_pc, scale))
	line = ordered if p.cycle % 2 == 0 else list(reversed(ordered))
	for i, pc in enumerate(line):
		p.note(60 + pc, beat=i * 0.5, duration=0.42, velocity=(74, 90) if i == 0 else (62, 76))
	p.note(72 + line[0], beat=len(line) * 0.5, duration=0.45, velocity=(68, 82))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def tonic_pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold the section's integer tonic pitch class in octave 3."""

	sec_name = p.section.name if p.section is not None else "c_ionian"
	key_pc = next(k_pc for n, k_pc, _, _ in MODES if n == sec_name)
	p.note(48 + key_pc, beat=0.0, duration=3.5, velocity=(74, 86))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Soft voice-led chords framing the pitch-class colour shift."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
