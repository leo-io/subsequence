"""Guide example 09 - live lead driven by Open-Meteo over the standard library.

Replaces the recorded observations in ``01_recorded_weather.py`` with a
scheduled HTTP request using ``urllib.request`` and an explicit timeout. On
timeout or network failure, the last valid reading is retained without
stopping playback.

Run: ``uv run python examples/external-data/live_weather.py``
Inputs: optional outbound HTTPS access to ``api.open-meteo.com``.
Expected output: plays an E minor lead whose pitch tracks temperature and
whose CC 74 filter cutoff tracks wind speed, backed by a gentle bass pulse.
"""

import json
import logging
import typing
import urllib.request

import subsequence
import subsequence.easing
from subsequence import sequence_utils as su

OPEN_METEO_URL = (
	"https://api.open-meteo.com/v1/forecast"
	"?latitude=51.5074&longitude=-0.1278&current=temperature_2m,wind_speed_10m"
)
REQUEST_TIMEOUT = 5.0
WINDOW_BARS = 4

latest_reading: typing.Dict[str, float] = {
	"temperature_2m": 14.0,
	"wind_speed_10m": 12.0,
}

temperature = subsequence.easing.EasedValue(initial=su.scale_clamp(latest_reading["temperature_2m"], 0.0, 35.0))
wind = subsequence.easing.EasedValue(initial=su.scale_clamp(latest_reading["wind_speed_10m"], 0.0, 40.0))
LEAD_SCALE = subsequence.scale_notes("E", "minor", low=64, high=88)

composition = subsequence.Composition(bpm=118, key="E", scale="minor")
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


def fetch_weather (p: typing.Any) -> None:

	"""Request current Open-Meteo conditions with a timeout; keep last reading on error."""

	try:
		request = urllib.request.Request(OPEN_METEO_URL, headers={"User-Agent": "subsequence-example/1.0"})
		with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
			payload = json.loads(response.read().decode("utf-8"))
		current = payload["current"]
		temp_c = float(current["temperature_2m"])
		wind_kmh = float(current["wind_speed_10m"])
	except Exception as exc:
		logging.info("Open-Meteo fetch skipped (keeping last valid reading): %s", exc)
		temperature.update(temperature.current)
		wind.update(wind.current)
		return

	latest_reading["temperature_2m"] = temp_c
	latest_reading["wind_speed_10m"] = wind_kmh
	temperature.update(su.scale_clamp(temp_c, 0.0, 35.0))
	wind.update(su.scale_clamp(wind_kmh, 0.0, 40.0))


composition.schedule(fetch_weather, cycle_beats=16)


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

	"""Provide a steady harmonic anchor while weather updates run in the background."""

	p.note(chord.bass_note(40), beat=0.0, velocity=(76, 86), duration=2.5)


if __name__ == "__main__":

	logging.basicConfig(level=logging.INFO)
	composition.play()
