"""Live editing at 960 PPQN: a save, a new part and a removal land on the grid, with nothing doubled or left hanging.

The live paths (a save re-declaring a running part, a new part graduating at
its next length boundary, ``unregister``) all count in pulses, and used to
count in 24ths of a beat.  These run them mid-render at the default 960 and
check what a listener hears: where each part starts and stops, that no note
plays twice, and that every note that starts also ends.
"""

import pathlib
import typing

import mido

import subsequence


def _live () -> subsequence.Composition:

	composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120)
	composition._is_live = True

	return composition


def _notes (path: str) -> typing.List[typing.Tuple[float, str, int, int]]:

	"""(beat, on/off, note, 1-16 channel), checking that every note that starts also stops."""

	mid = mido.MidiFile(path)
	assert mid.ticks_per_beat == 960

	now = 0
	notes = []
	sounding: typing.Dict[typing.Tuple[int, int], int] = {}

	for message in mid.tracks[0]:
		now += message.time
		if message.type in ("note_on", "note_off"):
			on = message.type == "note_on" and message.velocity > 0
			key = (message.channel, message.note)
			sounding[key] = sounding.get(key, 0) + (1 if on else -1)
			notes.append((now / mid.ticks_per_beat, "on" if on else "off", message.note, message.channel + 1))

	assert not any(sounding.values()), f"left sounding or released twice: {sounding}"

	return notes


def test_a_save_a_new_part_and_a_removal_mid_render (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""Bar 1: the lead is saved with a new note and the pad is added; bar 3: the lead is removed."""

	composition = _live()

	def lead (p: typing.Any) -> None:
		p.note(60, beat=0.01, duration=0.5)

	def lead_saved (p: typing.Any) -> None:
		p.note(64, beat=0.01, duration=0.5)

	lead_saved.__name__ = "lead"

	def pad (p: typing.Any) -> None:
		p.note(48, beat=0, duration=4)

	composition.pattern(channel=1, beats=4)(lead)

	async def edits (p: typing.Any) -> None:

		if p.cycle == 1:
			composition.pattern(channel=1, beats=4)(lead_saved)
			composition.pattern(channel=2, beats=4)(pad)
			await composition._activate_new_pending_patterns()

		if p.cycle == 3:
			composition.unregister("lead")

	composition.schedule(edits, cycle_beats=4)

	path = str(tmp_path / "live.mid")
	composition.render(bars=6, filename=path)

	notes = _notes(path)
	lead_onsets = [(beat, note) for beat, kind, note, channel in notes if channel == 1 and kind == "on"]
	pad_onsets = [beat for beat, kind, note, channel in notes if channel == 2 and kind == "on"]

	# The 0.01-beat offset survives, truncated to pulse 9 as positions always
	# are (it was 0 at 24 PPQN); the save is heard from bar 1, the removal
	# from bar 3.
	assert [note for _, note in lead_onsets] == [60, 64, 64]
	assert [beat for beat, _ in lead_onsets] == [9 / 960, 4 + 9 / 960, 8 + 9 / 960]

	# A new part comes in at its next length boundary after the save, and
	# plays to the end, one note a bar.
	assert pad_onsets
	assert all(beat % 4 == 0 for beat in pad_onsets)
	assert pad_onsets == sorted(set(pad_onsets))
	assert pad_onsets[-1] == 20.0
