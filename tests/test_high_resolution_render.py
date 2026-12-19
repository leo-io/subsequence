"""A render at any internal resolution writes the same piece, finer where it was placed finer.

The internal clock was fixed at 24 pulses to the beat, so swing, grooves and
humanised timing were all rounded to a twenty-fourth of a beat (about 21 ms at
120 BPM), and the file was written at 480 ticks with every pulse 20 ticks
apart.  ``Composition(ppqn=...)`` sets the resolution, 960 by default, and
``export_ppqn`` the file's ticks to the beat.  These pin what a render writes at
each: where notes land, what the file says about its own resolution, and that
nothing a DAW reads (a negative delta, a zero-length note, a track that ends
early) comes out of the conversion between the two.
"""

import os
import pathlib
import sys
import typing

import mido
import pytest

import subsequence

sys.path.insert(0, os.path.dirname(__file__))

import resolution_piece  # noqa: E402


RESOLUTIONS = (24, 48, 96, 192, 240, 480, 960, 1920)


def _render (composition: subsequence.Composition, tmp_path: pathlib.Path, bars: int, name: str = "out.mid") -> mido.MidiFile:

	path = str(tmp_path / name)
	composition.render(bars=bars, filename=path)

	return mido.MidiFile(path)


def _absolute (mid: mido.MidiFile) -> typing.List[typing.List[typing.Tuple[int, mido.Message]]]:

	"""Each track as (absolute tick, message), in file order."""

	tracks = []

	for track in mid.tracks:
		now = 0
		timeline = []
		for message in track:
			now += message.time
			timeline.append((now, message))
		tracks.append(timeline)

	return tracks


def _notes (mid: mido.MidiFile) -> typing.List[typing.Tuple[float, float, int, int]]:

	"""Every note as (onset in beats, length in beats, channel, pitch), sorted."""

	notes = []

	for timeline in _absolute(mid):
		held: typing.Dict[typing.Tuple[int, int], typing.List[int]] = {}
		for tick, message in timeline:
			if message.type == "note_on" and message.velocity > 0:
				held.setdefault((message.channel, message.note), []).append(tick)
			elif message.type in ("note_on", "note_off"):
				starts = held.get((message.channel, message.note))
				assert starts, f"a note-off with no note sounding: {message} at tick {tick}"
				start = starts.pop(0)
				notes.append((start / mid.ticks_per_beat, (tick - start) / mid.ticks_per_beat, message.channel, message.note))
		assert not any(held.values()), f"notes left sounding at the end of the file: {held}"

	return sorted(notes)


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_the_piece_renders_at_every_resolution_with_the_same_notes (patch_midi: None, tmp_path: pathlib.Path, ppqn: int) -> None:

	"""Bass and keys play the same notes at every resolution, each within a twenty-fourth of a beat of where 24 PPQN put it."""

	legacy = [n for n in _notes(_render(resolution_piece.build(ppqn=24), tmp_path, 6, "legacy.mid")) if n[2] != 9]
	fine = [n for n in _notes(_render(resolution_piece.build(ppqn=ppqn), tmp_path, 6)) if n[2] != 9]

	assert [(channel, pitch) for _, _, channel, pitch in sorted(legacy, key=lambda n: (n[2], n[0]))] == \
		[(channel, pitch) for _, _, channel, pitch in sorted(fine, key=lambda n: (n[2], n[0]))]

	by_channel = lambda notes: sorted(notes, key=lambda n: (n[2], n[0], n[3]))  # noqa: E731

	for before, after in zip(by_channel(legacy), by_channel(fine)):
		assert after[0] == pytest.approx(before[0], abs=1 / 24 + 1e-9), (before, after)


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_the_file_is_written_at_960_ticks_or_finer_by_default (patch_midi: None, tmp_path: pathlib.Path, ppqn: int) -> None:

	"""``export_ppqn`` left alone writes 960 ticks to the beat, or the internal resolution when that is finer."""

	composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, ppqn=ppqn)

	@composition.pattern(channel=1, beats=4)
	def part (p: typing.Any) -> None:
		p.note(60, beat=1, duration=0.5)

	mid = _render(composition, tmp_path, 1)

	assert mid.ticks_per_beat == max(960, ppqn)
	assert _notes(mid) == [(1.0, 0.5, 0, 60)]


def test_an_offset_finer_than_a_twenty_fourth_of_a_beat_survives (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""A note a hundredth of a beat late is written late at 960 PPQN; at 24 it falls back onto the beat."""

	def piece (ppqn: int) -> subsequence.Composition:

		composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, ppqn=ppqn, export_ppqn=960)

		@composition.pattern(channel=1, beats=4)
		def part (p: typing.Any) -> None:
			p.note(60, beat=1.01, duration=0.25)

		return composition

	assert [onset for onset, *_ in _notes(_render(piece(960), tmp_path, 1, "fine.mid"))] == [pytest.approx(1.01, abs=1 / 960)]
	assert [onset for onset, *_ in _notes(_render(piece(24), tmp_path, 1, "coarse.mid"))] == [1.0]


def test_swing_lands_between_the_twenty_fourths_at_960 (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""57% swing on sixteenths moves the off-beat by 0.035 beats: 34 pulses at 960, where 24 PPQN could only move it by one."""

	def piece (ppqn: int) -> subsequence.Composition:

		composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, ppqn=ppqn, export_ppqn=960)

		@composition.pattern(channel=1, beats=1)
		def hats (p: typing.Any) -> None:
			p.hit_steps(42, [0, 1, 2, 3], velocity=80)
			p.swing(57)

		return composition

	fine = [onset for onset, *_ in _notes(_render(piece(960), tmp_path, 1, "fine.mid"))]
	coarse = [onset for onset, *_ in _notes(_render(piece(24), tmp_path, 1, "coarse.mid"))]

	assert fine[1] - 0.25 == pytest.approx(0.035, abs=1 / 960)
	assert coarse[1] - 0.25 == pytest.approx(1 / 24)


@pytest.mark.parametrize("ppqn, export_ppqn", [
	pytest.param(960, 96, id="export-coarser"),
	pytest.param(960, 960, id="export-equal"),
	pytest.param(96, 1920, id="export-finer"),
	pytest.param(24, 480, id="legacy-file"),
])
def test_export_at_any_rate_is_a_file_a_daw_can_read (patch_midi: None, tmp_path: pathlib.Path, ppqn: int, export_ppqn: int) -> None:

	"""No negative deltas, no zero-length notes, no notes left on, and every track ends with the piece."""

	composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, ppqn=ppqn, export_ppqn=export_ppqn)

	@composition.pattern(channel=1, beats=4)
	def blips (p: typing.Any) -> None:
		# Notes one pulse long and notes sharing a beat with their neighbour's end.
		for beat in range(4):
			p.note(60 + beat, beat=beat, duration=1 / ppqn)
			p.note(72, beat=beat, duration=1)

	@composition.pattern(channel=2, beats=2)
	def sweep (p: typing.Any) -> None:
		p.cc_ramp(74, 0, 127, beat_start=0, beat_end=2)

	mid = _render(composition, tmp_path, 2)

	assert mid.ticks_per_beat == export_ppqn

	for track in mid.tracks:
		assert all(message.time >= 0 for message in track)
		assert track[-1].type == "end_of_track"

	notes = _notes(mid)

	assert notes, "the render played nothing"
	assert all(length > 0 for _, length, _, _ in notes), [n for n in notes if n[1] <= 0]
	assert {tick for tick, _ in (timeline[-1] for timeline in _absolute(mid))} == {8 * export_ppqn}


def test_a_note_off_and_the_next_note_on_keep_their_order_on_a_shared_tick (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""Legato notes meeting at a tick write the release first, at every export rate, so a DAW does not cut the new note."""

	for export_ppqn in (96, 480, 960, 1920):

		composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, export_ppqn=export_ppqn)

		@composition.pattern(channel=1, beats=4)
		def line (p: typing.Any) -> None:
			for beat in range(4):
				p.note(60, beat=beat, duration=1)

		(timeline,) = _absolute(_render(composition, tmp_path, 1, f"legato{export_ppqn}.mid"))
		kinds = [(tick, "off" if message.type == "note_off" or message.velocity == 0 else "on") for tick, message in timeline if message.type in ("note_on", "note_off")]

		for beat in (1, 2, 3):
			tick = beat * export_ppqn
			assert [kind for at, kind in kinds if at == tick] == ["off", "on"], (export_ppqn, kinds)


def test_controller_changes_keep_their_beats_at_960 (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""A ramp over two beats sends its steps on the control grid, a twenty-fourth of a beat apart, as at 24 PPQN."""

	composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120)

	@composition.pattern(channel=1, beats=2)
	def sweep (p: typing.Any) -> None:
		p.cc_ramp(74, 0, 48, beat_start=0, beat_end=2)

	mid = _render(composition, tmp_path, 1)
	(timeline,) = _absolute(mid)
	ticks = [tick for tick, message in timeline if message.type == "control_change"]

	steps = sorted(set(ticks))
	assert steps[0] == 0
	assert all(b - a == mid.ticks_per_beat // 24 for a, b in zip(steps, steps[1:]))


def test_coarse_export_keeps_short_retriggers_in_order (patch_midi: None, tmp_path: pathlib.Path) -> None:

	composition = subsequence.Composition(output_device="Dummy MIDI", export_ppqn=24)

	@composition.pattern(channel=1, beats=4)
	def line (p: typing.Any) -> None:

		for pulse in (0, 2, 4):
			p.note(60, beat=pulse / p.ppqn, duration=1 / p.ppqn)
		p.note(62, beat=6 / p.ppqn, duration=0.25)

	(timeline,) = _absolute(_render(composition, tmp_path, 1))
	assert [(tick, msg.type) for tick, msg in timeline if getattr(msg, "note", None) == 60] == [
		(0, "note_on"), (1, "note_off"), (1, "note_on"),
		(2, "note_off"), (2, "note_on"), (3, "note_off"),
	]
	assert [tick for tick, msg in timeline if getattr(msg, "note", None) == 62] == [0, 6]
