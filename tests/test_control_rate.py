"""Automation is sent on its own grid, so a finer resolution does not flood a synth with controller messages.

A ramp's ``resolution`` used to count pulses, one pulse being a twenty-fourth
of a beat.  At 960 PPQN the same count of pulses would send 40 times the
messages for the same sweep.  ``resolution`` now counts control steps,
``ppqn / control_ppqn`` pulses each (a twenty-fourth of a beat by default), so
a ramp, a glide and a tempo ramp send as many messages at 960 PPQN as they did
at 24, at the same beats.  ``control_ppqn`` sets the grid for a piece that
wants denser automation.
"""

import pathlib
import typing

import mido
import pytest

import subsequence


def _controllers (tmp_path: pathlib.Path, bars: int = 1, **kwargs: typing.Any) -> typing.Tuple[typing.List[typing.Tuple[float, str, int]], int]:

	"""Render a controller sweep and a pitch bend ramp; return (beat, kind, value) of each, and the file's ticks a beat."""

	composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, **kwargs)

	@composition.pattern(channel=1, beats=4)
	def sweep (p: typing.Any) -> None:
		p.note(48, beat=0, duration=4)
		p.cc_ramp(74, 0, 127, beat_start=0, beat_end=4, shape="ease_in")
		p.pitch_bend_ramp(-0.5, 0.5, beat_start=1, beat_end=3)

	path = str(tmp_path / "control.mid")
	composition.render(bars=bars, filename=path)

	mid = mido.MidiFile(path)
	now = 0
	found = []

	for message in mid.tracks[0]:
		now += message.time
		if message.type == "control_change":
			found.append((now / mid.ticks_per_beat, "cc", message.value))
		elif message.type == "pitchwheel":
			found.append((now / mid.ticks_per_beat, "bend", message.pitch))

	return found, mid.ticks_per_beat


@pytest.mark.parametrize("ppqn", [96, 480, 960, 1920])
def test_a_ramp_sends_what_it_sent_at_24_ppqn (patch_midi: None, tmp_path: pathlib.Path, ppqn: int) -> None:

	"""Same messages, same values, same beats: the control grid is a twenty-fourth of a beat at any resolution."""

	legacy, _ = _controllers(tmp_path, ppqn=24)
	fine, _ = _controllers(tmp_path, ppqn=ppqn)

	assert len(legacy) > 100
	assert [(kind, value) for _, kind, value in fine] == [(kind, value) for _, kind, value in legacy]
	assert [beat for beat, _, _ in fine] == pytest.approx([beat for beat, _, _ in legacy])


def test_a_finer_control_grid_sends_more_steps (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""``control_ppqn=96`` sends a sweep in four times the steps, each a 96th of a beat apart."""

	default, _ = _controllers(tmp_path, ppqn=960)
	dense, ticks_per_beat = _controllers(tmp_path, ppqn=960, control_ppqn=96)

	sweep = lambda found: [beat for beat, kind, _ in found if kind == "cc"]  # noqa: E731

	assert len(sweep(dense)) == pytest.approx(4 * len(sweep(default)), abs=4)
	assert min(b - a for a, b in zip(sweep(dense), sweep(dense)[1:])) == pytest.approx(1 / 96)


def test_ramp_resolution_counts_control_steps (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""``resolution=4`` sends one message every four control steps, a sixth of a beat apart at any ppqn."""

	def steps (ppqn: int) -> typing.List[float]:

		composition = subsequence.Composition(output_device="Dummy MIDI", bpm=120, ppqn=ppqn)

		@composition.pattern(channel=1, beats=4)
		def sweep (p: typing.Any) -> None:
			p.cc_ramp(1, 0, 100, beat_start=0, beat_end=2, resolution=4)

		path = str(tmp_path / f"steps{ppqn}.mid")
		composition.render(bars=1, filename=path)
		mid = mido.MidiFile(path)
		now = 0
		beats = []
		for message in mid.tracks[0]:
			now += message.time
			if message.type == "control_change":
				beats.append(now / mid.ticks_per_beat)
		return beats

	assert steps(960) == pytest.approx(steps(24))
	assert steps(960)[1] == pytest.approx(4 / 24)


@pytest.mark.parametrize("arguments, complaint", [
	({"ppqn": 960, "control_ppqn": 25}, "control_ppqn"),
	({"ppqn": 96, "control_ppqn": 192}, "control_ppqn"),
	({"ppqn": 960, "wake_ppqn": 7}, "wake_ppqn"),
	({"ppqn": 1000}, "ppqn"),
	({"ppqn": 0}, "ppqn"),
	({"ppqn": 960, "export_ppqn": 0}, "export_ppqn"),
])
def test_a_rate_that_does_not_fit_is_refused (patch_midi: None, arguments: typing.Dict[str, int], complaint: str) -> None:

	"""Each rate is checked when the piece is made, not when it first plays."""

	with pytest.raises(ValueError, match=complaint):
		subsequence.Composition(output_device="Dummy MIDI", bpm=120, **arguments)
