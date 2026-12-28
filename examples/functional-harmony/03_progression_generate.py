"""Didactic example 03 - Progression.generate constrained harmonic walks.

Holds ``style="functional_major"``, ``bars=8``, ``beats=4.0``, and ``seed=42``
fixed across passes to isolate each constraint parameter on
``Progression.generate()``:

- ``style``: Built-in chord graph name (``"functional_major"``).
- ``bars`` and ``beats``: Number of generated bars (``8``) and beats per bar
  (``4.0``).
- ``key`` and ``scale``: Tonal centre and scale for resolving chords.
- ``pins``: 1-based slot overrides (``{1: "I", 5: "IV"}``).
- ``end``: Required final chord symbol or Roman numeral (``"I"``).
- ``avoid``: Excluded chords or Roman numerals (``["vi", "iii"]``).
- ``cadence``: Final cadence flavour (``"strong"``) compatible without a
  conflicting ``end`` or final pin.
- ``seed`` vs ``rng``: Repeating ``seed=42`` reproduces the identical walk,
  whereas passing an advancing ``random.Random(42)`` stream yields distinct
  walks across consecutive calls and takes precedence over ``seed``.

Renders 16 bars to ``03_progression_generate.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

COMMON_KWARGS = {
	"style": "functional_major",
	"bars": 8,
	"beats": 4.0,
	"key": "C",
	"scale": "ionian",
}

# 1) Unconstrained walk.
unconstrained = subsequence.Progression.generate(**COMMON_KWARGS, seed=42)

# 2) Pinned 1-based slots.
pinned = subsequence.Progression.generate(
	**COMMON_KWARGS,
	pins={1: "I", 5: "IV"},
	seed=42,
)
assert pinned.spans[0].chord.name() == "C"
assert pinned.spans[4].chord.name() == "F"

# 3) Fixed ending chord.
ended = subsequence.Progression.generate(
	**COMMON_KWARGS,
	end="I",
	seed=42,
)
assert ended.spans[-1].chord.name() == "C"

# 4) Excluded chords.
avoided = subsequence.Progression.generate(
	**COMMON_KWARGS,
	avoid=["vi", "iii"],
	seed=42,
)
for span in avoided.spans:
	assert span.chord.name() not in ("Am", "Em")

# 5) Strong cadence without conflicting end or final pin.
cadenced = subsequence.Progression.generate(
	**COMMON_KWARGS,
	cadence="strong",
	seed=42,
)
assert len(cadenced.spans) == 8

# 6) Repeated seed=42 vs advancing random.Random(42) stream (rng takes precedence).
repeat_a = subsequence.Progression.generate(**COMMON_KWARGS, seed=42)
repeat_b = subsequence.Progression.generate(**COMMON_KWARGS, seed=42)
assert repeat_a.spans == repeat_b.spans

stream = random.Random(42)
stream_a = subsequence.Progression.generate(**COMMON_KWARGS, seed=999, rng=stream)
stream_b = subsequence.Progression.generate(**COMMON_KWARGS, seed=999, rng=stream)
assert stream_a.spans == repeat_a.spans
assert stream_a.spans != stream_b.spans

# Unsatisfiable constraint raises ValueError.
try:
	subsequence.Progression.generate(
		**COMMON_KWARGS,
		pins={8: "I"},
		end="IV",
		seed=42,
	)
	raise AssertionError("Expected ValueError for conflicting pin and end")
except ValueError:
	pass

# Combine two 8-bar walks (pinned + strong cadence) for a 16-bar render.
full_progression = subsequence.Progression(pinned.spans + cadenced.spans)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=full_progression, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained chords following the two constrained 8-bar walks."""

	p.chord(chord.tones(root=60, count=4), velocity=76, duration=3.6)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Quarter-note root pulses anchoring each bar."""

	root = chord.tones(root=36, count=1)[0]
	for beat in (0.0, 2.0):
		p.note(root, beat=beat, velocity=88, duration=1.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
