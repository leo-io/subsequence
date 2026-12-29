"""Guide example 20 - triggering a quantised tom fill from incoming OSC.

Maps incoming ``/radio/state`` messages with ``composition.osc_map()`` to
the one-bar quantised tom fill from ``performing/03_quantised_fill.py``. Only
active states (truthy values other than ``0`` or ``"idle"``/``"off"``)
trigger a fill.

Run: ``uv run python examples/midi-and-external-modulation/osc_fill.py``
Inputs: optional OSC messages sent to ``/radio/state``.
Expected output: plays a steady E minor drum groove and queues a one-bar tom
fill whenever ``/radio/state`` transitions to an active state.
"""

import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

composition = subsequence.Composition(bpm=120, key="E", scale="minor")
composition.osc()
radio_active = False


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def groove (p: subsequence.PatternBuilder) -> None:

	"""Steady kick and closed-hat groove backing incoming OSC triggers."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.1)


def tom_fill (p: subsequence.PatternBuilder) -> None:

	"""One-bar descending tom fill triggered by an active /radio/state message."""

	p.sequence(
		steps=[0, 2, 4, 6, 8, 10, 12, 14],
		pitches=["high_tom", "high_tom", "high_mid_tom", "high_mid_tom", "low_mid_tom", "low_mid_tom", "low_tom", "low_tom"],
		grid=16,
		velocities=(82, 104),
		durations=0.2,
	)


def _is_active (value: typing.Any) -> bool:

	"""Return True for active radio states and False for idle/inactive values."""

	if isinstance(value, str):
		return value.strip().lower() not in ("", "0", "false", "idle", "off", "inactive")
	return bool(value)


def handle_radio_state (address: str, *args: typing.Any) -> None:

	"""Queue a one-bar tom fill when the radio becomes active."""

	global radio_active
	if not args:
		return

	was_active = radio_active
	radio_active = _is_active(args[0])
	if radio_active and not was_active:
		composition.trigger(tom_fill, channel=10, beats=4, quantize=4, drum_note_map=gm_drums.GM_DRUM_MAP)


composition.osc_map("/radio/state", handle_radio_state)


if __name__ == "__main__":

	print("Listening for OSC /radio/state messages to trigger a quantised tom fill.")
	composition.play()
