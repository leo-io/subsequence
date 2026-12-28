"""Didactic example 01 - Progression.cadence tail substitution.

Focuses exclusively on ``Progression.cadence(name)``:

- ``name``: One of the four canonical cadence names, applied to the same
  4-chord source progression ``["Am", "F", "C", "G"]``:
  - ``"strong"`` (authentic, aliases ``"authentic"`` / ``"perfect"``): V-I.
  - ``"soft"`` (plagal, alias ``"plagal"``): IV-I.
  - ``"open"`` (half, alias ``"half"``): IV-V.
  - ``"fakeout"`` (deceptive, aliases ``"deceptive"`` / ``"interrupted"``): V-vi.
- Only the **final two spans** are replaced, keeping their durations (four
  beats each); the old chords and decorations are cleared, so chords one
  and two stay ``Am F`` in every variant.
- Formula chords are key-relative: integer degrees follow the bound scale's
  qualities (``4`` is iv in A minor but IV in C major) while ``"V"`` is
  always the major dominant by convention (E major in A minor). Because the
  source uses concrete chord names, the result is a *mixed* progression
  (``is_concrete`` is ``False``) whose tail resolves at bind time.

Layout: four dedicated 4-bar sections (``strong``, ``soft``, ``open``,
``fakeout``) each bind their own ``.cadence(name)`` variant through
``section_chords``. Key (A minor), rhythm, voicing and seed are identical
across all four blocks, so only the final two chords differ. The assertions
also resolve every variant in C major to show the same formulas follow the
other key's qualities.

Renders 16 bars to ``01_progression_cadence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

CADENCE_NAMES = ["strong", "soft", "open", "fakeout"]
SOURCE = subsequence.progression(["Am", "F", "C", "G"], beats=4)

EXPECTED = {
	("A", "minor"): {
		"strong": ["Am", "F", "E", "Am"],
		"soft": ["Am", "F", "Dm", "Am"],
		"open": ["Am", "F", "Dm", "E"],
		"fakeout": ["Am", "F", "E", "F"],
	},
	("C", "major"): {
		"strong": ["Am", "F", "G", "C"],
		"soft": ["Am", "F", "F", "C"],
		"open": ["Am", "F", "F", "G"],
		"fakeout": ["Am", "F", "G", "Am"],
	},
}

variants = {name: SOURCE.cadence(name) for name in CADENCE_NAMES}

# Verify substitution: tail replaced, head and durations kept, mixed result.
assert SOURCE.is_concrete
for key_name, scale_name in EXPECTED:
	for name, variant in variants.items():
		assert not variant.is_concrete
		assert [span.beats for span in variant.spans] == [4.0] * 4
		resolved = variant.resolve(key_name, scale_name)
		names = [chord.name() for chord in resolved.chords]
		assert names == EXPECTED[(key_name, scale_name)][name], (key_name, name, names)
		assert names[:2] == ["Am", "F"]

# Aliases substitute exactly the same tail as their canonical name.
for alias, canonical in [("authentic", "strong"), ("perfect", "strong"), ("plagal", "soft"), ("half", "open"), ("deceptive", "fakeout"), ("interrupted", "fakeout")]:
	assert SOURCE.cadence(alias) == variants[canonical]

composition = subsequence.Composition(bpm=92, key="A", scale="minor", seed=31)
composition.harmony(cycle_beats=4)
composition.form([subsequence.Section(name, bars=4) for name in CADENCE_NAMES])

for name, variant in variants.items():
	composition.section_chords(name, variant)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the bound chord for the bar, identical voicing in every section."""

	p.chord(chord, root=57, velocity=78, duration=3.8, count=4)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the chord root on the downbeat and the offbeat of beat three."""

	root = chord.root_note(36)
	p.note(root, beat=0.0, velocity=96, duration=1.5)
	p.note(root, beat=2.5, velocity=84, duration=1.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
