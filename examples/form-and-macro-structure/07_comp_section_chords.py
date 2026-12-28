"""Didactic example 07 - comp.section_chords per-section progressions.

Focuses on ``Composition.section_chords(section_name, progression)``:

- ``section_name``: Name of the section to bind harmony to.
- ``progression``: A ``Progression`` object or anything ``progression()``
  accepts (e.g. a sequence of Roman numerals like ``["i", "VI", "III", "VII"]``).

Repeats ``"verse"`` across ``verse -> chorus -> verse`` (16 bars total) and
logs the active chord on each bar to confirm that each entry into a section
restarts its bound progression at span 0.

Renders 16 bars to ``07_comp_section_chords.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=55)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("chorus", 8, energy=0.85),
	subsequence.Section("verse", 4, energy=0.55),
], at_end="stop")

composition.section_chords("verse", ["i", "VI", "III", "VII"])
composition.section_chords("chorus", ["i", "iv", "V", "i"])

logged_chords: typing.List[str] = []


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Log the active chord per bar and voice it."""

	_ = p
	logged_chords.append(chord.name())
	p.chord(chord, root=52, velocity=74, duration=3.8)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the root on beats 1 and 3."""

	_ = p
	root = chord.tones(root=36, count=1)[0]
	p.note(root, beat=0.0, velocity=92, duration=1.5)
	p.note(root, beat=2.0, velocity=86, duration=1.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	for bar_idx, name in enumerate(logged_chords[:16], start=1):
		print(f"bar {bar_idx:2d}: {name}")
	# Both entries into "verse" (bars 0..3 and bars 12..15) restart at span 0.
	assert logged_chords[:4] == logged_chords[12:16]
