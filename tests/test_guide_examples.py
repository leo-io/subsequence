"""Focused tests for the Subsequence guide examples and exercises."""

import pathlib
import typing

import mido
import pytest

import subsequence
from subsequence import sequence_utils as su


EXAMPLES = pathlib.Path(__file__).resolve().parent.parent / "examples"


def _run_example (relative_path: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, overrides: typing.Optional[typing.Dict[str, typing.Any]] = None) -> typing.Tuple[typing.Dict[str, typing.Any], pathlib.Path]:

	"""Execute a numbered example script with its output redirected into tmp_path."""

	path = EXAMPLES / relative_path
	source = path.read_text(encoding="utf-8")
	# Preserve script-relative paths for every take and the shared assets.
	script = tmp_path / relative_path
	script.parent.mkdir(parents=True, exist_ok=True)
	(tmp_path / "assets").symlink_to(EXAMPLES / "assets", target_is_directory=True)
	namespace: typing.Dict[str, typing.Any] = {
		"__name__": "__main__",
		"__file__": str(script),
	}

	if overrides:
		namespace.update(overrides)

	with monkeypatch.context() as mp:
		mp.chdir(tmp_path)
		exec(compile(source, str(path), "exec"), namespace)		# noqa: S102

	return namespace, script.with_suffix(".mid")


def _note_on_events (midi_path: pathlib.Path) -> typing.List[typing.Tuple[int, int, int, int]]:

	"""Return (tick, channel, note, velocity) for every note_on with velocity > 0."""

	midi = mido.MidiFile(str(midi_path))
	events: typing.List[typing.Tuple[int, int, int, int]] = []

	for track in midi.tracks:
		tick = 0
		for msg in track:
			tick += msg.time
			if msg.type == "note_on" and msg.velocity > 0:
				events.append((tick, msg.channel + 1, msg.note, msg.velocity))

	events.sort()
	return events


def test_phase1_02_generators (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:

	"""01_generators.py lists generators, confirms euclidean is present and renders notes."""

	ns, out_file = _run_example("getting-started/01_generators.py", tmp_path, monkeypatch)
	output = capsys.readouterr().out

	assert "euclidean" in output
	assert "euclidean" in ns["GENERATOR_NAMES"]
	assert out_file.exists()
	assert _note_on_events(out_file)


def test_phase1_03_transforms (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:

	"""02_transforms.py lists transforms and shows rotation shifting onset positions."""

	ns, out_file = _run_example("getting-started/02_transforms.py", tmp_path, monkeypatch)
	output = capsys.readouterr().out

	assert "rotate" in output
	assert "rotate" in ns["TRANSFORM_NAMES"]
	assert ns["BEFORE_ONSETS"] != ns["AFTER_ONSETS"]
	assert len(ns["BEFORE_ONSETS"]) == len(ns["AFTER_ONSETS"])
	assert out_file.exists()
	assert _note_on_events(out_file)


def test_phase1_04_shared_swing (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""04_shared_swing.py keeps coincident offbeats aligned across two swung drum patterns."""

	ns, out_file = _run_example("groove-and-microtiming/04_shared_swing.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	tpb = midi.ticks_per_beat
	bar_ticks = 4 * tpb
	events = _note_on_events(out_file)

	# Straight bar 0 vs swung bar 4: odd 16th-note hats must move later.
	straight_hats = [tick for tick, ch, note, _ in events if ch == 10 and note == 42 and 0 <= tick < bar_ticks]
	swung_hats = [tick - 4 * bar_ticks for tick, ch, note, _ in events if ch == 10 and note == 42 and 4 * bar_ticks <= tick < 5 * bar_ticks]

	assert len(straight_hats) == 16
	assert len(swung_hats) == 16
	assert swung_hats[1] > straight_hats[1]
	assert swung_hats[0] == straight_hats[0]

	# Coincident offbeats (snare/rim on odd 16ths) must match hat tick exactly in swung bar.
	swung_hat_set = set(swung_hats)
	swung_accents = [tick - 4 * bar_ticks for tick, ch, note, _ in events if ch == 10 and note == 37 and 4 * bar_ticks <= tick < 5 * bar_ticks]

	assert swung_accents
	for tick in swung_accents:
		assert tick in swung_hat_set


def test_phase1_05_three_step_hats (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""08_three_step_hats.py emits 16 evenly spaced hats over three bars and realigns on bar four."""

	ns, out_file = _run_example("meter-and-temporal-organization/08_three_step_hats.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	tpb = midi.ticks_per_beat
	bar_ticks = 4 * tpb
	events = _note_on_events(out_file)

	hat_ticks = [tick for tick, ch, note, _ in events if ch == 10 and note == 42]
	kick_ticks = [tick for tick, ch, note, _ in events if ch == 10 and note == 36]

	first_three_bars = [t for t in hat_ticks if t < 3 * bar_ticks]
	assert len(first_three_bars) == 16

	expected_step = round(0.75 * tpb)
	diffs = [b - a for a, b in zip(first_three_bars, first_three_bars[1:])]
	assert all(abs(d - expected_step) <= 1 for d in diffs)

	# Bar 4 downbeat realignment (beat 12 = 3 * bar_ticks).
	bar_four = 3 * bar_ticks
	assert any(abs(t - bar_four) <= 1 for t in hat_ticks)
	assert any(abs(t - bar_four) <= 1 for t in kick_ticks)


def test_phase1_06_adaptive_bass (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""06_adaptive_bass.py scores syncopation on both sides of 0.5 and thins bass on busy bars."""

	ns, out_file = _run_example("rhythmic-analysis/06_adaptive_bass.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	tpb = midi.ticks_per_beat
	bar_ticks = 4 * tpb
	events = _note_on_events(out_file)

	scores: typing.List[float] = ns["SYNCOPATION_LOG"][:8]
	assert len(scores) == 8
	assert any(s <= 0.5 for s in scores)
	assert any(s > 0.5 for s in scores)

	bass_counts = [
		sum(1 for tick, ch, _, _ in events if ch == 2 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(8)
	]
	straight_counts = [count for score, count in zip(scores, bass_counts) if score <= 0.5]
	busy_counts = [count for score, count in zip(scores, bass_counts) if score > 0.5]

	assert straight_counts and busy_counts
	assert max(busy_counts) < min(straight_counts)


def _cc_events (midi_path: pathlib.Path, control: int, channel: typing.Optional[int] = None) -> typing.List[typing.Tuple[int, int, int]]:

	"""Return (tick, channel, value) for every matching control_change message."""

	midi = mido.MidiFile(str(midi_path))
	events: typing.List[typing.Tuple[int, int, int]] = []

	for track in midi.tracks:
		tick = 0
		for msg in track:
			tick += msg.time
			if msg.type == "control_change" and msg.control == control:
				if channel is None or (msg.channel + 1) == channel:
					events.append((tick, msg.channel + 1, msg.value))

	events.sort()
	return events


def _pitch_bends (midi_path: pathlib.Path, channel: typing.Optional[int] = None) -> typing.List[typing.Tuple[int, int, int]]:

	"""Return (tick, channel, pitch) for every pitchwheel message."""

	midi = mido.MidiFile(str(midi_path))
	events: typing.List[typing.Tuple[int, int, int]] = []

	for track in midi.tracks:
		tick = 0
		for msg in track:
			tick += msg.time
			if msg.type == "pitchwheel":
				if channel is None or (msg.channel + 1) == channel:
					events.append((tick, msg.channel + 1, msg.pitch))

	events.sort(key=lambda item: item[0])
	return events


def _tempo_map (midi_path: pathlib.Path) -> typing.List[typing.Tuple[int, float]]:

	"""Return (tick, bpm) for every set_tempo meta message."""

	midi = mido.MidiFile(str(midi_path))
	events: typing.List[typing.Tuple[int, float]] = []

	for track in midi.tracks:
		tick = 0
		for msg in track:
			tick += msg.time
			if msg.type == "set_tempo":
				events.append((tick, round(mido.tempo2bpm(msg.tempo), 2)))

	events.sort()
	return events


def test_phase2_07_filter_ramp (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""04_filter_ramp.py joins CC 74 ramps from 20 to 127 across eight bars with no bar-line reset."""

	_, out_file = _run_example("global-modulation/04_filter_ramp.py", tmp_path, monkeypatch)
	ccs = _cc_events(out_file, control=74, channel=1)

	assert len(ccs) >= 16
	values = [val for _, _, val in ccs]
	assert values[0] <= 22
	assert values[-1] >= 125
	# Monotonically non-decreasing: no drop back at bar boundaries.
	assert all(b >= a for a, b in zip(values, values[1:]))


def test_phase2_a_section_tempo (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""05_section_tempo.py accelerates from 120 to 126 BPM in build and returns to 120 in outro."""

	_, out_file = _run_example("global-modulation/05_section_tempo.py", tmp_path, monkeypatch)
	tempos = _tempo_map(out_file)
	bpms = [bpm for _, bpm in tempos]

	assert len(bpms) >= 3
	assert bpms[0] == pytest.approx(120.0, abs=0.2)
	assert max(bpms) == pytest.approx(126.0, abs=0.3)
	assert bpms[-1] == pytest.approx(120.0, abs=0.3)


def test_phase2_b_adaptive_slides (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""07_adaptive_slides.py adds pitch-bend slides only on busy-free fast bars and returns to centre."""

	ns, out_file = _run_example("microtonality-and-pitch-expression/07_adaptive_slides.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	bends = _pitch_bends(out_file, channel=2)
	scores: typing.List[float] = ns["SYNCOPATION_LOG"][:8]

	assert bends, "expected pitch bend messages for fast bass slides"
	assert any(pitch != 0 for _, _, pitch in bends)
	assert bends[-1][2] == 0

	# Sparse bars (syncopation > 0.5) must have zero non-centre pitch bends.
	for bar, score in enumerate(scores):
		bar_bends = [p for tick, _, p in bends if bar * bar_ticks <= tick < (bar + 1) * bar_ticks]
		if score > 0.5:
			assert all(p == 0 for p in bar_bends), f"bar {bar} (score {score}) had slides: {bar_bends}"
		else:
			assert any(p != 0 for p in bar_bends), f"bar {bar} (score {score}) had no slide"


def test_phase2_08_recorded_weather (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""01_recorded_weather.py modulates pitch and CC 74 independently and renders deterministically."""

	_, out_a = _run_example("external-data/01_recorded_weather.py", tmp_path / "a", monkeypatch)
	_, out_b = _run_example("external-data/01_recorded_weather.py", tmp_path / "b", monkeypatch)

	assert out_a.read_bytes() == out_b.read_bytes()

	notes = {note for _, ch, note, _ in _note_on_events(out_a) if ch == 1}
	ccs = {val for _, _, val in _cc_events(out_a, control=74, channel=1)}

	assert len(notes) > 1
	assert len(ccs) > 1


def test_phase2_09_live_weather_fetch_and_timeout (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""live_weather.py updates readings on success and preserves the last valid reading on timeout."""

	import io
	import json
	import urllib.request

	path = EXAMPLES / "external-data/live_weather.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "live_weather_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	class _FakeResp:

		def __init__ (self, payload: typing.Dict[str, typing.Any]) -> None:

			self._body = io.BytesIO(json.dumps(payload).encode("utf-8"))

		def read (self) -> bytes:

			return self._body.read()

		def __enter__ (self) -> "_FakeResp":

			return self

		def __exit__ (self, *args: typing.Any) -> None:

			return None

	monkeypatch.setattr(
		urllib.request,
		"urlopen",
		lambda req, timeout=None: _FakeResp({"current": {"temperature_2m": 24.5, "wind_speed_10m": 31.0}}),
	)

	ns["fetch_weather"](None)
	assert ns["latest_reading"]["temperature_2m"] == pytest.approx(24.5)
	assert ns["latest_reading"]["wind_speed_10m"] == pytest.approx(31.0)

	def raise_timeout (req: typing.Any, timeout: typing.Any = None) -> None:

		raise TimeoutError("simulated timeout")

	monkeypatch.setattr(urllib.request, "urlopen", raise_timeout)
	ns["fetch_weather"](None)
	assert ns["latest_reading"]["temperature_2m"] == pytest.approx(24.5)
	assert ns["latest_reading"]["wind_speed_10m"] == pytest.approx(31.0)

	out_file = tmp_path / "timeout.mid"
	ns["composition"].render(bars=8, filename=str(out_file), split_channels=False)
	expected_pitch = ns["LEAD_SCALE"][round(24.5 / 35 * (len(ns["LEAD_SCALE"]) - 1))]
	assert {note for _, ch, note, _ in _note_on_events(out_file) if ch == 1} == {expected_pitch}
	assert {value for _, _, value in _cc_events(out_file, 74, channel=1)} == {round(30 + 31 / 40 * 90)}


def test_phase3_10_pattern_parameters (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""01_pattern_parameters.py tweaks snare Euclidean pulses from five to seven per cycle."""

	_, out_file = _run_example("performing/01_pattern_parameters.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	events = _note_on_events(out_file)

	snare_counts = [
		sum(1 for tick, ch, note, _ in events if ch == 10 and note == 38 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(8)
	]
	assert snare_counts[:4] == [5, 5, 5, 5]
	assert snare_counts[4:] == [7, 7, 7, 7]


def test_phase3_11_mute_unmute (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""02_mute_unmute.py mutes and restores hats on scheduled bars while kick continues."""

	_, out_file = _run_example("performing/02_mute_unmute.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	events = _note_on_events(out_file)

	kick_counts = [
		sum(1 for tick, ch, note, _ in events if ch == 10 and note == 36 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(8)
	]
	hat_counts = [
		sum(1 for tick, ch, note, _ in events if ch == 10 and note == 42 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(8)
	]
	assert all(count == 4 for count in kick_counts)
	assert hat_counts[0] > 0 and hat_counts[1] > 0
	assert hat_counts[2] == 0 and hat_counts[3] == 0
	assert hat_counts[4] > 0


def test_phase3_12_quantised_fill (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""03_quantised_fill.py triggers a one-bar tom fill on the next four-beat boundary once."""

	_, out_file = _run_example("performing/03_quantised_fill.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	tpb = midi.ticks_per_beat
	bar_ticks = 4 * tpb
	events = _note_on_events(out_file)

	tom_ticks = [tick for tick, ch, note, _ in events if ch == 10 and note in (45, 47, 48, 50)]
	assert tom_ticks
	# Requested off-beat during bar 1 (cycle 1), so fill must land on bar 2 boundary (2 * bar_ticks).
	assert all(2 * bar_ticks <= tick < 3 * bar_ticks for tick in tom_ticks)
	assert tom_ticks[0] == 2 * bar_ticks


def test_phase3_13_form_navigation (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""04_form_navigation.py contrasts form_jump() and form_next() in the logged timeline."""

	ns, out_file = _run_example("performing/04_form_navigation.py", tmp_path, monkeypatch)
	queued = out_file.with_name("04_form_navigation_queued.mid")
	assert _note_on_events(out_file) != _note_on_events(queued)
	assert not list(tmp_path.glob("render*"))

	jump_log: typing.List[str] = ns["JUMP_TIMELINE"]
	next_log: typing.List[str] = ns["NEXT_TIMELINE"]

	assert "drop" in jump_log
	assert "drop" in next_log
	assert jump_log.index("drop") < next_log.index("drop")


def test_phase3_14_hotkeys_handlers (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""hotkeys.py binds m, u, f, d, s and r and executes handlers cleanly without a keyboard."""

	path = EXAMPLES / "performing/hotkeys.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "hotkeys_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	comp = ns["composition"]
	bindings = comp._hotkey_bindings

	for key in ("m", "u", "f", "d", "s", "r"):
		assert key in bindings, f"missing hotkey binding for {key!r}"

	invoked: typing.List[str] = []

	def fire_handlers (p: object) -> None:

		cycle = getattr(p, "cycle", 0)
		keys = ("m", "u", "f", "s", "d", "r")
		if cycle < len(keys):
			bindings[keys[cycle]].action()
			invoked.append(keys[cycle])

	comp.schedule(fire_handlers, cycle_beats=4)
	comp.render(bars=6, filename=str(tmp_path / "hotkeys.mid"), split_channels=False)
	assert invoked == ["m", "u", "f", "s", "d", "r"]


def test_phase3_c_rehearsal (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""05_rehearsal.py exercises all six performance cues across a 24-bar rehearsal."""

	ns, out_file = _run_example("performing/05_rehearsal.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	events = _note_on_events(out_file)

	hat_counts = [
		sum(1 for tick, ch, note, _ in events if ch == 10 and note == 42 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(24)
	]
	snare_counts = [
		sum(1 for tick, ch, note, _ in events if ch == 10 and note == 38 and bar * bar_ticks <= tick < (bar + 1) * bar_ticks)
		for bar in range(24)
	]
	tom_bars = {
		tick // bar_ticks
		for tick, ch, note, _ in events
		if ch == 10 and note in (45, 47, 48, 50)
	}

	assert sum(1 for c in hat_counts if c == 0) >= 2
	assert any(c == 5 for c in snare_counts)
	assert any(c == 7 for c in snare_counts)
	assert len(tom_bars) == 1
	assert "drop" in ns["SECTION_TIMELINE"]
	assert "outro" in ns["SECTION_TIMELINE"]


def test_phase3_15_live_console_mocked (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""live_console.py starts live(), plays, and supports mute/unmute without restarting."""

	live_calls: typing.List[int] = []
	mute_states: typing.List[bool] = []

	def fake_live (self: subsequence.Composition, port: int = 5555) -> None:

		live_calls.append(port)

	def fake_play (self: subsequence.Composition) -> None:

		def toggle (p: object) -> None:

			cycle = getattr(p, "cycle", 0)
			if cycle == 1:
				self.mute("hats")
			elif cycle == 2:
				self.unmute("hats")
			else:
				return
			hats = next(p for p in self.live_info()["patterns"] if p["name"] == "hats")
			mute_states.append(hats["muted"])

		self.schedule(toggle, cycle_beats=4)
		self.render(bars=4, filename=str(tmp_path / "live_console.mid"), split_channels=False)

	monkeypatch.setattr(subsequence.Composition, "live", fake_live)
	monkeypatch.setattr(subsequence.Composition, "play", fake_play)

	path = EXAMPLES / "live-coding/live_console.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "__main__", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	assert live_calls
	assert mute_states == [True, False]


def test_phase4_01_output_device (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""output_device.py resolves a configurable wildcard MIDI output against fake devices."""

	path = EXAMPLES / "getting-started/output_device.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "output_device_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	assert ns["OUTPUT_DEVICE"]
	comp = ns["composition"]
	assert isinstance(comp, subsequence.Composition)
	out_file = tmp_path / "output_device.mid"
	comp.render(bars=4, filename=str(out_file), split_channels=False)
	assert _note_on_events(out_file)


def test_phase4_16_midi_clock (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""midi_clock.py provides separate send and follow modes with clock_output and clock_follow."""

	path = EXAMPLES / "synchronisation/midi_clock.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "midi_clock_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	sender = ns["build_sender"]()
	follower = ns["build_follower"]()

	assert sender._clock_output is True
	assert follower._clock_follow is True

	sender_mid = tmp_path / "sender.mid"
	sender.render(bars=2, filename=str(sender_mid), split_channels=False)
	assert _note_on_events(sender_mid)


def test_phase4_17_keyboard_arp (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""keyboard_arp.py maps CC 74 to velocity, arpeggiates held notes and stops arp on release."""

	path = EXAMPLES / "midi-and-external-modulation/keyboard_arp.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "keyboard_arp_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	comp = ns["composition"]
	assert comp._note_input is not None
	assert any(cfg.get("cc") == 74 for cfg in comp._cc_mappings)

	# Simulate press, CC 74 change and release via held_notes() during render.
	held: typing.List[int] = []

	def fake_held (self: subsequence.PatternBuilder) -> typing.List[int]:

		return list(held)

	monkeypatch.setattr(subsequence.PatternBuilder, "held_notes", fake_held)

	def simulate (p: object) -> None:

		cycle = getattr(p, "cycle", 0)
		if cycle == 0:
			held[:] = [64, 67, 71]
			comp.data["arp_velocity"] = 0.85
		elif cycle == 2:
			held.clear()

	comp.schedule(simulate, cycle_beats=4)
	out_file = tmp_path / "keyboard_arp.mid"
	comp.render(bars=4, filename=str(out_file), split_channels=False)

	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	events = _note_on_events(out_file)
	arp_bar1 = [n for t, ch, n, _ in events if ch == 1 and bar_ticks <= t < 2 * bar_ticks]
	arp_bar3 = [n for t, ch, n, _ in events if ch == 1 and 3 * bar_ticks <= t < 4 * bar_ticks]
	assert set(arp_bar1) >= {64, 67, 71}
	assert arp_bar3 == []


def test_phase4_18_mirrored_bass (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""mirrored_bass.py registers a second output with 20 ms latency and mirrors bass to it."""

	path = EXAMPLES / "midi-and-external-modulation/mirrored_bass.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "mirrored_bass_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	comp = ns["composition"]
	assert ns["SECOND_PORT"] == 1
	assert any(out.latency_ms == 20.0 for out in comp._additional_outputs)
	assert any(
		p_info.mirrors
		for p_info in comp._pending_patterns
		if p_info.builder_fn.__name__ == "bass"
	)

	out_file = tmp_path / "mirrored_bass.mid"
	comp.render(bars=4, filename=str(out_file), split_channels=False)
	assert _note_on_events(out_file)


def test_phase4_19_shared_definitions (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""08_shared_definitions.py loads field_kit.yaml and emits the expected MIDI values."""

	ns, out_file = _run_example("midi-and-external-modulation/08_shared_definitions.py", tmp_path, monkeypatch)
	defs = ns["KIT"]
	assert defs.notes["thud_kick"] == 36
	assert defs.notes["field_snare"] == 38
	assert defs.channels["kit"] == 10
	assert defs.cc["tone_cutoff"] == 74

	events = _note_on_events(out_file)
	ccs = _cc_events(out_file, control=74, channel=10)
	assert {n for _, ch, n, _ in events if ch == 10} >= {36, 38, 42}
	assert ccs


def test_phase4_20_osc_fill (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""osc_fill.py triggers a fill only when /radio/state is active."""

	path = EXAMPLES / "midi-and-external-modulation/osc_fill.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "osc_fill_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	comp = ns["composition"]
	handler = ns["handle_radio_state"]
	triggered: typing.List[str] = []

	def fake_trigger (*args: typing.Any, **kwargs: typing.Any) -> None:

		triggered.append("fill")

	monkeypatch.setattr(comp, "trigger", fake_trigger)
	handler("/radio/state", 0)
	handler("/radio/state", "idle")
	assert triggered == []
	handler("/radio/state", 1)
	handler("/radio/state", 1)
	assert triggered == ["fill"]
	handler("/radio/state", "off")
	handler("/radio/state", 1)
	assert triggered == ["fill", "fill"]


def test_phase5_21_live_recording (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""live_recording.py enables record=True with record_filename and captures notes and tempo."""

	path = EXAMPLES / "capturing-a-take/live_recording.py"
	ns: typing.Dict[str, typing.Any] = {"__name__": "live_recording_test", "__file__": str(path)}
	exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)		# noqa: S102

	comp = ns["composition"]
	assert comp._sequencer.recording is True
	assert comp._sequencer.record_filename

	out_file = tmp_path / "live_take.mid"
	comp.render(bars=4, filename=str(out_file), split_channels=False)
	assert _note_on_events(out_file)
	assert _tempo_map(out_file)


def test_phase5_d_selective_reroll (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""01_selective_reroll.py keeps locked drums identical while rerolling the melody channel."""

	_, take_a = _run_example("capturing-a-take/01_selective_reroll.py", tmp_path, monkeypatch)
	take_b = take_a.with_name("01_selective_reroll_take2.mid")

	events_a = _note_on_events(take_a)
	events_b = _note_on_events(take_b)

	drums_a = [(t, n, v) for t, ch, n, v in events_a if ch == 10]
	drums_b = [(t, n, v) for t, ch, n, v in events_b if ch == 10]
	mel_a = [(t, n, v) for t, ch, n, v in events_a if ch == 1]
	mel_b = [(t, n, v) for t, ch, n, v in events_b if ch == 1]

	assert drums_a and drums_a == drums_b
	assert mel_a and mel_b and mel_a != mel_b


def test_phase5_e_guide_composition (tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:

	"""03_guide_composition.py renders a 24-bar E minor arrangement with all required features."""

	ns, out_file = _run_example("getting-started/03_guide_composition.py", tmp_path, monkeypatch)
	midi = mido.MidiFile(str(out_file))
	bar_ticks = 4 * midi.ticks_per_beat
	events = _note_on_events(out_file)

	# 1. All four sections visited in order.
	timeline: typing.List[str] = ns["SECTION_TIMELINE"]
	for name in ("intro", "build", "drop", "outro"):
		assert name in timeline

	# 2. Pre-drop mute: bar 11 (last bar of build) has no closed hi-hats.
	pre_drop_hats = [t for t, ch, n, _ in events if ch == 10 and n == 42 and 11 * bar_ticks <= t < 12 * bar_ticks]
	assert pre_drop_hats == []

	# 3. Tempo changes: 120 -> 126 -> 120.
	tempos = [bpm for _, bpm in _tempo_map(out_file)]
	assert tempos[0] == pytest.approx(120.0, abs=0.2)
	assert max(tempos) == pytest.approx(126.0, abs=0.3)
	assert tempos[-1] == pytest.approx(120.0, abs=0.3)

	# 4. Continuous CC 74 curve on pad (ch 1) and weather lead (ch 4).
	assert _cc_events(out_file, control=74, channel=1)
	assert _cc_events(out_file, control=74, channel=4)

	# 5. All major voices emit notes: drums (10), pad (1), bass (2), melody (3), weather lead (4), motif (5).
	active_channels = {ch for _, ch, _, _ in events}
	assert {1, 2, 3, 4, 5, 10}.issubset(active_channels)




