"""Offline MIDI-to-audio rendering via FluidSynth.

Wraps the ``fluidsynth`` CLI to render a standard MIDI file produced by
``Composition.render()`` into an audio file (WAV by default, or any format
supported by FluidSynth such as FLAC or OGA via ``-T auto``).  No extra
Python packages are required - only the ``fluidsynth`` executable and a
SoundFont (``.sf2`` or ``.sf3``) installed on the system.
"""

import logging
import math
import pathlib
import shutil
import subprocess
import typing


logger = logging.getLogger(__name__)


DEFAULT_SOUNDFONT_PATHS: typing.Tuple[str, ...] = (
	"/usr/share/sounds/sf2/default-GM.sf2",
	"/usr/share/sounds/sf2/FluidR3_GM.sf2",
	"/usr/share/sounds/sf2/TimGM6mb.sf2",
	"/usr/share/sounds/sf2/sf_GMbank.sf2",
	"/usr/share/soundfonts/default.sf2",
	"/usr/share/soundfonts/FluidR3_GM.sf2",
	"/opt/homebrew/share/sound-fonts/FluidR3_GM.sf2",
	"/usr/local/share/sound-fonts/FluidR3_GM.sf2",
)


def find_fluidsynth () -> str:

	"""Locate the ``fluidsynth`` executable on ``PATH``.

	Returns:
		Absolute path to the ``fluidsynth`` binary.

	Raises:
		FileNotFoundError: If ``fluidsynth`` is not installed or not on ``PATH``.
	"""

	executable = shutil.which("fluidsynth")

	if executable is None:
		raise FileNotFoundError(
			"FluidSynth executable ('fluidsynth') was not found on PATH. "
			"Install FluidSynth to use render_audio()."
		)

	return executable


def find_soundfont (soundfont: typing.Optional[str] = None) -> str:

	"""Resolve a SoundFont path, checking common system locations when omitted.

	Parameters:
		soundfont: Explicit path to a ``.sf2`` or ``.sf3`` SoundFont file, or
		           ``None`` to search standard system directories.

	Returns:
		Resolved path to an existing SoundFont file.

	Raises:
		FileNotFoundError: If an explicit path does not exist, or if no
		                   default SoundFont is found.
	"""

	if soundfont is not None:
		resolved = pathlib.Path(soundfont).expanduser()
		if not resolved.is_file():
			raise FileNotFoundError(f"SoundFont file not found: {soundfont!r}")
		return str(resolved)

	for candidate in DEFAULT_SOUNDFONT_PATHS:
		path = pathlib.Path(candidate)
		if path.is_file():
			return str(path)

	searched = ", ".join(DEFAULT_SOUNDFONT_PATHS)
	raise FileNotFoundError(
		f"No SoundFont (.sf2/.sf3) was provided and none was found in: {searched}. "
		"Pass soundfont='/path/to/font.sf2' to render_audio()."
	)


def validate_render_audio_options (
	soundfont: typing.Optional[str] = None,
	sample_rate: int = 44100,
	gain: typing.Optional[float] = None,
) -> typing.Tuple[str, str]:

	"""Validate FluidSynth render options before running a composition.

	Parameters:
		soundfont: Optional path to a SoundFont file.
		sample_rate: Output sample rate in Hz (default ``44100``).
		gain: Optional FluidSynth master gain, strictly between ``0`` and ``10``.

	Returns:
		Tuple of ``(fluidsynth_executable, resolved_soundfont_path)``.

	Raises:
		ValueError: If *sample_rate* or *gain* is out of range.
		FileNotFoundError: If ``fluidsynth`` or the SoundFont cannot be found.
	"""

	if not isinstance(sample_rate, int) or isinstance(sample_rate, bool) or sample_rate <= 0:
		raise ValueError(
			f"render_audio(sample_rate={sample_rate!r}) needs a positive whole number of Hz."
		)

	if gain is not None:
		if isinstance(gain, bool) or not isinstance(gain, (int, float)) or math.isnan(gain) or not (0.0 < float(gain) < 10.0):
			raise ValueError(
				f"render_audio(gain={gain!r}) needs a number strictly between 0 and 10."
			)

	executable = find_fluidsynth()
	resolved_soundfont = find_soundfont(soundfont)

	return executable, resolved_soundfont


def render_midi_to_audio (
	midi_filename: str,
	output_filename: str,
	soundfont: typing.Optional[str] = None,
	sample_rate: int = 44100,
	gain: typing.Optional[float] = None,
) -> None:

	"""Render an existing MIDI file to audio using FluidSynth.

	The output format is inferred from *output_filename*'s extension via
	FluidSynth's ``-T auto`` flag (defaults to WAV).

	Parameters:
		midi_filename: Path to the input standard MIDI file.
		output_filename: Destination audio file path (for example ``"out.wav"``).
		soundfont: Optional path to a ``.sf2`` or ``.sf3`` SoundFont file.
		sample_rate: Output sample rate in Hz (default ``44100``).
		gain: Optional FluidSynth master gain strictly between ``0`` and ``10``.

	Raises:
		ValueError: If *sample_rate* or *gain* is invalid.
		FileNotFoundError: If ``fluidsynth``, the SoundFont, or *midi_filename* is missing.
		RuntimeError: If FluidSynth exits with a non-zero status.
	"""

	executable, resolved_soundfont = validate_render_audio_options(
		soundfont=soundfont,
		sample_rate=sample_rate,
		gain=gain,
	)

	midi_path = pathlib.Path(midi_filename)
	if not midi_path.is_file():
		raise FileNotFoundError(f"MIDI file not found: {midi_filename!r}")

	output_path = pathlib.Path(output_filename)
	if output_path.parent and str(output_path.parent) != ".":
		output_path.parent.mkdir(parents=True, exist_ok=True)

	command: typing.List[str] = [
		executable,
		"-n",
		"-i",
		"-T", "auto",
		"-F", str(output_path),
		"-r", str(sample_rate),
	]

	if gain is not None:
		command.extend(["-g", str(gain)])

	command.extend([resolved_soundfont, str(midi_path)])

	logger.info(
		"Rendering audio with FluidSynth: %s -> %s (soundfont=%s, sample_rate=%d)",
		midi_path,
		output_path,
		resolved_soundfont,
		sample_rate,
	)

	result = subprocess.run(command, capture_output=True, text=True, check=False)

	if result.returncode != 0:
		details = (result.stderr or result.stdout or "").strip()
		message = f"FluidSynth failed with exit code {result.returncode}"
		if details:
			message = f"{message}: {details}"
		raise RuntimeError(message)
