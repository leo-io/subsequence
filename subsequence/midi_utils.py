"""
MIDI device plumbing - discovering, opening, and registering hardware ports.

Provides interactive/automatic output and input device selection, the
multi-device registry used by the sequencer, and the ``bank_select()``
helper for addressing synth banks beyond the first 128 programs.

Device names are matched as globs - see :func:`match_device_names`.  Most
systems put a number in the name that moves between runs, so pinning the
full name tends to break; a pattern like ``"*U6MIDI Pro *:0"`` survives.
"""

import collections
import fnmatch
import logging
import pathlib
import re
import sys
import typing
import mido

logger = logging.getLogger(__name__)


# Type alias for device identifiers: index (int), name (str), or None (device 0).
DeviceId = typing.Union[int, str, None]


class DeviceSelectionError(RuntimeError):

	"""A device pattern could not be resolved to exactly one device.

	Kept distinct from the plain ``RuntimeError`` that a failed port open raises,
	because the two want opposite handling: a port that will not open is logged
	and playback continues without it, whereas an unresolved pattern must reach
	the caller - it means the wrong instrument (or no instrument) would play.
	"""


class MidiDeviceRegistry:

	"""Ordered registry of named MIDI ports (output or input).

	Devices are stored in insertion order.  Index 0 is always the first
	(or only) device - the default for all APIs that do not specify a device.
	Devices can be looked up by integer index or by name string.
	``None`` always resolves to index 0.

	The registry is intended to be append-only once playback has started.
	All registered port objects must already be open.
	"""

	def __init__ (self) -> None:

		"""
		Create an empty registry; populate it with add().
		"""

		self._ports: typing.List[typing.Tuple[str, typing.Any]] = []
		self._name_to_index: typing.Dict[str, int] = {}
		# Per-device physical output latency in milliseconds, parallel to
		# self._ports by index.  Kept separate from the (name, port) tuple so
		# replace() can swap the port object without disturbing latency.
		self._latencies: typing.List[float] = []

	def add (self, name: str, port: typing.Any, latency_ms: float = 0.0) -> int:

		"""Register a port under *name*.  Returns the assigned integer index.

		*latency_ms* is the device's physical output latency (non-negative);
		see :meth:`set_latency`.

		*port* may be ``None``, which registers a **placeholder**: a device
		that could not be opened keeps its index and its name, so every later
		device keeps the index the composition gave it and nothing is
		addressed by accident (#2997).  Sends to a placeholder go nowhere, and
		iteration skips it, so a panic or a clock tick never reaches for a
		port that is not there.
		"""

		idx = len(self._ports)
		self._ports.append((name, port))
		self._latencies.append(max(0.0, float(latency_ms)))
		# First registration wins for name collisions.
		if name not in self._name_to_index:
			self._name_to_index[name] = idx
		return idx

	def get (self, device: DeviceId = None) -> typing.Optional[typing.Any]:

		"""Return the port for *device*, or ``None`` if the registry is empty.

		``None`` → index 0.  ``int`` → direct index.  ``str`` → name lookup.
		Returns ``None`` if the device cannot be resolved (empty registry,
		out-of-range index, unknown name).
		"""

		if not self._ports:
			return None
		idx = self.index_of(device)
		if idx < 0 or idx >= len(self._ports):
			return None
		return self._ports[idx][1]

	def index_of (self, device: DeviceId = None) -> int:

		"""Resolve *device* to an integer index.  Returns 0 for ``None``.
		Returns -1 if the name is unknown or the index is out of range."""

		if device is None:
			return 0
		if isinstance(device, int):
			if 0 <= device < len(self._ports):
				return device
			return -1
		# str
		return self._name_to_index.get(device, -1)

	def replace (self, index: int, port: typing.Any) -> None:

		"""Replace the port object at *index* without changing the name or index mapping.

		Used by the backward-compat ``midi_out``/``midi_in`` setters to allow
		test code to inject a fake port after the registry has been populated.
		Raises ``IndexError`` if *index* is out of range.
		"""

		if index < 0 or index >= len(self._ports):
			raise IndexError(f"MidiDeviceRegistry: index {index} out of range (size {len(self._ports)})")
		name = self._ports[index][0]
		self._ports[index] = (name, port)
		# Latency is intentionally preserved — replace() is a pure port swap.

	def set_latency (self, device: DeviceId, latency_ms: float) -> None:

		"""Set the physical output latency (milliseconds) for *device*.

		*latency_ms* must be non-negative - a device cannot sound before it is
		triggered, so a negative output latency is meaningless.  Raises
		``ValueError`` for a negative value or an unknown device.
		"""

		if latency_ms < 0:
			raise ValueError(f"latency_ms must be non-negative - got {latency_ms}")
		idx = self.index_of(device)
		if idx < 0:
			raise ValueError(f"Unknown output device: {device!r}")
		self._latencies[idx] = float(latency_ms)

	def latency_of (self, device: DeviceId = None) -> float:

		"""Return the latency (ms) for *device*, or 0.0 if it cannot be resolved.

		Defensive on the hot dispatch path: an unknown device yields 0.0 rather
		than raising, so a stray event can never crash the send loop.
		"""

		idx = self.index_of(device)
		if idx < 0 or idx >= len(self._latencies):
			return 0.0
		return self._latencies[idx]

	def name_of (self, device: DeviceId = None) -> typing.Optional[str]:

		"""Return the name *device* is registered under, or ``None`` if unknown.

		A placeholder has a name like any other device (#2997) - it is the port
		that is missing, not the identity - so a recording can still label the
		track a failed device's parts were written to (#3067).
		"""

		idx = self.index_of(device)
		if idx < 0 or idx >= len(self._ports):
			return None
		return self._ports[idx][0]

	def max_latency (self) -> float:

		"""Return the largest latency across all registered devices (0.0 if empty)."""

		return max(self._latencies, default=0.0)

	def close_all (self) -> None:

		"""Close every registered port and clear the registry."""

		for name, port in self._ports:
			if port is None:
				continue		# a placeholder for a device that never opened
			try:
				port.close()
			except (OSError, RuntimeError, AttributeError):
				# Shutdown path: a failure on one port must not prevent closing the rest.
				logger.exception(f"Error closing MIDI port '{name}'")
		self._ports.clear()
		self._name_to_index.clear()
		self._latencies.clear()

	def __len__ (self) -> int:

		"""
		Number of registered devices.
		"""

		return len(self._ports)

	def __iter__ (self) -> typing.Iterator[typing.Any]:
		"""Iterate over the open port objects (not names); placeholders are skipped."""
		return (port for _, port in self._ports if port is not None)

	def indexed (self) -> typing.Iterator[typing.Tuple[int, typing.Any]]:

		"""Iterate over ``(index, port)`` for the open ports; placeholders are skipped.

		The counterpart to ``__iter__`` for anything that has to treat each
		device differently - latency compensation needs the index to look the
		offset up, and a bare port cannot be turned back into one (#3069).
		"""

		return ((index, port) for index, (_, port) in enumerate(self._ports) if port is not None)

	def __bool__ (self) -> bool:

		"""
		True if at least one device is registered.
		"""

		return bool(self._ports)


def bank_select (bank: int) -> typing.Tuple[int, int]:

	"""
	Convert a 14-bit MIDI bank number to (MSB, LSB) for use with
	``p.program_change()``.

	MIDI bank select uses two control-change messages: CC 0 (Bank MSB) and
	CC 32 (Bank LSB).  Together they encode a 14-bit bank number in the
	range 0–16,383:

	    MSB = bank // 128   (upper 7 bits, sent on CC 0)
	    LSB = bank % 128    (lower 7 bits, sent on CC 32)

	Args:
		bank: Integer bank number, 0–16,383.  Values outside this range are
		      clamped.

	Returns:
		``(msb, lsb)`` tuple, each value in 0–127.

	Example:
		```python
		msb, lsb = subsequence.bank_select(128)   # → (1, 0)
		p.program_change(48, bank_msb=msb, bank_lsb=lsb)
		```
	"""

	bank = max(0, min(16383, bank))
	return bank >> 7, bank & 0x7F

def match_device_names (pattern: str, names: typing.Sequence[str]) -> typing.List[int]:

	"""Find every device whose name matches *pattern*, as indices into *names*.

	Device names carry a number that moves.  On Linux,
	``U6MIDI Pro:U6MIDI Pro Port 1 16:0`` puts the ALSA sequencer client id
	(``16``) in the middle - handed out in registration order, so it differs
	between runs - while the port index after the colon (``0``) stays put.
	Virtual ports are the worst offenders, landing at 128 and upward in whatever
	order things happened to start.  Wildcards let a pattern pin the part that
	holds still and ignore the part that does not.

	``*`` matches any run of characters and ``?`` exactly one; nothing else is
	special.  Matching is case-insensitive with an implicit ``*`` at each end, so
	a pattern containing no wildcards is simply a substring search.

	An exact name wins outright: when the pattern names a device precisely, that
	device is chosen even if the pattern also appears inside longer names.  This
	is what lets a full device name stay unambiguous forever.

	Prefer ``*`` to ``?`` - ``?`` matches a single character, so a pattern written
	for ``16:0`` quietly stops matching once ids reach three digits.

	Keep the trailing port index.  A multi-port interface reports one name per
	port, so ``"*U6MIDI Pro*"`` matches all three ports of a 3-port unit and asks
	which you meant at every launch, while ``"*U6MIDI Pro *:0"`` names one for good.

	Parameters:
		pattern: A device name, or a glob to match against the available names.
		names: The available device names, in the order the backend reports them.

	Returns:
		The indices of every match, in order.  Empty when nothing matches.

	Example:
		```python
		import mido

		hits = subsequence.midi_utils.match_device_names("*U6MIDI Pro *:0", mido.get_output_names())
		```
	"""

	lowered = pattern.lower()

	# An exact name wins, so pinning a full device name cannot be made ambiguous
	# by some longer name that happens to contain it.
	exact = [index for index, name in enumerate(names) if name.lower() == lowered]

	if exact:
		return exact

	# Escape ``[`` so a pasted name containing one is not read as a character
	# class — fnmatch would take "[Pro]" as "any of P, r, o" and match almost
	# everything, a false positive with no visible cause.  fnmatchcase (not
	# fnmatch) because fnmatch applies os.path.normcase, which lowercases again
	# on Windows and would make behaviour differ by platform.
	compiled = f"*{lowered.replace('[', '[[]')}*"

	return [index for index, name in enumerate(names) if fnmatch.fnmatchcase(name.lower(), compiled)]


def _choose_device_interactively (
	names: typing.Sequence[str],
	indices: typing.Sequence[int],
	noun: str,
	reason: str,
	hint: str,
) -> int:

	"""Ask which of *indices* to use, and return the chosen index.

	Raises when there is no terminal to ask.  A menu printed into a service
	manager, a scheduled job, or an SSH session without a TTY waits for an answer
	that can never arrive - an indefinite hang with nothing in the log - so an
	unattended run ends the call instead, carrying *hint* so the log says what to
	pass next time.  Each caller decides whether that becomes a raise or its own
	documented failure return.

	Raises:
		DeviceSelectionError: If the choice cannot be put to a human.
	"""

	candidates = [names[index] for index in indices]

	# isatty() rather than waiting for EOF: a run whose stdin is an open but
	# silent pipe never raises EOFError, it just blocks forever.
	if not sys.stdin.isatty():
		raise DeviceSelectionError(f"{reason}, and there is no terminal to choose from - {hint}")

	print(f"\n{reason}:\n")

	for position, index in enumerate(indices, 1):
		print(f"  {position}. {names[index]}")

	print()

	while True:
		try:
			choice = int(input(f"Select a {noun} (1-{len(indices)}): "))
			if 1 <= choice <= len(indices):
				return indices[choice - 1]
		except ValueError:
			pass
		except EOFError:
			# stdin claimed to be a TTY but gave nothing — retrying would spin.
			raise DeviceSelectionError(f"{reason}, and the prompt could not be read - {hint}") from None

		print(f"Enter a number between 1 and {len(indices)}.")


def select_output_device (device_name: typing.Optional[str] = None) -> typing.Tuple[typing.Optional[str], typing.Optional[typing.Any]]:

	"""
	Select and open a MIDI output device.

	``device_name`` is matched as a glob (see :func:`match_device_names`), so
	``"*U6MIDI Pro *:0"`` survives the client id changing between runs.  A name
	with no wildcards is a case-insensitive substring, and an exact name always
	wins outright.  When a pattern matches several devices you are asked which
	you meant; when it matches none, that is logged and no port is opened.

	If ``device_name`` is None, auto-discovers available devices:

	- If exactly one device exists, it is selected automatically.
	- If multiple devices exist, prompts the user to choose one from the console.
	- If no devices exist, logs an error and returns None.

	Every failure - no match, no devices, or a choice that cannot be put to a
	human on an unattended run - takes the same documented exit: log what went
	wrong and how to fix it, then return ``(None, None)``.  Playback continues
	without that port rather than raising.

	Returns:
		A tuple of (device_name, midi_out_object) or (None, None) on failure.
	"""

	try:
		outputs = mido.get_output_names()
		logger.info(f"Available MIDI outputs: {outputs}")

		if not outputs:
			logger.error("No MIDI output devices found.")
			return None, None

		# Explicit device requested
		if device_name is not None:
			matches = match_device_names(device_name, outputs)

			if not matches:
				logger.error(
					f"MIDI output device '{device_name}' not found. "
					f"Available devices: {outputs}"
				)
				return None, None

			if len(matches) == 1:
				selected_name = outputs[matches[0]]
			else:
				selected_name = outputs[_choose_device_interactively(
					outputs,
					matches,
					"device",
					f"'{device_name}' matches {len(matches)} MIDI outputs",
					f"narrow output_device= to one of: {[outputs[i] for i in matches]} "
					f"(a trailing port index such as ' *:0' usually names a single port)",
				)]

			midi_out = mido.open_output(selected_name)
			logger.info(f"Opened MIDI output: {selected_name}")
			return selected_name, midi_out

		# Auto-discover: one device - use it
		if len(outputs) == 1:
			selected_name = outputs[0]
			midi_out = mido.open_output(selected_name)
			logger.info(f"One MIDI output found - using '{selected_name}'")
			return selected_name, midi_out

		# Auto-discover: multiple devices - prompt user
		selected_name = outputs[_choose_device_interactively(
			outputs,
			list(range(len(outputs))),
			"device",
			f"{len(outputs)} MIDI outputs are available",
			f"pass output_device= with one of: {outputs}",
		)]

		midi_out = mido.open_output(selected_name)
		logger.info(f"Opened MIDI output: {selected_name}")

		print(f"\nTip: To skip this prompt, pass the device name directly:\n")
		print(f"  Sequencer(output_device_name=\"{selected_name}\")")
		print(f"  Composition(output_device=\"{selected_name}\")\n")

		return selected_name, midi_out

	# DeviceSelectionError is a RuntimeError, so an unanswerable choice lands here
	# and becomes this function's documented (None, None) return with the hint in
	# the log — deliberately, so a headless run neither hangs nor raises.
	except (OSError, RuntimeError) as e:
		logger.error(f"Failed to open MIDI output: {e}")
		return None, None


def select_input_device (device_name: typing.Optional[str] = None, callback: typing.Optional[typing.Callable] = None) -> typing.Tuple[typing.Optional[str], typing.Optional[typing.Any]]:

	"""
	Select and open a MIDI input device.

	``device_name`` is matched as a glob (see :func:`match_device_names`), so
	``"*Launchpad *:0"`` survives the client id changing between runs.  A name
	with no wildcards is a case-insensitive substring, and an exact name always
	wins outright.

	If ``device_name`` is None, returns None without prompting (input is optional/advanced).
	To enforce input, the caller should check the return value.

	A pattern matching no device raises ValueError rather than falling back to
	another input: MIDI input drives clock-follow and live note capture, so
	silently listening to the wrong device would desynchronise or mis-record a
	performance.  For the same reason a pattern matching several devices asks
	which you meant rather than guessing - and says so plainly when there is no
	terminal to ask.  The device actually opened is logged, so a pattern that
	resolved to something unintended is visible in the session log.

	Returns:
		A tuple of (device_name, midi_in_object), or (None, None) when no
		name was given or the device failed to open.

	Raises:
		ValueError: If *device_name* matches none of the available inputs.
		DeviceSelectionError: If it matches several and there is no terminal
			to put the choice to.
	"""

	if device_name is None:
		return None, None

	try:
		inputs = mido.get_input_names()
		logger.info(f"Available MIDI inputs: {inputs}")

		matches = match_device_names(device_name, inputs)

		if not matches:
			raise ValueError(
				f"MIDI input device '{device_name}' not found. "
				f"Available devices: {inputs}"
			)

		if len(matches) == 1:
			selected_name = inputs[matches[0]]
		else:
			selected_name = inputs[_choose_device_interactively(
				inputs,
				matches,
				"input",
				f"'{device_name}' matches {len(matches)} MIDI inputs",
				f"narrow the device pattern to one of: {[inputs[i] for i in matches]} "
				f"(a trailing port index such as ' *:0' usually names a single port)",
			)]

		midi_in = mido.open_input(selected_name, callback=callback)
		logger.info(f"Opened MIDI input: {selected_name}")
		return selected_name, midi_in

	except DeviceSelectionError:
		# See the matching note in select_output_device — an unresolved pattern
		# must not be downgraded into a silent "no input" run.
		raise

	except (OSError, RuntimeError) as e:
		logger.error(f"Failed to open MIDI input: {e}")
		return None, None


_FLAT_NOTE_NAMES = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")


def _midi_to_note_name (pitch: int) -> str:

	"""Return a scientific pitch name using flats (MIDI 60 -> ``C4``)."""

	return f"{_FLAT_NOTE_NAMES[pitch % 12]}{(pitch // 12) - 1}"


def midi_channel_to_csv (
	midi_filename: str,
	track_name: typing.Optional[str] = None,
	output_filename: typing.Optional[str] = None,
) -> str:

	"""Convert a single-channel MIDI file to a compact LLM-friendly CSV.

	Writes a metadata header comment (``# track: <name> | bpm: <bpm> | time_sig: <n>/<d>``),
	the column header ``bar,beat,note,dur,vel``, and one row per onset group
	(simultaneous notes with the same rounded duration are joined with ``|``).

	Parameters:
		midi_filename: Path to the source MIDI file.
		track_name: Optional track label for the header comment.  Defaults to
		            *midi_filename*'s stem.
		output_filename: Optional destination CSV path.  Defaults to
		                 *midi_filename* with a ``.csv`` suffix.

	Returns:
		Path to the written CSV file.
	"""

	source = pathlib.Path(midi_filename)
	midi = mido.MidiFile(str(source))
	ticks_per_beat = midi.ticks_per_beat or 480

	bpm = 120
	numerator, denominator = 4, 4
	found_tempo = False
	found_time_sig = False
	note_events: typing.List[typing.Tuple[int, int, float, int]] = []

	for track in midi.tracks:
		abs_tick = 0
		open_notes: typing.Dict[typing.Tuple[int, int], typing.Deque[typing.Tuple[int, int]]] = collections.defaultdict(collections.deque)

		for msg in track:
			abs_tick += msg.time
			if msg.type == "set_tempo" and not found_tempo:
				bpm = round(mido.tempo2bpm(msg.tempo))
				found_tempo = True
			elif msg.type == "time_signature" and not found_time_sig:
				numerator, denominator = msg.numerator, msg.denominator
				found_time_sig = True
			elif msg.type == "note_on" and msg.velocity > 0:
				open_notes[(msg.channel, msg.note)].append((abs_tick, msg.velocity))
			elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
				queue = open_notes.get((msg.channel, msg.note))
				if queue:
					start_tick, vel = queue.popleft()
					dur_beats = (abs_tick - start_tick) / ticks_per_beat
					note_events.append((start_tick, msg.note, dur_beats, vel))

		for (_, pitch), queue in open_notes.items():
			while queue:
				start_tick, vel = queue.popleft()
				dur_beats = (abs_tick - start_tick) / ticks_per_beat
				note_events.append((start_tick, pitch, dur_beats, vel))

	beats_per_bar = numerator * (4.0 / denominator)
	grouped: typing.Dict[typing.Tuple[int, float], typing.List[typing.Tuple[int, int]]] = collections.defaultdict(list)
	for start_tick, pitch, dur_beats, vel in note_events:
		grouped[(start_tick, round(dur_beats, 2))].append((pitch, vel))

	label = track_name if track_name is not None else source.stem
	lines = [
		f"# track: {label} | bpm: {bpm} | time_sig: {numerator}/{denominator}",
		"bar,beat,note,dur,vel",
	]

	for (start_tick, dur_beats) in sorted(grouped.keys()):
		total_beats = start_tick / ticks_per_beat
		bar = int(total_beats // beats_per_bar) + 1
		beat = (total_beats % beats_per_bar) + 1.0
		entries = sorted(grouped[(start_tick, dur_beats)], key=lambda item: item[0])
		notes = "|".join(_midi_to_note_name(pitch) for pitch, _ in entries)
		vel = round(sum(v for _, v in entries) / len(entries))
		lines.append(f"{bar},{beat:.2f},{notes},{dur_beats:.2f},{vel}")

	out_path = pathlib.Path(output_filename) if output_filename is not None else source.with_suffix(".csv")
	out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
	return str(out_path)


def split_midi_by_channel (
	midi_filename: str,
	output_dir: typing.Optional[str] = None,
	channel_names: typing.Optional[typing.Dict[int, str]] = None,
) -> typing.List[str]:

	"""Write one standard MIDI file and CSV per active MIDI channel alongside *midi_filename*.

	Preserves meta messages (tempo, time signature, markers, end of track) from
	the source file so each split file lines up with the full mix.  Files are
	named ``<stem>_ch01.mid``, ``<stem>_ch02.mid``, and so on (1-based
	MIDI channel numbering), or ``<stem>_ch01_<name>.mid`` when
	*channel_names* provides a label for the 0-based MIDI channel.  Each written
	MIDI channel file is also converted to a sibling ``.csv`` file with the
	same stem.

	Parameters:
		midi_filename: Path to the source standard MIDI file.
		output_dir: Optional directory for the split files.  Defaults to
		            *midi_filename*'s parent directory.
		channel_names: Optional mapping of 0-based MIDI channel index to an
		               instrument or pattern name appended to the filename.

	Returns:
		List of written split MIDI file paths, sorted by MIDI channel.
	"""

	source = pathlib.Path(midi_filename)
	midi = mido.MidiFile(str(source))
	dest_dir = pathlib.Path(output_dir) if output_dir is not None else source.parent
	dest_dir.mkdir(parents=True, exist_ok=True)

	active_channels: typing.Set[int] = set()
	for track in midi.tracks:
		for msg in track:
			if msg.type == "note_on" and msg.velocity > 0:
				active_channels.add(msg.channel)

	written: typing.List[str] = []
	suffix = source.suffix or ".mid"

	for channel in sorted(active_channels):
		channel_midi = mido.MidiFile(type=midi.type, ticks_per_beat=midi.ticks_per_beat)

		for track_index, track in enumerate(midi.tracks):
			new_track = mido.MidiTrack()
			abs_tick = 0
			last_tick = 0
			has_channel_event = False

			for msg in track:
				abs_tick += msg.time
				keep = False
				if msg.is_meta:
					keep = True
				elif hasattr(msg, "channel") and msg.channel == channel:
					keep = True
					has_channel_event = True

				if keep:
					new_track.append(msg.copy(time=abs_tick - last_tick))
					last_tick = abs_tick

			if track_index == 0 or has_channel_event:
				channel_midi.tracks.append(new_track)

		raw_name = channel_names.get(channel, "") if channel_names else ""
		label = re.sub(r"[^A-Za-z0-9_-]+", "_", raw_name).strip("_")
		name_part = f"_{label}" if label else ""
		out_path = dest_dir / f"{source.stem}_ch{channel + 1:02d}{name_part}{suffix}"
		channel_midi.save(str(out_path))
		midi_channel_to_csv(str(out_path), track_name=label or f"ch{channel + 1:02d}")
		written.append(str(out_path))

	return written
