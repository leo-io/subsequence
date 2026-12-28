"""Didactic example 01 - Form and Section immutable structural values.

Focuses on ``subsequence.Section`` and ``subsequence.Form``:

- ``Section(name, bars, energy=0.5, key=None, scale=None)``:
  - ``name``: Non-empty section label (e.g. ``"a"``, ``"b"``).
  - ``bars``: Length in bars (integer >= 1).
  - ``energy``: Intensity dial in ``0.0..1.0`` (default ``0.5``).
  - ``key``: Optional section-level tonic override; inherits form-level, then
    composition-level key when ``None``.
  - ``scale``: Optional section-level scale/mode override; inherits form-level,
    then composition-level scale when ``None``.
- ``Form(sections, key=None, scale=None)``:
  - ``sections``: Iterable of ``Section`` values or ``(name, bars)`` tuples.
  - ``key`` / ``scale``: Form-tier tonal defaults inherited by any section that
    omits them.
  - ``.bars``: Total length in bars across all sections.
  - ``.describe()``: Readable one-section-per-line summary.

Demonstrates that both ``Form`` and ``Section`` are frozen immutable values,
and that reusing a section name (``"a"``) allows distinct per-occurrence
payloads (A1 vs A2).

Renders 16 bars to ``01_form.mid``.
"""

import dataclasses
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

section_a1 = subsequence.Section("a", 4, energy=0.3)
section_b = subsequence.Section("b", 8, energy=0.9, key="E", scale="dorian")
section_a2 = subsequence.Section("a", 4, energy=0.7, key="G", scale="lydian")

assert section_a1.energy == 0.3
assert section_a1.key is None
assert section_a1.scale is None
assert subsequence.Section("default", 4).energy == 0.5

form = subsequence.Form([section_a1, section_b, section_a2], key="C", scale="ionian")

assert form.bars == 16
assert len(form) == 3

# Form and Section are frozen dataclasses - mutation raises FrozenInstanceError.
for target, field, value in [
	(section_a1, "bars", 8),
	(form, "key", "D"),
]:
	try:
		setattr(target, field, value)
	except dataclasses.FrozenInstanceError:
		pass
	else:
		raise AssertionError(f"Expected {type(target).__name__} to be frozen")

description = form.describe()
assert "16 bars" in description
assert "key=C scale=ionian" in description
assert "key=E  scale=dorian" in description
assert "key=G  scale=lydian" in description

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=101)
composition.form(form, at_end="stop")
composition.section_chords("a", ["I", "vi", "IV", "V"])
composition.section_chords("b", ["i", "IV", "i", "VII"])

LEAD_MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=86, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=82, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=90, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(6), velocity=84, duration=0.8),
	],
	length=4.0,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play the same degree motif so section key/scale inheritance is audible."""

	p.motif(LEAD_MOTIF, root=60, velocity=int(55 + 45 * p.energy), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the section chord as a soft pad."""

	p.chord(chord, root=48, velocity=int(48 + 30 * p.energy), duration=3.8)


if __name__ == "__main__":

	print(description)
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
