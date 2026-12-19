"""The clock wakes for what is due, not for every pulse, so a finer resolution costs no more to play.

At 24 PPQN the loop stepped one pulse at a time: 24 wakes a beat, each one
checking every queue.  Stepping 960 pulses a beat that way would be 40 times
the work, and a render 40 times the iterations, for a piece that sends exactly
the same messages.  The loop now jumps straight to the next pulse where
something is due: a queued event, a pattern's rebuild, a bar or beat line, a
MIDI clock tick it sends, or a step of a tempo ramp.  In real time it still
wakes at least ``wake_ppqn`` times a beat (24 by default), so the piece's
counters and the display keep moving when nothing plays.

These pin the cost (wakes and render points), the things that must still
happen on every pulse they always did (24 clock ticks a beat, one tempo step
per control step) and the cases where something new must be heard sooner than
the next planned wake (an event inserted earlier, a pause, a resume).
"""

import asyncio
import os
import pathlib
import sys
import time
import typing

import mido
import pytest

import conftest

import subsequence
import subsequence.pattern
import subsequence.sequencer

sys.path.insert(0, os.path.dirname(__file__))

import resolution_piece  # noqa: E402


def _render_points (ppqn: int, tmp_path: pathlib.Path) -> typing.Tuple[int, int]:

	"""Render the shared piece for 8 bars and return (points played, pulses passed)."""

	composition = resolution_piece.build(ppqn=ppqn)
	composition.render(bars=8, filename=str(tmp_path / f"points{ppqn}.mid"))

	return composition._sequencer._points_played, composition._sequencer.pulse_count


def test_a_render_at_960_plays_hardly_more_points_than_at_24 (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""40 times the pulses, under twice the work: points grow with what is placed, not with the resolution.

	At 24 PPQN several events share each pulse; at 960 some of them separate,
	so the points grow a little, and stop growing once nothing shares a pulse.
	"""

	legacy_points, legacy_pulses = _render_points(24, tmp_path)
	fine_points, fine_pulses = _render_points(960, tmp_path)
	finer_points, _ = _render_points(1920, tmp_path)

	assert fine_pulses == 40 * legacy_pulses
	assert fine_points < 2 * legacy_points, (legacy_points, fine_points)
	assert finer_points < 1.05 * fine_points, (fine_points, finer_points)


@pytest.mark.parametrize("ppqn", [24, 96, 960, 1920])
@pytest.mark.asyncio
async def test_clock_output_sends_24_ticks_a_beat_at_every_resolution (patch_midi: None, ppqn: int) -> None:

	"""MIDI clock is 24 to the quarter note whatever the sequencer counts in, so a slave keeps its tempo."""

	sequencer = subsequence.sequencer.Sequencer(output_device_name="Dummy MIDI", initial_bpm=120, clock_output=True, ppqn=ppqn)
	spy = conftest.SpyMidiOut()
	sequencer.midi_out = spy
	sequencer.render_mode = True
	sequencer.render_bars = 2

	pattern = subsequence.pattern.Pattern(channel=0, length=4, device=0, pulses_per_beat=ppqn)
	pattern.add_note(position=ppqn // 7, pitch=60, velocity=100, duration=ppqn // 5)
	await sequencer.schedule_pattern(pattern, start_pulse=0)

	await sequencer.start()
	assert sequencer.task is not None
	await sequencer.task
	await sequencer.stop()

	types = [message.type for message in spy.sent]

	assert types.count("clock") == 2 * 4 * 24
	assert types.count("note_on") == 1		# a bare Pattern plays its notes once, as it always has


def test_a_tempo_ramp_writes_as_many_steps_at_960_as_at_24 (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""A ramp steps on the control grid, so a recording holds the same set_tempo events, at the same beats."""

	def tempi (ppqn: int) -> typing.List[typing.Tuple[float, int]]:

		composition = subsequence.Composition(output_device="Dummy MIDI", bpm=100, ppqn=ppqn)

		@composition.pattern(channel=1, beats=4)
		def part (p: typing.Any) -> None:
			p.note(60, beat=0)

		composition.target_bpm(140, bars=2)
		path = str(tmp_path / f"ramp{ppqn}.mid")
		composition.render(bars=3, filename=path)

		mid = mido.MidiFile(path)
		now = 0
		found = []
		for message in mid.tracks[0]:
			now += message.time
			if message.type == "set_tempo":
				found.append((now / mid.ticks_per_beat, message.tempo))
		return found

	legacy = tempi(24)
	fine = tempi(960)

	assert len(legacy) > 100
	assert len(fine) == len(legacy)
	assert [beat for beat, _ in fine] == pytest.approx([beat for beat, _ in legacy])
	assert [tempo for _, tempo in fine] == [tempo for _, tempo in legacy]


def _idle (ppqn: int, bpm: float, **kwargs: typing.Any) -> subsequence.sequencer.Sequencer:

	"""A sequencer that keeps its clock running with nothing scheduled (``_jitter_log`` skips the end-of-piece check)."""

	sequencer = subsequence.sequencer.Sequencer(output_device_name="Dummy MIDI", initial_bpm=bpm, ppqn=ppqn, **kwargs)
	sequencer._jitter_log = []

	return sequencer


@pytest.mark.parametrize("ppqn", [24, 960])
@pytest.mark.asyncio
async def test_an_idle_clock_wakes_about_24_times_a_beat_at_any_resolution (patch_midi: None, ppqn: int) -> None:

	"""With nothing due the loop wakes on the wake grid, so 960 PPQN does not mean 960 wakes a beat."""

	bpm = 300.0
	sequencer = _idle(ppqn, bpm)
	await sequencer.start()

	try:
		began = time.perf_counter()
		await asyncio.sleep(0.4)
		elapsed = time.perf_counter() - began
	finally:
		await sequencer.stop()

	assert sequencer._jitter_log is not None
	beats = elapsed * bpm / 60.0
	wakes_per_beat = len(sequencer._jitter_log) / beats

	# A bar line is its own point; anything above ~26 a beat would be pulses.
	assert 12 < wakes_per_beat < 30, wakes_per_beat


@pytest.mark.asyncio
async def test_an_event_inserted_before_the_next_wake_is_sent_on_time (patch_midi: None) -> None:

	"""At 20 BPM a wake is 125 ms away; a note pushed for 10 ms from now goes out without waiting for it."""

	sequencer = _idle(960, 20.0)
	sent: typing.List[float] = []

	class Stamping (conftest.SpyMidiOut):

		def send (self, message: mido.Message) -> None:
			if message.type == "note_on":
				sent.append(time.perf_counter())
			super().send(message)

	sequencer.midi_out = Stamping()
	await sequencer.start()

	try:
		await asyncio.sleep(0.05)

		# 10 ms at 20 BPM and 960 PPQN is 3.2 pulses, so 4 pulses ahead.
		pushed_at = time.perf_counter()
		at = sequencer.pulse_count + 4
		sequencer._push_event(subsequence.sequencer.MidiEvent(pulse=at, message_type="note_on", channel=0, note=60, velocity=100))

		await asyncio.sleep(0.2)
	finally:
		await sequencer.stop()

	assert sent, "the note was never sent"
	assert sent[0] - pushed_at < 0.06, f"the note waited {1000 * (sent[0] - pushed_at):.0f} ms for the clock's next wake"


@pytest.mark.asyncio
async def test_a_paused_clock_at_960_holds_and_resumes_without_a_burst (patch_midi: None) -> None:

	"""Pause wakes the loop at once, holds the pulse, and the resume does not deliver the held span."""

	sequencer = _idle(960, 600.0)
	await sequencer.start()

	try:
		await asyncio.sleep(0.05)
		sequencer.pause()
		await asyncio.sleep(0.03)
		held = sequencer.pulse_count

		await asyncio.sleep(0.2)
		assert sequencer.pulse_count == held

		sequencer.resume()
		await asyncio.sleep(0.03)
		advanced_beats = (sequencer.pulse_count - held) / 960
	finally:
		await sequencer.stop()

	# 30 ms at 600 BPM is 0.3 beats; the held 0.2 s would be 2 beats more.
	assert advanced_beats < 0.9, advanced_beats


@pytest.mark.asyncio
async def test_stop_ends_a_long_wait_at_once (patch_midi: None) -> None:

	"""At 10 BPM the loop sleeps 250 ms between wakes; stop() does not wait it out."""

	sequencer = _idle(960, 10.0)
	await sequencer.start()
	await asyncio.sleep(0.05)

	began = time.perf_counter()
	await sequencer.stop()

	assert time.perf_counter() - began < 0.15


@pytest.mark.parametrize("ppqn", [96, 960])
def test_jumping_to_each_due_pulse_records_what_visiting_every_pulse_does (patch_midi: None, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, ppqn: int) -> None:

	"""The same piece rendered both ways records the same events, at the same pulses, in the same order.

	Visiting every pulse is how the clock worked before; a render that jumps
	must neither skip an event nor send one twice or out of order.
	"""

	def recording (every_pulse: bool) -> typing.List[typing.Tuple[float, str, int]]:

		composition = resolution_piece.build(ppqn=ppqn, record=True)

		if every_pulse:
			sequencer = composition._sequencer
			monkeypatch.setattr(sequencer, "_next_due_pulse", lambda pulses_per_bar, cap: sequencer.pulse_count)

		composition.render(bars=2, filename=str(tmp_path / f"walk{every_pulse}.mid"))

		if every_pulse:
			assert composition._sequencer._points_played == composition._sequencer.pulse_count

		return resolution_piece.recorded(composition)

	jumped = recording(False)

	assert jumped == recording(True)


@pytest.mark.asyncio
async def test_tempo_change_while_paused_keeps_the_next_deadline (patch_midi: None) -> None:

	sequencer = _idle(960, 120)
	sequencer.running = True
	sequencer.pulse_count = 481
	sequencer._anchor_time = time.perf_counter() - 0.25
	deadline = sequencer._pulse_time(481)

	def change_tempo () -> None:

		sequencer.set_bpm(125)
		sequencer.resume()

	sequencer.pause()
	asyncio.get_running_loop().call_soon(change_tempo)
	await asyncio.wait_for(sequencer._hold_while_paused(), timeout=1)
	assert sequencer.current_bpm == 125
	assert sequencer._pulse_time(481) - deadline == pytest.approx(sequencer._paused_seconds, abs=1e-6)


@pytest.mark.parametrize("kind", ["sequence", "repeating", "rebuild"])
@pytest.mark.asyncio
async def test_new_work_wakes_a_clock_waiting_past_it (patch_midi: None, kind: str) -> None:

	sequencer = _idle(960, 120, wake_ppqn=2)
	wait = asyncio.create_task(sequencer._sleep_until(time.perf_counter() + 5, 480))
	await asyncio.sleep(0)

	if kind == "sequence":
		await sequencer.schedule_callback_sequence(lambda pulse: None, 96, 0)
	elif kind == "repeating":
		await sequencer.schedule_callback_repeating(lambda pulse: None, 1, 96, 0)
	else:
		pattern = subsequence.pattern.Pattern(channel=0, length=0.1, reschedule_lookahead=0)
		await sequencer.schedule_pattern_repeating(pattern, 0)

	assert await asyncio.wait_for(wait, timeout=1)
	assert sequencer._next_due_pulse(3840, 480) == 0  # opening beat
	sequencer.pulse_count = 1
	assert sequencer._next_due_pulse(3840, 480) == 96
