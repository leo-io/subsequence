"""Example 09 - side-by-side tuning comparison with identical reference note.

Compares the same 8 scale degrees across two contrasting 7-note tunings using
the exact same ``reference_note=60`` and ``bend_range=2.0``:
- 5-limit Just Intonation major (pure 5/4 thirds, pure 3/2 fifths)
- Pythagorean major (pure 3/2 fifths, sharp 81/64 thirds)

Prints cents, nearest 12-TET MIDI note, and normalised pitch-bend correction
side by side, marking every degree where the two mappings diverge.

Listen for:
- Bars 1-2: warm, beatless Just Intonation thirds (E, A, B).
- Bars 3-4: brighter, sharper Pythagorean thirds (+22 cents sharper on E).

Run: ``uv run python examples/microtonality-and-pitch-expression/09_tuning_comparison.py``
Inputs: none.
Expected output: prints a comparison table marking diverging degrees and
renders 4 bars to ``09_tuning_comparison.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
REFERENCE_NOTE = 60
BEND_RANGE = 2.0

TUNING_JI = subsequence.Tuning.from_ratios(
	[9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1],
	description="5-limit Just Intonation",
)
TUNING_PYTH = subsequence.Tuning.from_ratios(
	[9 / 8, 81 / 64, 4 / 3, 3 / 2, 27 / 16, 243 / 128, 2 / 1],
	description="Pythagorean",
)

DEGREES = list(range(REFERENCE_NOTE, REFERENCE_NOTE + 8))

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("just_intonation", bars=2),
	subsequence.Section("pythagorean", bars=2),
], loop=True)


def _degree_cents (tuning: subsequence.Tuning, degree_index: int) -> float:

	"""Return cents above the reference note for a 0-based scale degree."""

	if degree_index == 0:
		return 0.0
	octave, step = divmod(degree_index - 1, tuning.size)
	return octave * tuning.period_cents + tuning.cents[step]


@composition.pattern(channel=1, beats=4)
def comparison_line (p):

	"""Play the same 8-note major scale in Just Intonation, then Pythagorean."""

	section = p.section.name if p.section else "just_intonation"
	active_tuning = TUNING_JI if section == "just_intonation" else TUNING_PYTH
	start = (p.cycle % 2) * 4

	for offset in range(4):
		note = DEGREES[start + offset]
		nearest, bend = active_tuning.pitch_bend_for_note(
			note,
			reference_note=REFERENCE_NOTE,
			bend_range=BEND_RANGE,
		)
		beat = float(offset)
		p.pitch_bend(bend, beat=beat)
		p.note(nearest, beat=beat, duration=0.85, velocity=86)

	if p.cycle % 2 == 1:
		p.pitch_bend(0.0, beat=3.95)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Comparison (reference={REFERENCE_NOTE}, bend_range=+/-{BEND_RANGE} st):")
	print("Deg  JI_cents  JI_note  JI_bend  |  Py_cents  Py_note  Py_bend  |  Status")
	for i, note in enumerate(DEGREES):
		ji_c = _degree_cents(TUNING_JI, i)
		py_c = _degree_cents(TUNING_PYTH, i)
		ji_n, ji_b = TUNING_JI.pitch_bend_for_note(note, reference_note=REFERENCE_NOTE, bend_range=BEND_RANGE)
		py_n, py_b = TUNING_PYTH.pitch_bend_for_note(note, reference_note=REFERENCE_NOTE, bend_range=BEND_RANGE)
		diverges = (ji_n != py_n) or (abs(ji_b - py_b) > 1e-4)
		status = "DIVERGES" if diverges else "same"
		print(f" {i:2d}   {ji_c:6.1f}     {ji_n:3d}    {ji_b:+.4f}  |   {py_c:6.1f}     {py_n:3d}    {py_b:+.4f}  |  {status}")
