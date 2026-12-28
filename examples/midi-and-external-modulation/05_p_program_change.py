"""Didactic example 05 - p.program_change and subsequence.bank_select.

Focuses on ``PatternBuilder.program_change()`` and
``subsequence.bank_select()``:

- ``program``: General MIDI patch number (``0..127``).
- ``beat``: Beat position within the pattern (default ``0.0``).
- ``bank_msb``: Optional Bank Select coarse (CC 0, ``0..127``).
- ``bank_lsb``: Optional Bank Select fine (CC 32, ``0..127``).
- ``subsequence.bank_select(bank)``: Splits a 14-bit bank number
  (``0..16383``) into ``(msb, lsb)``.

Demonstrates three patch selections at ``beat=0.0`` before the first note:
1. ``program=12`` alone (no bank CCs).
2. ``program=12, bank_msb=2`` (CC 0 then PC).
3. ``program=12, bank_msb=2, bank_lsb=4`` (CC 0, CC 32, then PC).

Verifies strict ordering: CC 0 (MSB) -> CC 32 (LSB) -> Program Change at
``beat``, preceding any simultaneous note-on at the same beat.

Renders 16 bars to ``05_p_program_change.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.3)

# Verify bank_select helper.
msb, lsb = subsequence.bank_select(2 * 128 + 4)
assert (msb, lsb) == (2, 4)

# Verify strict event ordering on Pattern.
p1 = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p1, cycle=0).program_change(12, beat=0.0)
assert [(ev.message_type, ev.value) for ev in p1.cc_events] == [
	("program_change", 12),
]

p2 = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p2, cycle=0).program_change(12, beat=0.0, bank_msb=2)
assert [(ev.message_type, ev.control, ev.value) for ev in p2.cc_events] == [
	("control_change", 0, 2),
	("program_change", 0, 12),
]

p3 = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p3, cycle=0).program_change(12, beat=0.0, bank_msb=msb, bank_lsb=lsb)
assert [(ev.message_type, ev.control, ev.value) for ev in p3.cc_events] == [
	("control_change", 0, 2),
	("control_change", 32, 4),
	("program_change", 0, 12),
]


@composition.pattern(channel=SYNTH_CHANNEL, beats=4)
def patch_switcher (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Switch program/bank before playing a chord on the same beat."""

	phase = p.cycle % 4

	if phase == 0:
		p.program_change(12, beat=0.0)
	elif phase == 1:
		p.program_change(12, beat=0.0, bank_msb=2)
	elif phase == 2:
		bank_msb, bank_lsb = subsequence.bank_select(2 * 128 + 4)
		p.program_change(12, beat=0.0, bank_msb=bank_msb, bank_lsb=bank_lsb)
	else:
		p.program_change(0, beat=0.0, bank_msb=0, bank_lsb=0)

	p.chord(chord.tones(root=60, count=3), beat=0.0, duration=3.5, velocity=82)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	events = [
		msg for track in midi_file.tracks for msg in track
		if msg.type in ("control_change", "program_change", "note_on")
	]
	pc_indices = [i for i, msg in enumerate(events) if msg.type == "program_change"]
	assert len(pc_indices) > 0
	# First program_change must precede the first note_on.
	first_note_idx = next(i for i, msg in enumerate(events) if msg.type == "note_on")
	assert pc_indices[0] < first_note_idx
	# Third patch change (index 2) must be immediately preceded by CC 0 then CC 32.
	idx3 = pc_indices[2]
	assert events[idx3 - 2].type == "control_change" and events[idx3 - 2].control == 0
	assert events[idx3 - 1].type == "control_change" and events[idx3 - 1].control == 32
