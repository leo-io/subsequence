"""Didactic example 01 - Tuning factories and cent-offset verification.

Focuses on constructing ``subsequence.Tuning`` objects through all five factory
methods and verifying their equivalence and pitch-bend mapping:

- ``Tuning.from_scl(source)``: Parse a Scala ``.scl`` file from disk (written
  here to a temporary file via ``tempfile.TemporaryDirectory`` so the example
  is self-contained).
- ``Tuning.from_scl_string(text)``: Parse the same Scala ``.scl`` definition
  directly from an in-memory string.
- ``Tuning.from_cents(cents, description="")``: Construct a tuning from explicit
  cent offsets for degrees ``1..N`` (degree ``0`` = ``0.0`` cents is implicit).
- ``Tuning.from_ratios(ratios, description="")``: Construct a tuning from
  frequency ratios relative to ``1/1`` (converted via ``1200 * log2(ratio)``).
- ``Tuning.equal(divisions=12, period=1200.0)``: Construct equal divisions of
  any period - demonstrated with 19-TET (``divisions=19, period=1200.0``) and
  Bohlen-Pierce tritave (``divisions=13, period=1901.955``).

Degree ``0`` (``0.0`` cents / ``1/1``) is implicit in ``from_cents``,
``from_ratios``, and ``.scl``. The example asserts that ``size``,
``period_cents``, cent offsets, and ``pitch_bend_for_note()`` outputs match
across all four representations of 5-limit Just Intonation major.

Renders 16 bars to ``01_tuning_from_scl.mid`` (bars 1-8 in 19-TET, bars 9-16
in Bohlen-Pierce).
"""

import math
import pathlib
import tempfile

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

JI_RATIOS = [9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1]
JI_CENTS = [1200.0 * math.log2(r) for r in JI_RATIOS]

JI_SCL_TEXT = """! ji_major.scl
!
5-limit Just Intonation major
 7
!
 9/8
 5/4
 4/3
 3/2
 5/3
 15/8
 2/1
"""

# Construct the identical 5-limit JI major scale via all four factories.
with tempfile.TemporaryDirectory() as tmpdir:
	scl_path = pathlib.Path(tmpdir) / "ji_major.scl"
	scl_path.write_text(JI_SCL_TEXT, encoding="utf-8")
	ji_from_scl = subsequence.Tuning.from_scl(scl_path)

ji_from_str = subsequence.Tuning.from_scl_string(JI_SCL_TEXT)
ji_from_cents = subsequence.Tuning.from_cents(JI_CENTS, description="5-limit JI major")
ji_from_ratios = subsequence.Tuning.from_ratios(JI_RATIOS, description="5-limit JI major")

# Assert matching size, period_cents, and cent offsets across all four.
for tuning in (ji_from_scl, ji_from_str, ji_from_cents, ji_from_ratios):
	assert tuning.size == 7
	assert math.isclose(tuning.period_cents, 1200.0, abs_tol=1e-6)
	for actual, expected in zip(tuning.cents, JI_CENTS):
		assert math.isclose(actual, expected, abs_tol=1e-6)

# Verify pitch_bend_for_note(midi_note, reference_note=60, bend_range=2.0).
# Degree 0 (midi_note=60) is the unison (0.0 cents) with zero bend.
note_0, bend_0 = ji_from_ratios.pitch_bend_for_note(60, reference_note=60, bend_range=2.0)
assert (note_0, bend_0) == (60, 0.0)

# Degree 2 (midi_note=62 -> 5/4 major third, ~386.31 cents -> 13.69 cents flat of E4 = 64).
note_2, bend_2 = ji_from_ratios.pitch_bend_for_note(62, reference_note=60, bend_range=2.0)
assert note_2 == 64
assert bend_2 < 0.0
assert (note_2, round(bend_2, 6)) == (
	ji_from_scl.pitch_bend_for_note(62, reference_note=60, bend_range=2.0)[0],
	round(ji_from_scl.pitch_bend_for_note(62, reference_note=60, bend_range=2.0)[1], 6),
)

# Equal divisions of different periods: 19-TET (octave) vs Bohlen-Pierce (tritave).
tet_19 = subsequence.Tuning.equal(19, period=1200.0)
bp_13 = subsequence.Tuning.equal(13, period=1901.955)

assert tet_19.size == 19
assert math.isclose(tet_19.period_cents, 1200.0, abs_tol=1e-6)
assert bp_13.size == 13
assert math.isclose(bp_13.period_cents, 1901.955, abs_tol=1e-6)

MELODY_DEGREES = [60, 62, 64, 65, 67, 69, 71, 72]

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)


@composition.pattern(channel=1, beats=4)
def equal_temperament_comparison (p: subsequence.PatternBuilder) -> None:

	"""Compare 19-TET (bars 1-8) against Bohlen-Pierce tritave (bars 9-16)."""

	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=MELODY_DEGREES, velocity=86, durations=0.45)

	if p.cycle < 8:
		p.apply_tuning(tet_19, bend_range=2.0, reference_note=60)
	else:
		p.apply_tuning(bp_13, bend_range=2.0, reference_note=60)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
