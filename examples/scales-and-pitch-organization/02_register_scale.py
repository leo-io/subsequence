"""Didactic example 02 - register_scale custom scale definitions.

Demonstrates ``subsequence.register_scale(name, intervals, qualities=None)``
registering two custom scales:

- ``custom_pent``: five-note intervals ``[0, 2, 5, 7, 10]``.
- ``custom_hepta``: seven-note intervals ``[0, 2, 3, 6, 7, 8, 11]`` with
  explicit diatonic chord qualities.

Built-in scale names are protected (raising ``ValueError``), while custom
names can be re-registered safely for live coding.

Renders 16 bars to ``02_register_scale.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MELODY_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

CUSTOM_PENT_INTERVALS = [0, 2, 5, 7, 10]
CUSTOM_HEPTA_INTERVALS = [0, 2, 3, 6, 7, 8, 11]
CUSTOM_HEPTA_QUALITIES = ["minor", "diminished", "major", "diminished", "major", "major", "diminished"]

subsequence.register_scale("custom_pent", CUSTOM_PENT_INTERVALS)
subsequence.register_scale("custom_hepta", CUSTOM_HEPTA_INTERVALS, qualities=CUSTOM_HEPTA_QUALITIES)

DEGREE_CHORDS = [
	subsequence.Chord(CUSTOM_HEPTA_INTERVALS[i], CUSTOM_HEPTA_QUALITIES[i])
	for i in range(len(CUSTOM_HEPTA_INTERVALS))
]
CUSTOM_PROG = subsequence.Progression(
	tuple(subsequence.ChordSpan(chord, 4.0) for chord in DEGREE_CHORDS)
)

composition = subsequence.Composition(bpm=108, key="C", scale="custom_hepta", seed=42)
composition.form([
	subsequence.Section("pentatonic", bars=8, scale="custom_pent"),
	subsequence.Section("heptatonic", bars=8, scale="custom_hepta"),
], loop=True)
composition.harmony(progression=CUSTOM_PROG, cycle_beats=4)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def custom_melody (p: subsequence.PatternBuilder) -> None:

	"""Snap an evolving motif into each custom scale via p.snap_to_scale()."""

	mode = "custom_pent" if (p.section is not None and p.section.name == "pentatonic") else "custom_hepta"
	for i in range(8):
		offset = (i * 2 + p.cycle) % 12
		p.note(60 + offset, beat=i * 0.5, duration=0.42, velocity=(66, 86))
	p.snap_to_scale(key="C", mode=mode, strength=1.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def custom_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice diatonic chords derived from the custom scale's qualities."""

	p.strum(chord, root=48, count=3, spacing=0.04, direction="low_to_high", velocity=(58, 74), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each custom degree triad with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(82, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
