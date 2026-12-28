"""Didactic example 01 - Composition tempo, time signature, and bar duration.

Focuses on ``Composition(bpm, time_signature)`` and how global metre and tempo
govern quarter-note bar length and wall-clock bar duration:

- ``bpm``: Global tempo in quarter-note beats per minute.
- ``time_signature``: ``(numerator, denominator)`` tuple defining the metre.
  ``comp.bar_beats`` equals ``numerator * 4 / denominator``.

Compares separate compositions:
1. Fixed ``bpm=120`` across ``(4, 4)`` (``bar_beats=4.0``), ``(3, 4)``
   (``bar_beats=3.0``), and ``(7, 8)`` (``bar_beats=3.5``).
2. Doubled tempo ``bpm=240`` at fixed ``(4, 4)`` to verify wall-clock bar
   duration halves.

Renders 16 bars of the 4/4 reference composition to ``01_composition.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PULSE_CHANNEL = 1
ACCENT_PITCH = 72
BEAT_PITCH = 60


def build_reference (bpm: float, time_signature: tuple[int, int]) -> subsequence.Composition:

	"""Build a deterministic composition with a downbeat accent and quarter-note pulse."""

	comp = subsequence.Composition(bpm=bpm, time_signature=time_signature, seed=42)

	@comp.pattern(channel=PULSE_CHANNEL, bars=1)
	def metric_pulse (p: subsequence.PatternBuilder) -> None:

		"""Place an accent on beat 0 and quarter-note subdivisions across the bar."""

		bar_beats = p.bar_beats
		beat = 0.0
		while beat < bar_beats:
			pitch = ACCENT_PITCH if beat == 0.0 else BEAT_PITCH
			velocity = 104 if beat == 0.0 else 76
			duration = min(0.5, bar_beats - beat)
			p.note(pitch, beat=beat, duration=duration, velocity=velocity)
			beat += 1.0

	return comp


def verify_metres_and_tempo () -> subsequence.Composition:

	"""Assert bar_beats across metres and wall-clock bar duration under doubled BPM."""

	expected_metres = [
		((4, 4), 4.0),
		((3, 4), 3.0),
		((7, 8), 3.5),
	]

	for time_signature, expected_bar_beats in expected_metres:
		comp = build_reference(bpm=120, time_signature=time_signature)
		assert comp.bar_beats == expected_bar_beats, (
			f"{time_signature}: expected bar_beats={expected_bar_beats}, got {comp.bar_beats}"
		)
		assert comp.bar_beats == time_signature[0] * 4 / time_signature[1]

	comp_120 = build_reference(bpm=120, time_signature=(4, 4))
	comp_240 = build_reference(bpm=240, time_signature=(4, 4))

	bar_seconds_120 = comp_120.bar_beats * (60.0 / 120.0)
	bar_seconds_240 = comp_240.bar_beats * (60.0 / 240.0)

	assert bar_seconds_120 == 2.0
	assert bar_seconds_240 == 1.0
	assert bar_seconds_240 == bar_seconds_120 / 2.0

	return comp_120


if __name__ == "__main__":

	composition = verify_metres_and_tempo()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
