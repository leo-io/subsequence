"""Following MIDI clock at 960 PPQN spaces the pulses between ticks instead of bursting them.

MIDI clock is 24 ticks to the quarter note.  At 24 PPQN each tick was one
pulse; at 960 it is 40, and a note placed between two ticks must sound between
them, at its share of the gap the master is keeping, not all at once when the
next tick arrives.  Nothing may run ahead of the master: with the ticks
stopped, the piece holds at the last tick's span.  The tempo is estimated from
the ticks, 24 to a beat, whatever the internal resolution.
"""

import asyncio
import time
import typing

import mido
import pytest

import conftest

import subsequence.pattern
import subsequence.sequencer


TICK_SECONDS = 0.02		# 125 BPM


def _follower (ppqn: int) -> subsequence.sequencer.Sequencer:

	return subsequence.sequencer.Sequencer(
		output_device_name = "Dummy MIDI",
		initial_bpm = 120,
		input_device_name = "Dummy MIDI",
		clock_follow = True,
		ppqn = ppqn,
	)


class _Stamping (conftest.SpyMidiOut):

	"""Records when each note-on went out."""

	def __init__ (self) -> None:

		super().__init__()
		self.onsets: typing.List[typing.Tuple[int, float]] = []

	def send (self, message: mido.Message) -> None:

		if message.type == "note_on" and message.velocity > 0:
			self.onsets.append((message.note, time.perf_counter()))
		super().send(message)


def _put (sequencer: subsequence.sequencer.Sequencer, kind: str) -> float:

	assert sequencer._midi_input_queue is not None
	now = time.perf_counter()
	sequencer._midi_input_queue.put_nowait((0, mido.Message(kind), now))

	return now


async def _ticks (sequencer: subsequence.sequencer.Sequencer, count: int) -> typing.List[float]:

	"""Send *count* ticks a steady TICK_SECONDS apart and return when each went in."""

	sent = []
	start = time.perf_counter()

	for index in range(count):
		delay = start + index * TICK_SECONDS - time.perf_counter()
		if delay > 0:
			await asyncio.sleep(delay)
		sent.append(_put(sequencer, "clock"))

	return sent


@pytest.mark.asyncio
async def test_a_note_between_two_ticks_sounds_between_them (patch_midi: None) -> None:

	"""A note half a tick after beat 1 goes out about half a tick after the tick that starts beat 1."""

	sequencer = _follower(960)
	spy = _Stamping()
	sequencer.midi_out = spy

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=960)
	pattern.add_note(position=960, pitch=60, velocity=100, duration=10)		# on the tick
	pattern.add_note(position=980, pitch=62, velocity=100, duration=10)		# half a tick later
	await sequencer.schedule_pattern(pattern, start_pulse=0)

	await sequencer.start()

	try:
		_put(sequencer, "start")
		sent = await _ticks(sequencer, 30)
		await asyncio.sleep(TICK_SECONDS)
	finally:
		await sequencer.stop()

	onsets = dict(spy.onsets)

	assert set(onsets) == {60, 62}, spy.onsets

	beat_one = sent[24]
	gap = onsets[62] - onsets[60]

	assert onsets[60] - beat_one < TICK_SECONDS / 4
	assert TICK_SECONDS / 4 < gap < 3 * TICK_SECONDS / 4, f"the note half a tick on came {1000 * gap:.1f} ms after the tick"


@pytest.mark.asyncio
async def test_without_ticks_the_piece_holds_at_the_last_ticks_span (patch_midi: None) -> None:

	"""When the master stops ticking, nothing past the next tick's pulse plays, however long it waits."""

	sequencer = _follower(960)
	await sequencer.start()

	try:
		_put(sequencer, "start")
		await _ticks(sequencer, 10)
		await asyncio.sleep(0.3)
		held = sequencer.pulse_count
	finally:
		await sequencer.stop()

	# Ticks 0 to 9 played pulses 0 to 360; tick 10 (pulse 400) never came.
	assert 360 < held <= 400, held


@pytest.mark.parametrize("ppqn", [24, 960])
@pytest.mark.asyncio
async def test_the_tempo_is_estimated_from_24_ticks_a_beat (patch_midi: None, ppqn: int) -> None:

	"""Ticks 20 ms apart are 125 BPM at any internal resolution."""

	sequencer = _follower(ppqn)
	await sequencer.start()

	try:
		_put(sequencer, "start")
		await _ticks(sequencer, 40)
		await asyncio.sleep(TICK_SECONDS)
	finally:
		await sequencer.stop()

	assert sequencer.current_bpm == pytest.approx(125.0, rel=0.08)


@pytest.mark.parametrize("ppqn", [24, 96, 960])
@pytest.mark.asyncio
async def test_each_tick_carries_the_piece_a_twenty_fourth_of_a_beat (patch_midi: None, ppqn: int) -> None:

	"""24 ticks is one beat at any resolution: the piece is on beat 1's pulse after the 25th tick, not 40 beats on."""

	sequencer = _follower(ppqn)
	await sequencer.start()

	try:
		_put(sequencer, "start")
		await _ticks(sequencer, 25)
		await asyncio.sleep(TICK_SECONDS / 2)
		position = sequencer.pulse_count
	finally:
		await sequencer.stop()

	# The 25th tick plays pulse ppqn (beat 1); its span runs to the 26th's pulse.
	assert ppqn < position <= ppqn + ppqn // 24, position


@pytest.mark.asyncio
async def test_stop_and_continue_hold_and_resume_at_960 (patch_midi: None) -> None:

	"""Stop holds the position; Continue carries on from it at the next tick."""

	sequencer = _follower(960)
	await sequencer.start()

	try:
		_put(sequencer, "start")
		await _ticks(sequencer, 12)
		await asyncio.sleep(TICK_SECONDS)

		_put(sequencer, "stop")
		await asyncio.sleep(0.05)
		held = sequencer.pulse_count

		await _ticks(sequencer, 5)
		await asyncio.sleep(0.05)
		assert sequencer.pulse_count == held, "ticks moved a stopped transport"

		_put(sequencer, "continue")
		await _ticks(sequencer, 6)
		await asyncio.sleep(TICK_SECONDS / 2)
		resumed = sequencer.pulse_count
	finally:
		await sequencer.stop()

	assert held <= 12 * 40
	assert held < resumed <= held + 7 * 40, (held, resumed)


@pytest.mark.asyncio
async def test_recorded_tempo_lands_on_the_measured_tick (patch_midi: None) -> None:

	sequencer = _follower(960)
	sequencer.recording = True
	sequencer.running = True
	sequencer._midi_input_queue = asyncio.Queue()
	for index in range(24):
		sequencer._midi_input_queue.put_nowait((0, mido.Message("clock"), index * TICK_SECONDS))

	def finish (pulse: int) -> None:

		sequencer.running = False

	await sequencer.schedule_callback_sequence(finish, 23 * 40, 0)
	await asyncio.wait_for(sequencer._run_loop_external_clock(3840), timeout=1)
	assert sequencer.current_bpm == 125
	assert sequencer.recorded_events[-1][0] == 23 * 40
