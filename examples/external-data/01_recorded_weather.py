"""Guide example 08 - deterministic lead driven by recorded Open-Meteo readings.

Cycles through four attributed Open-Meteo weather readings every 16 beats and
smooths temperature and wind speed with ``EasedValue``. Lead pitch responds
to temperature while CC 74 responds independently to wind speed.

Attribution: sample weather values represent typical Open-Meteo hourly output
(https://open-meteo.com/) for reproducible offline demonstration.

Run: ``uv run python examples/external-data/01_recorded_weather.py``
Inputs: none.
Expected output: renders 16 deterministic bars to ``01_recorded_weather.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.easing
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
WINDOW_BARS = 4

RECORDED_READINGS: typing.Tuple[typing.Dict[str, float], ...] = (
	{"temperature_2m": 8.0, "wind_speed_10m": 6.0},
	{"temperature_2m": 15.5, "wind_speed_10m": 18.0},
	{"temperature_2m": 24.0, "wind_speed_10m": 32.0},
	{"temperature_2m": 12.0, "wind_speed_10m": 14.0},
)

temperature = subsequence.easing.EasedValue(initial=su.scale_clamp(RECORDED_READINGS[0]["temperature_2m"], 0.0, 35.0))
wind = subsequence.easing.EasedValue(initial=su.scale_clamp(RECORDED_READINGS[0]["wind_speed_10m"], 0.0, 40.0))
LEAD_SCALE = subsequence.scale_notes("E", "minor", low=64, high=88)

reading_index = 0
composition = subsequence.Composition(bpm=118, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


def advance_weather (p: typing.Any) -> None:

	"""Cycle to the next recorded Open-Meteo observation every 16 beats."""

	global reading_index
	reading = RECORDED_READINGS[reading_index % len(RECORDED_READINGS)]
	reading_index += 1
	temperature.update(su.scale_clamp(reading["temperature_2m"], 0.0, 35.0))
	wind.update(su.scale_clamp(reading["wind_speed_10m"], 0.0, 40.0))


composition.schedule(advance_weather, cycle_beats=16)


@composition.pattern(channel=1, beats=4)
def weather_lead (p: subsequence.PatternBuilder) -> None:

	"""Map eased temperature to lead pitch and eased wind speed to CC 74."""

	progress = (p.cycle % WINDOW_BARS) / WINDOW_BARS
	temp_norm = temperature.get(progress)
	wind_norm = wind.get(progress)

	index = min(len(LEAD_SCALE) - 1, round(temp_norm * (len(LEAD_SCALE) - 1)))
	pitch = LEAD_SCALE[index]
	cutoff = round(30 + wind_norm * 90)

	p.sequence(steps=[0, 4, 8, 12], pitches=[pitch], grid=16, velocities=(74, 88), durations=0.55)
	p.cc(74, cutoff, beat=0.0)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Provide a gentle harmonic anchor beneath the weather lead."""

	p.note(chord.bass_note(40), beat=0.0, velocity=(76, 86), duration=2.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 16 deterministic bars from recorded Open-Meteo readings to {OUTPUT_MIDI}")
