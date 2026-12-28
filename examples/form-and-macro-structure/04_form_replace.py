"""Didactic example 04 - Form.replace, Form.insert, and Form.with_energy.

Focuses on immutable 1-based structural edits on ``subsequence.Form``:

- ``replace(slot, section=None, **changes)``: Replace the section at a
  1-based ``slot`` either by passing a whole ``Section`` or keyword field
  overrides (e.g. ``bars=8``).
- ``insert(slot, section)``: Insert a ``Section`` at a 1-based ``slot``,
  shifting existing sections at or after that slot to the right.
- ``with_energy(energies)``: Return a new ``Form`` with updated ``energy``
  payloads for every named section in the ``energies`` dict.

Retains references to ``f1``, ``f2``, ``f3``, and ``f4`` to prove every edit
leaves prior ``Form`` values untouched.

Renders ``f4`` (20 bars) to ``04_form_replace.mid`` to hear the final edited
form in full.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

f1 = subsequence.Form([
	subsequence.Section("intro", 4, energy=0.3),
	subsequence.Section("verse", 6, energy=0.5),
	subsequence.Section("chorus", 6, energy=0.8),
])
assert f1.bars == 16
assert [s.name for s in f1.sections] == ["intro", "verse", "chorus"]

# 1. Replace slot 2 (1-based) by field override, then replace slot 3 with a full Section.
f2 = f1.replace(2, bars=8)
f2_full = f2.replace(3, subsequence.Section("chorus", 6, energy=0.85))
assert f1.bars == 16
assert f2.bars == 18
assert f2_full.sections[2].energy == 0.85

# 2. Insert a 2-bar break at slot 2, shifting old slot 2 ("verse") right to slot 3.
f3 = f2.insert(2, subsequence.Section("break", 2, energy=0.25))
assert f2.bars == 18
assert f3.bars == 20
assert [s.name for s in f3.sections] == ["intro", "break", "verse", "chorus"]

# 3. Redistribute energies by section name.
f4 = f3.with_energy({"verse": 0.4, "chorus": 0.95})
assert f3.sections[2].energy == 0.5
assert f4.sections[2].energy == 0.4
assert f4.sections[3].energy == 0.95
assert f4.bars == 20

composition = subsequence.Composition(bpm=118, key="C", scale="ionian", seed=21)
composition.form(f4, at_end="stop")
composition.section_chords("intro", ["I", "IV"])
composition.section_chords("break", ["vi", "IV"])
composition.section_chords("verse", ["I", "V", "vi", "IV"])
composition.section_chords("chorus", ["IV", "V", "I", "vi"])

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=82, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=80, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=88, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(3), velocity=78, duration=0.8),
	],
	length=4.0,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Scale velocity with each section's edited energy payload."""

	p.motif(MOTIF, root=60, velocity=int(50 + 55 * p.energy), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the section chord."""

	p.chord(chord, root=48, velocity=int(45 + 35 * p.energy), duration=3.8)


if __name__ == "__main__":

	print(f4.describe())
	composition.render(bars=f4.bars, filename=OUTPUT_MIDI, split_channels=False)
