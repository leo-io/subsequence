"""Didactic example 07 - comp.set_bpm and comp.target_bpm tempo ramps.

Focuses on immediate and ramped tempo changes on ``Composition``:

- ``comp.set_bpm(bpm)``: Immediate tempo change to ``bpm``.
- ``comp.target_bpm(bpm, bars, shape="linear")``: Smooth tempo ramp over
  ``bars`` bars using one of the built-in easing shapes:
  ``linear``, ``ease_in``, ``ease_out``, ``ease_in_out``, ``exponential``,
  ``logarithmic``, ``s_curve``.

Demonstrates:
1. Instant jump via ``comp.set_bpm(140)`` at bar 5 (zero-based ``p.bar == 4``).
2. 4-bar accelerando to ``160`` BPM using ``shape="ease_in_out"`` at bar 9
   (``p.bar == 8``).
3. 4-bar ritardando back to ``100`` BPM using ``shape="s_curve"`` at bar 13
   (``p.bar == 12``).

Renders 16 bars to ``07_comp_set_bpm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1

composition = subsequence.Composition(bpm=100, time_signature=(4, 4), seed=42)

scheduled_events: list[tuple[int, str]] = []


@composition.pattern(channel=CHANNEL, bars=1)
def tempo_pulse (p: subsequence.PatternBuilder) -> None:

	"""Drive a steady quarter-note pulse while scheduling instant and ramped tempo changes."""

	if p.bar == 4:
		composition.set_bpm(140)
		scheduled_events.append((p.bar, "set_bpm:140"))
	elif p.bar == 8:
		composition.target_bpm(160, bars=4, shape="ease_in_out")
		scheduled_events.append((p.bar, "target_bpm:160:ease_in_out"))
	elif p.bar == 12:
		composition.target_bpm(100, bars=4, shape="s_curve")
		scheduled_events.append((p.bar, "target_bpm:100:s_curve"))

	for beat in range(4):
		pitch = 72 if beat == 0 else 60
		velocity = 100 if beat == 0 else 74
		p.note(pitch, beat=float(beat), duration=0.35, velocity=velocity)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert (4, "set_bpm:140") in scheduled_events
	assert (8, "target_bpm:160:ease_in_out") in scheduled_events
	assert (12, "target_bpm:100:s_curve") in scheduled_events
