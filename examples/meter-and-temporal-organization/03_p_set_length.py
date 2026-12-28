"""Didactic example 03 - p.set_length beats mode versus steps mode.

Focuses on ``PatternBuilder.set_length(length=None, *, steps=None)``:

- ``length``: New pattern duration in quarter-note beats (beats mode). Retains
  ``p.grid`` and rescales ``p.step_beats`` to ``length / p.grid``.
- ``steps``: Keyword-only new step count (steps mode). Retains ``p.step_beats``
  and rescales pattern length to ``steps * p.step_beats``.

Alternates between the two modes on every other rebuild (``p.cycle % 2``):
- Even cycles: ``p.set_length(3.0)`` keeps ``p.grid == 16`` and squeezes each
  step to ``3.0 / 16`` (``0.1875``) beats.
- Odd cycles: ``p.set_length(steps=12)`` keeps ``p.step_beats == 0.25`` and
  shortens the pattern to ``3.0`` beats.

Also asserts the documented ``ValueError`` validation rules (both/neither,
``steps < 1``, non-int ``steps``, ``length <= 0``).

Renders 16 bars to ``03_p_set_length.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), seed=42)

mode_log: list[tuple[int, str, int, float]] = []
validation_checked = False


@composition.pattern(channel=CHANNEL, steps=16, step_duration=0.25)
def alternating_length (p: subsequence.PatternBuilder) -> None:

	"""Alternate between beats mode (set_length(3.0)) and steps mode (set_length(steps=12))."""

	global validation_checked

	if not validation_checked:
		validation_checked = True
		for bad_call in (
			lambda: p.set_length(),
			lambda: p.set_length(3.0, steps=12),
			lambda: p.set_length(steps=0),
			lambda: p.set_length(steps=12.5),  # type: ignore[arg-type]
			lambda: p.set_length(0.0),
			lambda: p.set_length(-2.0),
		):
			try:
				bad_call()
			except ValueError:
				pass
			else:
				raise AssertionError("Expected ValueError from invalid set_length call")

	if p.cycle % 2 == 0:
		# Reset to 16 steps before beats mode so p.grid == 16 even after an odd cycle.
		p.set_length(steps=16)
		# Beats mode: retains p.grid == 16, squeezes step_beats to 3/16.
		p.set_length(3.0)
		assert p.grid == 16
		assert abs(p.step_beats - (3.0 / 16.0)) < 1e-9
		mode_log.append((p.cycle, "beats", p.grid, p.step_beats))
	else:
		# Steps mode: retains step_beats == 0.25, shortens bar to 12 * 0.25 = 3.0.
		p.set_length(steps=12)
		assert p.grid == 12
		assert abs(p.step_beats - 0.25) < 1e-9
		mode_log.append((p.cycle, "steps", p.grid, p.step_beats))

	for step in range(0, p.grid, 4):
		pitch = 67 if step == 0 else 60
		velocity = 96 if step == 0 else 72
		p.note(pitch, beat=step * p.step_beats, duration=p.step_beats * 0.8, velocity=velocity)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert validation_checked
	assert any(entry[1] == "beats" for entry in mode_log)
	assert any(entry[1] == "steps" for entry in mode_log)
