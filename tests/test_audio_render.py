"""Tests for offline MIDI-to-audio rendering via FluidSynth."""

import pathlib
import shutil
import subprocess
import typing
import wave

import pytest

import subsequence
import subsequence.audio_render


def _system_soundfont_available () -> bool:

	"""Return True when both fluidsynth and a default SoundFont are present."""

	if shutil.which("fluidsynth") is None:
		return False
	try:
		subsequence.audio_render.find_soundfont(None)
		return True
	except FileNotFoundError:
		return False


def _make_simple_composition () -> subsequence.Composition:

	"""Build a tiny deterministic composition that emits notes."""

	comp = subsequence.Composition(bpm=120, seed=1)

	@comp.pattern(channel=1, beats=4)
	def melody (p: typing.Any) -> None:

		p.note(beat=0.0, pitch=60, velocity=90, duration=0.5)
		p.note(beat=1.0, pitch=64, velocity=90, duration=0.5)

	return comp


def test_find_fluidsynth_missing (monkeypatch: pytest.MonkeyPatch) -> None:

	"""Raise FileNotFoundError when fluidsynth is not on PATH."""

	monkeypatch.setattr(shutil, "which", lambda name: None)

	with pytest.raises(FileNotFoundError, match="fluidsynth"):
		subsequence.audio_render.find_fluidsynth()


def test_find_soundfont_explicit_missing (tmp_path: pathlib.Path) -> None:

	"""Raise FileNotFoundError when an explicit SoundFont path does not exist."""

	missing = str(tmp_path / "does_not_exist.sf2")

	with pytest.raises(FileNotFoundError, match="SoundFont"):
		subsequence.audio_render.find_soundfont(missing)


def test_find_soundfont_explicit_exists (tmp_path: pathlib.Path) -> None:

	"""Return the resolved path for an existing explicit SoundFont file."""

	sf2 = tmp_path / "test.sf2"
	sf2.write_bytes(b"RIFF")

	assert subsequence.audio_render.find_soundfont(str(sf2)) == str(sf2)


def test_find_soundfont_default_missing (monkeypatch: pytest.MonkeyPatch) -> None:

	"""Raise FileNotFoundError when no default SoundFont exists."""

	monkeypatch.setattr(subsequence.audio_render, "DEFAULT_SOUNDFONT_PATHS", ("/nonexistent/a.sf2",))

	with pytest.raises(FileNotFoundError, match="No SoundFont"):
		subsequence.audio_render.find_soundfont(None)


@pytest.mark.parametrize("sample_rate", [0, -44100, True, False, 44100.5])
def test_validate_rejects_bad_sample_rate (sample_rate: typing.Any) -> None:

	"""Reject non-positive, boolean, or non-integer sample rates."""

	with pytest.raises(ValueError, match="sample_rate"):
		subsequence.audio_render.validate_render_audio_options(sample_rate=sample_rate)


@pytest.mark.parametrize("gain", [0.0, -0.5, 10.0, 12.0, float("nan"), True, "0.5"])
def test_validate_rejects_bad_gain (gain: typing.Any) -> None:

	"""Reject gain values outside (0, 10) or of invalid types."""

	with pytest.raises(ValueError, match="gain"):
		subsequence.audio_render.validate_render_audio_options(gain=gain)


def test_render_midi_to_audio_builds_command (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""Invoke fluidsynth with offline flags, sample rate, gain, soundfont, and MIDI."""

	sf2 = tmp_path / "font.sf2"
	sf2.write_bytes(b"RIFF")
	midi = tmp_path / "in.mid"
	midi.write_bytes(b"MThd")
	out = tmp_path / "nested" / "out.wav"

	captured: typing.Dict[str, typing.Any] = {}

	def fake_run (
		cmd: typing.List[str],
		capture_output: bool = False,
		text: bool = False,
		check: bool = False,
	) -> subprocess.CompletedProcess[str]:

		captured["cmd"] = cmd
		return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

	monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/fluidsynth")
	monkeypatch.setattr(subprocess, "run", fake_run)

	subsequence.audio_render.render_midi_to_audio(
		midi_filename=str(midi),
		output_filename=str(out),
		soundfont=str(sf2),
		sample_rate=48000,
		gain=0.8,
	)

	assert captured["cmd"] == [
		"/usr/bin/fluidsynth",
		"-n",
		"-i",
		"-T", "auto",
		"-F", str(out),
		"-r", "48000",
		"-g", "0.8",
		str(sf2),
		str(midi),
	]
	assert out.parent.is_dir()


def test_render_midi_to_audio_raises_on_nonzero_exit (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""Surface FluidSynth's stderr when it exits with a non-zero status."""

	sf2 = tmp_path / "font.sf2"
	sf2.write_bytes(b"RIFF")
	midi = tmp_path / "in.mid"
	midi.write_bytes(b"MThd")
	out = tmp_path / "out.wav"

	def fake_run (
		cmd: typing.List[str],
		capture_output: bool = False,
		text: bool = False,
		check: bool = False,
	) -> subprocess.CompletedProcess[str]:

		return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="bad soundfont")

	monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/fluidsynth")
	monkeypatch.setattr(subprocess, "run", fake_run)

	with pytest.raises(RuntimeError, match="bad soundfont"):
		subsequence.audio_render.render_midi_to_audio(
			midi_filename=str(midi),
			output_filename=str(out),
			soundfont=str(sf2),
		)


def test_composition_render_audio_validates_before_consuming (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""A missing fluidsynth binary must fail before render() marks the piece spent."""

	monkeypatch.setattr(shutil, "which", lambda name: None)
	comp = _make_simple_composition()

	with pytest.raises(FileNotFoundError, match="fluidsynth"):
		comp.render_audio(bars=1, filename=str(tmp_path / "out.wav"))

	# Composition must still be unspent and able to render MIDI normally.
	out_mid = tmp_path / "fallback.mid"
	comp.render(bars=1, filename=str(out_mid))
	assert out_mid.is_file()


@pytest.mark.skipif(not _system_soundfont_available(), reason="fluidsynth or default SoundFont not installed")
def test_composition_render_audio_end_to_end (tmp_path: pathlib.Path) -> None:

	"""Render a 1-bar composition to a real WAV file with FluidSynth."""

	wav_path = tmp_path / "demo.wav"
	derived_mid = tmp_path / "demo.mid"

	comp = _make_simple_composition()
	comp.render_audio(bars=1, filename=str(wav_path), sample_rate=22050, gain=0.6)

	assert wav_path.is_file()
	assert wav_path.stat().st_size > 1000
	assert not derived_mid.exists()

	with wave.open(str(wav_path), "rb") as wav_file:
		assert wav_file.getframerate() == 22050
		assert wav_file.getnframes() > 0

	wav_keep = tmp_path / "keep.wav"
	mid_keep = tmp_path / "keep.mid"
	comp2 = _make_simple_composition()
	comp2.render_audio(bars=1, filename=str(wav_keep), sample_rate=22050, keep_midi=True)

	assert wav_keep.is_file()
	assert mid_keep.is_file()
