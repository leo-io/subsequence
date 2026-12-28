"""Tests for splitting rendered MIDI files into per-channel files."""

import pathlib
import typing

import mido

import subsequence
import subsequence.midi_utils


def _make_two_channel_composition () -> subsequence.Composition:

	"""Build a tiny deterministic composition with two active MIDI channels."""

	comp = subsequence.Composition(bpm=120, seed=1)

	@comp.pattern(channel=1, beats=4)
	def bass (p: typing.Any) -> None:

		p.program_change(33, beat=0.0)
		p.note(beat=0.0, pitch=40, velocity=95, duration=1.0)

	@comp.pattern(channel=10, beats=4)
	def drums (p: typing.Any) -> None:

		p.note(beat=0.0, pitch=36, velocity=100, duration=0.25)
		p.note(beat=2.0, pitch=38, velocity=90, duration=0.25)

	return comp


def test_render_writes_full_mix_and_separated_channels_by_default (tmp_path: pathlib.Path) -> None:

	"""Composition.render() writes full mix plus one file per active MIDI channel."""

	full_mix = tmp_path / "song.mid"
	_make_two_channel_composition().render(bars=1, filename=str(full_mix))

	ch01 = tmp_path / "song_ch01_bass.mid"
	ch10 = tmp_path / "song_ch10_drums.mid"
	assert full_mix.is_file()
	assert ch01.is_file()
	assert ch10.is_file()
	csv01 = tmp_path / "song_ch01_bass.csv"
	csv10 = tmp_path / "song_ch10_drums.csv"
	assert csv01.is_file()
	assert csv10.is_file()
	assert csv01.read_text(encoding="utf-8").splitlines() == [
		"# track: bass | bpm: 120 | time_sig: 4/4",
		"bar,beat,note,dur,vel",
		"1,1.00,E2,1.00,95",
	]
	assert csv10.read_text(encoding="utf-8").splitlines() == [
		"# track: drums | bpm: 120 | time_sig: 4/4",
		"bar,beat,note,dur,vel",
		"1,1.00,C2,0.25,100",
		"1,3.00,D2,0.25,90",
	]

	mid01 = mido.MidiFile(str(ch01))
	ch01_channels = {m.channel for t in mid01.tracks for m in t if hasattr(m, "channel")}
	assert ch01_channels == {0}
	assert any(m.type == "program_change" and m.program == 33 for t in mid01.tracks for m in t)
	assert any(m.type == "set_tempo" for t in mid01.tracks for m in t)

	mid10 = mido.MidiFile(str(ch10))
	ch10_channels = {m.channel for t in mid10.tracks for m in t if hasattr(m, "channel")}
	assert ch10_channels == {9}
	assert any(m.type == "set_tempo" for t in mid10.tracks for m in t)


def test_render_split_channels_false_writes_only_full_mix (tmp_path: pathlib.Path) -> None:

	"""Passing split_channels=False skips per-channel MIDI output."""

	full_mix = tmp_path / "only.mid"
	_make_two_channel_composition().render(bars=1, filename=str(full_mix), split_channels=False)

	assert full_mix.is_file()
	assert not (tmp_path / "only_ch01_bass.mid").exists()
	assert not (tmp_path / "only_ch10_drums.mid").exists()


def test_split_midi_by_channel_preserves_timing (tmp_path: pathlib.Path) -> None:

	"""Delta times are recomputed against absolute ticks so notes stay in time."""

	src = tmp_path / "mix.mid"
	mid = mido.MidiFile(type=1, ticks_per_beat=480)
	track = mido.MidiTrack()
	track.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
	track.append(mido.Message("note_on", channel=0, note=60, velocity=90, time=0))
	track.append(mido.Message("note_off", channel=0, note=60, velocity=0, time=240))
	track.append(mido.Message("note_on", channel=1, note=64, velocity=90, time=240))
	track.append(mido.Message("note_off", channel=1, note=64, velocity=0, time=240))
	mid.tracks.append(track)
	mid.save(str(src))

	out_dir = tmp_path / "stems"
	written = subsequence.midi_utils.split_midi_by_channel(str(src), output_dir=str(out_dir))
	assert written == [str(out_dir / "mix_ch01.mid"), str(out_dir / "mix_ch02.mid")]

	ch02 = mido.MidiFile(written[1])
	abs_tick = 0
	note_on_ticks = []
	for msg in ch02.tracks[0]:
		abs_tick += msg.time
		if msg.type == "note_on" and msg.velocity > 0:
			note_on_ticks.append(abs_tick)
	assert note_on_ticks == [480]
