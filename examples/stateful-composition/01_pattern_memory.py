"""Didactic example 01 - p.memory pattern-local persistence across rebuilds.

Focuses exclusively on ``PatternBuilder.memory``:

- ``p.memory``: A ``Dict[str, Any]`` owned by each running pattern instance.
  Values written on one cycle remain available on the next rebuild of that
  same pattern, but are strictly isolated from every other pattern - even
  when two patterns use the exact same dictionary keys (``"count"`` and
  ``"prev_pitch"``).

Two patterns on separate MIDI channels both track ``p.memory["count"]`` and
``p.memory["prev_pitch"]`` across 16 bars. Assertions verify that each pattern
sees only its own counter and previous pitch, never the other's values.

Renders 16 bars to ``01_pattern_memory.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

LEAD_SCALE = [60, 62, 63, 65, 67, 68, 70, 72]
BASS_SCALE = [36, 39, 41, 43, 46, 48]

observed_lead: typing.List[typing.Tuple[int, int]] = []
observed_bass: typing.List[typing.Tuple[int, int]] = []

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Increment pattern-local count and walk upward using p.memory."""

	count = p.memory.get("count", 0)
	prev_pitch = p.memory.get("prev_pitch")

	if prev_pitch is not None:
		assert prev_pitch in LEAD_SCALE, f"lead saw foreign pitch {prev_pitch}"
		assert count == p.cycle, f"lead count {count} != cycle {p.cycle}"

	pitch = LEAD_SCALE[count % len(LEAD_SCALE)]
	p.memory["count"] = count + 1
	p.memory["prev_pitch"] = pitch
	observed_lead.append((p.memory["count"], pitch))

	p.note(pitch, beat=0.0, duration=1.5, velocity=86)
	p.note(pitch + 3, beat=2.0, duration=1.25, velocity=74)


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Use the exact same p.memory keys independently of lead."""

	count = p.memory.get("count", 0)
	prev_pitch = p.memory.get("prev_pitch")

	if prev_pitch is not None:
		assert prev_pitch in BASS_SCALE, f"bass saw foreign pitch {prev_pitch}"
		assert count == p.cycle, f"bass count {count} != cycle {p.cycle}"

	pitch = BASS_SCALE[count % len(BASS_SCALE)]
	p.memory["count"] = count + 1
	p.memory["prev_pitch"] = pitch
	observed_bass.append((p.memory["count"], pitch))

	p.note(pitch, beat=0.0, duration=3.5, velocity=92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert len(observed_lead) >= 16
	assert len(observed_bass) >= 16
	assert observed_lead[15][0] == 16
	assert observed_bass[15][0] == 16
	assert all(p in LEAD_SCALE for _, p in observed_lead)
	assert all(p in BASS_SCALE for _, p in observed_bass)

	print(f"lead bar 16 memory: count={observed_lead[15][0]}, prev_pitch={observed_lead[15][1]}")
	print(f"bass bar 16 memory: count={observed_bass[15][0]}, prev_pitch={observed_bass[15][1]}")
