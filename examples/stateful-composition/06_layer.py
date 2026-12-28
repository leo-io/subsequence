"""Didactic example 06 - comp.layer ordered multi-builder composition.

Focuses exclusively on ``composition.layer()``:

- ``comp.layer(*builder_fns, channel, beats=None, bars=None, steps=None,
  step_duration=None, ..., voice_leading=False)``: Runs each builder function
  in order against the same ``PatternBuilder`` on a single MIDI channel.
  Because all builders share the same ``p``, later builders see state written
  to ``p.data`` / ``p.memory`` and notes already placed by earlier builders.

Demonstrates:
1. Ordered execution: ``fn_a`` places a chord/motif and records its count in
   ``p.data["layer_a_notes"]``; ``fn_b`` reads that count and adds a response.
2. Equivalent timing declarations: ``beats=4`` vs ``steps=16, step_duration=0.25``.
3. ``voice_leading=False`` vs ``voice_leading=True`` on layered chord voicings.

Renders 16 bars to ``06_layer.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LAYER_BEATS_CHANNEL = 1
LAYER_STEPS_CHANNEL = 2

CHORDS: typing.List[typing.List[int]] = [
	[60, 64, 67],  # C major
	[57, 60, 64],  # A minor
	[53, 57, 60],  # F major
	[55, 59, 62],  # G major
]

order_log: typing.List[str] = []

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)


def chord_foundation (p: subsequence.PatternBuilder) -> None:

	"""First builder: place the bar's triad and publish metadata to p.data."""

	chord_pitches = CHORDS[p.cycle % len(CHORDS)]
	p.chord(chord_pitches, beat=0.0, duration=3.5, velocity=74)
	p.data["layer_a_pitches"] = list(chord_pitches)
	p.memory["a_runs"] = p.memory.get("a_runs", 0) + 1
	order_log.append("a")


def top_line_response (p: subsequence.PatternBuilder) -> None:

	"""Second builder: read chord pitches written by chord_foundation."""

	assert "layer_a_pitches" in p.data
	top = p.data["layer_a_pitches"][-1]
	p.note(top + 12, beat=1.0, duration=0.5, velocity=90)
	p.note(top + 7, beat=2.5, duration=1.0, velocity=82)
	order_log.append("b")


def step_accent_a (p: subsequence.PatternBuilder) -> None:

	"""First step-mode builder: place root pulse."""

	chord_pitches = CHORDS[p.cycle % len(CHORDS)]
	p.chord(chord_pitches, beat=0.0, duration=1.5, velocity=68)
	p.data["step_root"] = chord_pitches[0]


def step_accent_b (p: subsequence.PatternBuilder) -> None:

	"""Second step-mode builder: place fifth off the root written by step_accent_a."""

	root = p.data["step_root"]
	p.note(root - 12, beat=2.0, duration=1.5, velocity=84)


# Equivalent 4-beat duration declared with beats=4 and voice_leading=False.
composition.layer(
	chord_foundation,
	top_line_response,
	channel=LAYER_BEATS_CHANNEL,
	beats=4,
	voice_leading=False,
)

# Equivalent 4-beat duration declared with steps=16, step_duration=0.25 and voice_leading=True.
composition.layer(
	step_accent_a,
	step_accent_b,
	channel=LAYER_STEPS_CHANNEL,
	steps=16,
	step_duration=0.25,
	voice_leading=True,
)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# Verify strict ordered execution: every 'a' is immediately followed by 'b'.
	assert len(order_log) >= 32 and len(order_log) % 2 == 0
	for i in range(0, len(order_log), 2):
		assert order_log[i] == "a" and order_log[i + 1] == "b"

	print(f"Verified {len(order_log) // 2} ordered layer builds (a -> b).")
