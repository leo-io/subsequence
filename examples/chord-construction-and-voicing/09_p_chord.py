"""Didactic example 09 - p.chord: block chord placement and articulation.

Demonstrates ``PatternBuilder.chord()`` parameters across four sections:

- ``root`` and ``inversion``: Register and bass rotation.
- ``count``: Triad vs extended five-voice stacking.
- ``velocity``: ``(low, high)`` random range tuple for humanised dynamics.
- Gate policies: explicit ``duration``, ``sustain=True``, ``legato=0.85`` and
  ``detached=0.15``.

Paired with a bass anchor and sparse upper echo so the articulation changes
read musically across the 16-bar form.

Renders 16 bars to ``09_p_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=9)
composition.form([
	subsequence.Section("short_hits", bars=4),
	subsequence.Section("sustained", bars=4),
	subsequence.Section("legato_pulse", bars=4),
	subsequence.Section("detached_open", bars=4),
], loop=True)
composition.harmony(progression=PROG, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def block_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Showcase p.chord() root, inversion, count, velocity and gate policies."""

	name = p.section.name if p.section is not None else "short_hits"
	inv = p.cycle % 3

	if name == "short_hits":
		root = 55 if p.cycle % 2 == 0 else 60
		p.chord(chord, root=root, inversion=inv, velocity=(72, 92), duration=0.55, beat=0.0)
		p.chord(chord, root=root, inversion=inv, velocity=(64, 82), duration=0.55, beat=2.0)
	elif name == "sustained":
		p.chord(chord, root=60, count=5, inversion=0, velocity=(66, 82), sustain=True, beat=0.0)
	elif name == "legato_pulse":
		p.chord(chord, root=60, count=4, inversion=inv, velocity=(68, 86), legato=0.85, beat=0.0)
		p.chord(chord, root=60, count=4, inversion=(inv + 1) % 3, velocity=(62, 78), legato=0.85, beat=2.0)
	else:
		p.chord(chord, root=60, count=3, inversion=inv, velocity=(70, 88), detached=0.15, beat=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play a complementary root bass beneath each articulation section."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 96), duration=2.4)
	if p.cycle % 2 == 1:
		p.note(chord.root_note(48), beat=2.5, velocity=(66, 78), duration=1.1)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
