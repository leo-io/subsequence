"""Didactic example 07 - Progression.resolve relative-to-concrete mapping.

Demonstrates ``Progression.resolve(key, scale="ionian")`` across four tonal
contexts using a mixed progression of three Roman numerals and one concrete
reference chord (``["I", "IV", "V", "Eb"]``):

- ``key``: Tonic note name (``str``, e.g. ``"C"``) or integer pitch class
  (``0..11``, e.g. ``7`` for G). Note: the actual parameter name is ``key``,
  NOT ``key_pc`` as listed in ``readme.md``.
- ``scale``: Mode/scale name (default ``"ionian"``), here comparing
  ``"ionian"``, ``"aeolian"``, and ``"dorian"``.

Relative spans adapt root and quality to ``key`` and ``scale``, while the
concrete ``"Eb"`` reference chord remains invariant across all four
resolutions. Every resolved progression reports ``is_concrete == True``.

Renders 16 bars to ``07_progression_resolve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

template = subsequence.progression(["I", "IV", "V", "Eb"], beats=4.0)
assert template.is_concrete is False

res_c_ionian = template.resolve(key="C", scale="ionian")
res_g_ionian = template.resolve(key=7, scale="ionian")
res_c_aeolian = template.resolve(key="C", scale="aeolian")
res_c_dorian = template.resolve(key="C", scale="dorian")

for resolved in (res_c_ionian, res_g_ionian, res_c_aeolian, res_c_dorian):
	assert resolved.is_concrete is True
	# Concrete "Eb" reference span is invariant across all four resolutions.
	# Concrete "Eb" reference span is invariant across all four resolutions (root_pc=3, major; Chord.name() spells it "D#").
	assert resolved.spans[3].chord.root_pc == 3 and resolved.spans[3].chord.quality == "major"

# Verify mode adaptation on the relative spans.
assert res_c_ionian.spans[0].chord.name() == "C"
assert res_g_ionian.spans[0].chord.name() == "G"
# Uppercase Roman numerals retain explicit major quality across modes.
assert res_c_aeolian.spans[0].chord.name() == "C"
assert res_c_dorian.spans[1].chord.name() == "F"

# Concatenate all four 4-bar resolutions into one 16-bar journey.
full_progression = subsequence.Progression(
	res_c_ionian.spans + res_g_ionian.spans + res_c_aeolian.spans + res_c_dorian.spans
)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=full_progression, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained chords cycling through C ionian, G ionian, C aeolian, and C dorian."""

	p.chord(chord.tones(root=60, count=4), velocity=78, duration=3.6)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root bass line outlining each modal resolution."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=92, duration=3.4)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
