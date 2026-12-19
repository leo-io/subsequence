"""The timebase converts between beats, bars, seconds, MIDI ticks and pulses at any resolution.

Subsequence ran on a fixed 24 pulses to the beat; a composition now chooses
its own (``ppqn=``, 960 by default).  These pin the conversions every part of
the engine goes through: that a round trip comes back where it started, that
a triplet lands on its pulse wherever a pulse can hold it, that nothing drifts
over a long piece, and that a MIDI file written at any tick rate keeps every
event where it was.
"""

import fractions
import typing

import pytest

import subsequence.timebase


RESOLUTIONS = subsequence.timebase.SUPPORTED_PPQN


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_a_whole_number_of_pulses_comes_back_from_beats_unchanged (ppqn: int) -> None:

	"""pulse → beats → pulse is the identity for every pulse of a long piece."""

	timebase = subsequence.timebase.Timebase(ppqn)

	for pulse in range(0, ppqn * 64, max(1, ppqn // 7)):
		assert timebase.beats_to_pulses(timebase.pulses_to_beats(pulse)) == pulse


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
@pytest.mark.parametrize("division", [2, 3, 4, 6, 8, 12, 16, 24])
def test_a_subdivision_the_resolution_holds_lands_exactly (ppqn: int, division: int) -> None:

	"""Every step of a beat split *division* ways is a whole pulse wherever *ppqn* divides by it."""

	timebase = subsequence.timebase.Timebase(ppqn)

	if ppqn % division != 0:
		pytest.skip(f"{ppqn} PPQN cannot hold a 1/{division} beat")

	step = 1.0 / division

	for i in range(division * 33):
		assert timebase.beats_to_pulses(i * step) == i * ppqn // division


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_a_fractional_beat_truncates_toward_zero (ppqn: int) -> None:

	"""A position between pulses keeps the pulse at or before it, negative ones toward zero."""

	timebase = subsequence.timebase.Timebase(ppqn)
	beat = 1.0 + 0.4 / ppqn

	assert timebase.beats_to_pulses(beat) == ppqn
	assert timebase.beats_to_pulses(-beat) == -ppqn


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_a_duration_is_never_shorter_than_a_pulse (ppqn: int) -> None:

	"""A length below one pulse still sounds for one."""

	timebase = subsequence.timebase.Timebase(ppqn)

	assert timebase.duration_to_pulses(0.0) == 1
	assert timebase.duration_to_pulses(0.1 / ppqn) == 1
	assert timebase.duration_to_pulses(1.0) == ppqn


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_a_long_piece_does_not_drift (ppqn: int) -> None:

	"""Ten thousand triplet eighths later the position is still exactly where arithmetic puts it."""

	timebase = subsequence.timebase.Timebase(ppqn)
	step = 1.0 / 3.0
	position = 0.0

	for _ in range(10_000):
		position += step

	assert timebase.beats_to_pulses(position) == 10_000 * ppqn // 3


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
@pytest.mark.parametrize("time_signature,beats", [((4, 4), 4), ((3, 4), 3), ((6, 8), 3), ((7, 8), 3.5), ((5, 16), 1.25), ((9, 32), 1.125)])
def test_a_bar_is_a_whole_number_of_pulses_in_any_metre (ppqn: int, time_signature: typing.Tuple[int, int], beats: float) -> None:

	"""Every metre's bar and unit are whole pulses at every supported resolution."""

	timebase = subsequence.timebase.Timebase(ppqn)

	assert timebase.pulses_per_bar(time_signature) == fractions.Fraction(beats) * ppqn
	assert timebase.bars_to_pulses(3, time_signature) == 3 * timebase.pulses_per_bar(time_signature)
	assert timebase.pulses_per_unit(time_signature) * time_signature[1] == 4 * ppqn


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
@pytest.mark.parametrize("bpm", [60.0, 120.0, 137.5])
def test_seconds_and_pulses_convert_both_ways (ppqn: int, bpm: float) -> None:

	"""A beat lasts 60 / bpm seconds at every resolution."""

	timebase = subsequence.timebase.Timebase(ppqn)

	assert timebase.pulses_to_seconds(ppqn, bpm) == pytest.approx(60.0 / bpm)
	assert timebase.seconds_to_pulses(60.0 / bpm, bpm) == pytest.approx(ppqn)


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_one_midi_clock_tick_is_a_whole_number_of_pulses (ppqn: int) -> None:

	"""MIDI clock stays at 24 to the beat: at 960 PPQN a tick is 40 pulses."""

	timebase = subsequence.timebase.Timebase(ppqn)

	assert timebase.clock_divisor * subsequence.timebase.MIDI_CLOCK_PPQN == ppqn
	assert timebase.clock_ticks_to_pulse(24) == ppqn


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
@pytest.mark.parametrize("ticks_per_beat", [24, 96, 480, 960, 1920, 3840])
def test_an_export_at_any_tick_rate_puts_each_pulse_on_its_nearest_tick (ppqn: int, ticks_per_beat: int) -> None:

	"""Absolute pulses convert to absolute ticks, exactly when the tick rate is finer, else to the nearest."""

	timebase = subsequence.timebase.Timebase(ppqn)

	for pulse in range(0, ppqn * 8, max(1, ppqn // 11)):

		ticks = timebase.to_ticks(pulse, ticks_per_beat)
		exact = fractions.Fraction(pulse * ticks_per_beat, ppqn)

		assert abs(ticks - exact) <= fractions.Fraction(1, 2)

		if ticks_per_beat % ppqn == 0:
			assert ticks == exact
			assert timebase.from_ticks(ticks, ticks_per_beat) == pulse


def test_a_half_tick_rounds_up () -> None:

	"""One pulse at 48 PPQN is half a tick at 24 ticks a beat, and rounds up to a whole one."""

	timebase = subsequence.timebase.Timebase(48)

	assert timebase.to_ticks(1, 24) == 1
	assert timebase.to_ticks(3, 24) == 2
	assert timebase.to_ticks(1.0, 24) == 1


@pytest.mark.parametrize("source,target", [(24, 960), (960, 24), (480, 1920), (96, 96)])
def test_a_count_rescales_to_its_nearest_pulse (source: int, target: int) -> None:

	"""A pulse count moved between resolutions stays at the same musical time, to the nearest pulse."""

	timebase = subsequence.timebase.Timebase(target)

	assert timebase.rescale(source, source) == target
	assert timebase.rescale(3 * source // 2, source) == 3 * target // 2


def test_a_feel_offset_rounds_to_the_nearest_pulse () -> None:

	"""Swing, groove and randomise round the moved position, as they always have."""

	timebase = subsequence.timebase.Timebase(960)

	assert timebase.round_offset(10.4) == 10
	assert timebase.round_offset(10.6) == 11
	assert timebase.round_offset(10.5) == 10


@pytest.mark.parametrize("bad", [0, 12, 25, 100, -24, 24.0, True, "960", None, 48_000])
def test_a_resolution_that_cannot_hold_a_clock_tick_is_refused (bad: typing.Any) -> None:

	"""Only a positive multiple of 24 that a MIDI file can state is a resolution."""

	with pytest.raises(ValueError):
		subsequence.timebase.check_ppqn(bad)


@pytest.mark.parametrize("ppqn", RESOLUTIONS)
def test_every_supported_resolution_is_accepted (ppqn: int) -> None:

	"""The resolutions the engine is tested at all pass the check."""

	assert subsequence.timebase.check_ppqn(ppqn) == ppqn


def test_a_grid_rate_must_divide_the_resolution () -> None:

	"""control_ppqn and wake_ppqn lay a grid on the pulses, so each step is whole."""

	assert subsequence.timebase.check_divisor_rate(24, 960, "control_ppqn") == 24
	assert subsequence.timebase.Timebase(960).pulses_per_step(96) == 10

	with pytest.raises(ValueError, match="divide"):
		subsequence.timebase.check_divisor_rate(7, 960, "control_ppqn")

	with pytest.raises(ValueError):
		subsequence.timebase.check_divisor_rate(0, 960, "wake_ppqn")


def test_the_export_rate_defaults_to_960_or_finer () -> None:

	"""None never exports coarser than the piece was played."""

	assert subsequence.timebase.check_export_ppqn(None, 24) == 960
	assert subsequence.timebase.check_export_ppqn(None, 960) == 960
	assert subsequence.timebase.check_export_ppqn(None, 1920) == 1920
	assert subsequence.timebase.check_export_ppqn(480, 960) == 480

	with pytest.raises(ValueError):
		subsequence.timebase.check_export_ppqn(0, 960)


def test_a_timebase_cannot_be_changed_once_made () -> None:

	"""A running clock never sees its resolution change under it."""

	timebase = subsequence.timebase.Timebase(960)

	with pytest.raises(Exception):
		timebase.ppqn = 24  # type: ignore[misc]
