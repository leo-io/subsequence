"""Didactic example 02 - the Cadence vocabulary (``cadence_formula``).

Focuses exclusively on ``subsequence.cadences.cadence_formula(name)``, which
returns a frozen ``Cadence(name, theory_name, formula, close_degree)``:

- Canonical producer names and their formulas (progression-element grammar):
  ``strong`` -> ``("V", 1)`` close ``1``; ``soft`` -> ``(4, 1)`` close ``1``;
  ``open`` -> ``(4, "V")`` close ``5``; ``fakeout`` -> ``("V", 6)`` close
  ``1`` (the melody resolves as promised while the harmony swerves).
- Theory aliases: ``authentic`` / ``perfect`` -> ``strong``, ``plagal`` ->
  ``soft``, ``half`` -> ``open``, ``deceptive`` / ``interrupted`` ->
  ``fakeout``. Each alias returns the identical ``Cadence`` as its canonical
  name.
- Lookup strips whitespace and lower-cases (``" AUTHENTIC "`` works).
- An unknown name raises ``ValueError`` listing every valid name and alias; a
  non-string raises ``TypeError``.

The module asserts the whole table, then audibly renders each canonical
cadence as the tail of a 4-bar block (``Progression.cadence``) with the
melody landing on ``close_degree`` (``Motif.generate(cadence=)``), so the
vocabulary is heard rather than only checked. The source progression, key
(C major), rhythm and seeds are fixed across blocks.

Renders 16 bars to ``02_cadence_names.mid``.
"""

import pathlib

import subsequence
import subsequence.cadences

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
LEAD_CHANNEL = 2

CANONICAL = {
	"strong": ("authentic", ("V", 1), 1, ["authentic", "perfect"]),
	"soft": ("plagal", (4, 1), 1, ["plagal"]),
	"open": ("half", (4, "V"), 5, ["half"]),
	"fakeout": ("deceptive", ("V", 6), 1, ["deceptive", "interrupted"]),
}

for name, (theory_name, formula, close_degree, aliases) in CANONICAL.items():
	cadence = subsequence.cadences.cadence_formula(name)
	assert isinstance(cadence, subsequence.Cadence)
	assert cadence.name == name
	assert cadence.theory_name == theory_name
	assert cadence.formula == formula
	assert cadence.close_degree == close_degree

	for alias in aliases:
		assert subsequence.cadences.cadence_formula(alias) == cadence

	# Case and whitespace are normalised.
	assert subsequence.cadences.cadence_formula(f"  {name.upper()} ") == cadence
	assert subsequence.cadences.cadence_formula(f" {aliases[0].upper()} ") == cadence

# Every alias in the module table is covered, none left unchecked.
covered = {alias for entry in CANONICAL.values() for alias in entry[3]}
assert covered == set(subsequence.cadences._ALIASES)

# Unknown names list every canonical name and alias.
try:
	subsequence.cadences.cadence_formula("bogus")
	raise AssertionError("unknown cadence should raise ValueError")
except ValueError as error:
	for valid in list(CANONICAL) + sorted(covered):
		assert valid in str(error), valid

try:
	subsequence.cadences.cadence_formula(5)  # type: ignore[arg-type]
	raise AssertionError("non-string cadence should raise TypeError")
except TypeError:
	pass

composition = subsequence.Composition(bpm=100, key="C", scale="major", seed=52)
composition.harmony(cycle_beats=4)
composition.form([subsequence.Section(name, bars=4) for name in CANONICAL])

SOURCE = subsequence.progression(["C", "Am", "F", "G"], beats=4)
SHARED_RHYTHM = [0.0, 1.0, 2.0, 3.0]

for name in CANONICAL:
	composition.section_chords(name, SOURCE.cadence(name))

# One 1-bar melodic close per cadence; the 4-bar block plays it on its last bar.
closes = {
	name: subsequence.Motif.generate(
		rhythm=SHARED_RHYTHM,
		scale="major",
		cadence=name,
		velocities=88,
		durations=0.8,
		seed=7,
	)
	for name in CANONICAL
}

for name, close in closes.items():
	last = close.events[-1].pitch
	assert isinstance(last, subsequence.Degree)
	assert last.step == subsequence.cadences.cadence_formula(name).close_degree


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the bound chord for the bar."""

	p.chord(chord, root=48, velocity=74, duration=3.8, count=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play the cadence's melodic close in the final bar of each block."""

	if p.section is None or p.section.bar != p.section.bars - 1:
		return

	p.motif(closes[p.section.name], root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
