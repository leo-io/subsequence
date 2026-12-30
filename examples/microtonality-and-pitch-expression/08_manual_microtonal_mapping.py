"""Example 08 - manual microtonal mapping with Tuning.pitch_bend_for_note().

Constructs a 5-limit just intonation major scale with ``Tuning.from_ratios()``
and calls ``pitch_bend_for_note()`` explicitly for each degree using a shared
reference note (C4 = 60) and pitch-bend range (+/-2 semitones). Prints the
nearest 12-TET MIDI note and normalised bend correction, plays a monophonic
scale line using those exact bends, and resets pitch bend to 0.0 at the end.

Synth setup:
- Use a monophonic patch with pitch-bend range set to +/-2 semitones
  (matching ``BEND_RANGE = 2.0``).

Listen for:
- Beatless pure major third (E, ~14 cents flat of 12-TET) and pure major
  sixth (A, ~16 cents flat of 12-TET).
- Clean return to neutral pitch bend at the end of the phrase.

Run: ``uv run python examples/microtonality-and-pitch-expression/08_manual_microtonal_mapping.py``
Inputs: none.
Expected output: prints the MIDI note and pitch-bend correction per degree and
renders 4 bars to ``08_manual_microtonal_mapping.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
REFERENCE_NOTE = 60
BEND_RANGE = 2.0

JUST_MAJOR = subsequence.Tuning.from_ratios(
	[9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1],
	description="5-limit Just Intonation major",
)
DEGREES = list(range(REFERENCE_NOTE, REFERENCE_NOTE + 8))

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=42)


@composition.pattern(channel=1, beats=4)
def ji_melody (p):

	"""Play the 8-note just intonation scale with explicit pitch-bend resets."""

	start = (p.cycle % 2) * 4
	for offset in range(4):
		degree_note = DEGREES[start + offset]
		nearest_note, bend = JUST_MAJOR.pitch_bend_for_note(
			degree_note,
			reference_note=REFERENCE_NOTE,
			bend_range=BEND_RANGE,
		)
		beat = float(offset)
		p.pitch_bend(bend, beat=beat)
		p.note(nearest_note, beat=beat, duration=0.85, velocity=86)

	# Reset pitch bend to neutral at the end of the phrase.
	if p.cycle % 2 == 1:
		p.pitch_bend(0.0, beat=3.95)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Tuning: {JUST_MAJOR.description} (reference={REFERENCE_NOTE}, bend_range=+/-{BEND_RANGE} st)")
	print("Degree  InputMIDI  Nearest12TET  BendNorm  ApproxCentsOffset")
	for i, note in enumerate(DEGREES):
		nearest, bend = JUST_MAJOR.pitch_bend_for_note(note, reference_note=REFERENCE_NOTE, bend_range=BEND_RANGE)
		cents_offset = bend * BEND_RANGE * 100.0
		print(f"  {i:2d}      {note:3d}         {nearest:3d}        {bend:+.4f}      {cents_offset:+.1f} c")
