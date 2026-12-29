"""Didactic example 01 - scale_notes bounded pitch collections.

Demonstrates ``subsequence.scale_notes(key, mode, low, high, count)``:

- ``low`` / ``high``: Inclusive MIDI pitch bounds.
- ``count``: Optional fixed cardinality overriding ``high``.

Two sections contrast D dorian and G dorian using both bounded-range and
fixed-count calls over a supportive modal pedal and gentle chord bed.

Renders 16 bars to ``01_scale_notes.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BOUNDED_CHANNEL = 1
COUNT_CHANNEL = 2
PEDAL_CHANNEL = 3

LOW = 58
HIGH = 74
D_DORIAN_BOUNDED = subsequence.scale_notes(key="D", mode="dorian", low=LOW, high=HIGH)
G_DORIAN_BOUNDED = subsequence.scale_notes(key="G", mode="dorian", low=LOW, high=HIGH)
D_DORIAN_COUNT = subsequence.scale_notes(key="D", mode="dorian", low=LOW, count=8)
G_DORIAN_COUNT = subsequence.scale_notes(key="G", mode="dorian", low=LOW, count=8)

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=42)
composition.form([
	subsequence.Section("d_dorian", bars=8, key="D", scale="dorian"),
	subsequence.Section("g_dorian", bars=8, key="G", scale="dorian"),
], loop=True)
composition.harmony(style="dorian_minor", cycle_beats=4)


@composition.pattern(channel=BOUNDED_CHANNEL, beats=4)
def bounded_line (p: subsequence.PatternBuilder) -> None:

	"""Weave ascending and descending lines from bounded scale_notes()."""

	in_g = p.section is not None and p.section.name == "g_dorian"
	notes = G_DORIAN_BOUNDED if in_g else D_DORIAN_BOUNDED
	phrase = notes if p.cycle % 2 == 0 else list(reversed(notes))
	spacing = 4.0 / len(phrase)
	for i, pitch in enumerate(phrase):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.85, velocity=(70, 90) if i == 0 else (60, 76))


@composition.pattern(channel=COUNT_CHANNEL, beats=4)
def fixed_count_line (p: subsequence.PatternBuilder) -> None:

	"""Layer an 8-note fixed-count arpeggio over the bounded line."""

	in_g = p.section is not None and p.section.name == "g_dorian"
	notes = G_DORIAN_COUNT if in_g else D_DORIAN_COUNT
	if p.cycle % 2 == 1:
		p.arpeggio(notes, beat=0.0, span=3.5, spacing=0.5, velocity=(54, 70), direction="low_to_high_and_back")


@composition.pattern(channel=PEDAL_CHANNEL, beats=4)
def modal_pedal (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.3, velocity=(82, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
