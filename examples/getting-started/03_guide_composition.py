"""Guide exercise E - complete 24-bar E minor guide composition.

Integrates the techniques developed across the guide into a single standalone
24-bar arrangement at 120 BPM (4 intro, 8 build, 8 drop, 4 outro):

- Swung drums with rotating closed hi-hats and a pre-drop mute on bar 12.
- Section-driven tempo arc: 120 -> 126 BPM over build, returning to 120 in outro.
- Functional E minor harmony (``Em7 - Cmaj7 - Am7 - B7``).
- Adaptive bass driven by pre-groove drum syncopation in ``p.data``.
- Sustained chord pad with continuous CC 74 filter ramp (no bar-line reset).
- Stateful Narmour melody using ``MelodicState``.
- Call-and-response answered motif using ``Motif``.
- Offline weather lead driven by attributed recorded Open-Meteo readings.

Run: ``uv run python examples/getting-started/03_guide_composition.py``
Inputs: none.
Expected output: renders 24 deterministic bars to ``03_guide_composition.mid``
and prints the visited section timeline.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums
import subsequence.easing
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
GRID = 16
SWING_GROOVE = subsequence.Groove.swing(percent=57)
SECTION_TIMELINE: typing.List[str] = []

# Recorded Open-Meteo sample readings (https://open-meteo.com/) for offline replay.
WEATHER_READINGS: typing.Tuple[typing.Dict[str, float], ...] = (
	{"temperature_2m": 10.0, "wind_speed_10m": 8.0},
	{"temperature_2m": 16.0, "wind_speed_10m": 20.0},
	{"temperature_2m": 23.0, "wind_speed_10m": 31.0},
	{"temperature_2m": 12.5, "wind_speed_10m": 13.0},
)
temp_eased = subsequence.easing.EasedValue(initial=su.scale_clamp(WEATHER_READINGS[0]["temperature_2m"], 0.0, 35.0))
wind_eased = subsequence.easing.EasedValue(initial=su.scale_clamp(WEATHER_READINGS[0]["wind_speed_10m"], 0.0, 40.0))
weather_index = 0

LEAD_SCALE = subsequence.scale_notes("E", "minor", low=64, high=88)
CALL_MOTIF = subsequence.motif(
	degrees=[1, 3, 5, 4],
	beats=[0.0, 0.5, 1.0, 1.75],
	durations=[0.4, 0.4, 0.6, 0.5],
)
ANSWER_MOTIF = CALL_MOTIF.invert()
melodic_state = subsequence.MelodicState(key="E", mode="minor", low=60, high=84)

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)
composition.form(
	sections=[
		subsequence.Section("intro", bars=4),
		subsequence.Section("build", bars=8),
		subsequence.Section("drop", bars=8),
		subsequence.Section("outro", bars=4),
	],
)
composition.conductor.line(name="pad_cutoff", start_val=24.0, end_val=124.0, duration_beats=48.0, start_beat=0.0, loop=False)


def handle_section (section: typing.Optional[subsequence.Section]) -> None:

	"""Ramp tempo up across the build and relax back to 120 BPM in the outro."""

	if section is None:
		return

	if section.name == "build":
		composition.target_bpm(126, bars=8, shape="linear")
	elif section.name == "outro":
		composition.target_bpm(120, bars=4, shape="linear")


composition.on_section(handle_section)


def advance_weather (p: typing.Any) -> None:

	"""Step through recorded Open-Meteo readings every 16 beats."""

	global weather_index
	reading = WEATHER_READINGS[weather_index % len(WEATHER_READINGS)]
	weather_index += 1
	temp_eased.update(su.scale_clamp(reading["temperature_2m"], 0.0, 35.0))
	wind_eased.update(su.scale_clamp(reading["wind_speed_10m"], 0.0, 40.0))


composition.schedule(advance_weather, cycle_beats=16)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Swung drum groove storing pre-groove syncopation for adaptive bass."""

	section_name = p.section.name if p.section else "intro"
	SECTION_TIMELINE.append(section_name)

	if section_name == "drop":
		kick_steps = [0, 4, 8, 12] if p.cycle % 2 == 0 else [1, 3, 6, 9, 11, 14]
	elif section_name == "build":
		kick_steps = [0, 4, 8, 12]
	else:
		kick_steps = [0, 8]

	p.hit_steps("kick_1", kick_steps, grid=GRID, velocity=(94, 108), duration=0.2)
	if section_name in ("build", "drop"):
		p.euclidean("snare_1", 5 if section_name == "build" else 7, velocity=(74, 92), duration=0.14)

	pulses_per_step = (p.bar_beats * 960) / GRID
	grid_steps = sorted({round(note.position / pulses_per_step) % GRID for note in p.placed()})
	p.data["drum_syncopation"] = su.syncopation(grid_steps, GRID)

	p.groove(SWING_GROOVE)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Rotating closed hats with a deliberate pre-drop mute on bar 12 (cycle 11)."""

	if p.cycle == 11:
		return

	p.hit_steps("hi_hat_closed", [0, 2, 4, 6, 8, 10, 12, 14], grid=GRID, velocity=(54, 72), duration=0.09)
	p.rotate(p.cycle % 4, grid=GRID)
	p.groove(SWING_GROOVE)


@composition.pattern(channel=1, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained pad with a continuous CC 74 filter sweep across bar boundaries."""

	p.chord(chord, root=64, count=4, velocity=(60, 74), legato=0.98)
	start_cutoff = round(p.signal("pad_cutoff"))
	end_cutoff = round(p.conductor.get("pad_cutoff", p.start_beat + p.bar_beats))
	p.cc_ramp(74, start_cutoff, end_cutoff, beat_start=0.0, beat_end=p.bar_beats, resolution=2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Adaptive bass thinning out whenever drum syncopation exceeds 0.5."""

	score = float(p.data.get("drum_syncopation", 0.0))
	root = chord.bass_note(40)
	fifth = root + 7

	if score > 0.5:
		p.note(root, beat=0.0, velocity=(82, 92), duration=1.5)
		p.note(fifth, beat=2.0, velocity=(74, 86), duration=1.0)
	else:
		p.sequence(steps=range(0, 16, 2), pitches=[root, root, fifth, root], grid=GRID, velocities=(80, 94), durations=0.35)


@composition.pattern(channel=3, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Stateful Narmour melody evolving continuously across bar boundaries."""

	p.melody(melodic_state, spacing=0.5, velocity=(68, 92), duration=0.35, chord_tones=chord.tones(root=64, count=4))


@composition.pattern(channel=4, beats=4)
def weather_lead (p: subsequence.PatternBuilder) -> None:

	"""Offline weather-driven lead modulating pitch and CC 74 independently."""

	progress = (p.cycle % 4) / 4
	temp_norm = temp_eased.get(progress)
	wind_norm = wind_eased.get(progress)
	index = min(len(LEAD_SCALE) - 1, round(temp_norm * (len(LEAD_SCALE) - 1)))
	pitch = LEAD_SCALE[index]
	cutoff = round(32 + wind_norm * 90)

	p.sequence(steps=[0, 4, 8, 12], pitches=[pitch], grid=GRID, velocities=(64, 82), durations=0.55)
	p.cc(74, cutoff, beat=0.0)


@composition.pattern(channel=5, beats=4)
def motif_voice (p: subsequence.PatternBuilder) -> None:

	"""Call-and-response motif alternating statement and inversion."""

	phrase = CALL_MOTIF if p.cycle % 2 == 0 else ANSWER_MOTIF
	p.motif(phrase, beat=0.0, root=76, velocity=(70, 88))


if __name__ == "__main__":

	composition.render(bars=24, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 24-bar guide composition to {OUTPUT_MIDI}")
	print(f"Sections: {SECTION_TIMELINE[:24]}")
