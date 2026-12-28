"""Didactic example 06 - comp.transition fills and bar-granular mutes.

Focuses on ``Composition.transition()`` parameters:

- ``before``: Target section name (e.g. ``"chorus"``) or ``"*"`` for any
  change to a *different* section (repeated ``verse -> verse`` does NOT fire).
- ``fill``: Optional ``Motif`` played in the last bar before the boundary.
- ``channel``: Required MIDI channel when ``fill=`` is supplied.
- ``beat``: Starting beat inside that final bar (default ``0.0``).
- ``mute``: Optional list of pattern names muted approaching the boundary.
  Muting is **bar-granular**, so ``beats=3.0`` in 4/4 rounds up to 1 full bar.
- ``beats``: Approach window length in beats (defaults to ``self.bar_beats``).
- ``drum_note_map`` / ``device``: Optional drum map and output device.

Renders 16 bars to ``06_comp_transition.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
PAD_CHANNEL = 2
DRUM_MAP = {"kick": 36, "snare": 38, "tom": 45, "crash": 49}

composition = subsequence.Composition(bpm=122, key="G", scale="minor", seed=44)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("verse", 4, energy=0.55),
	subsequence.Section("chorus", 8, energy=0.9),
], at_end="loop")

composition.section_chords("verse", ["i", "VI", "III", "VII"])
composition.section_chords("chorus", ["i", "iv", "V", "i"])

# Validation contracts: fill/mute required, fill requires channel.
try:
	composition.transition(before="chorus")
except ValueError:
	pass
else:
	raise AssertionError("Expected transition() without fill/mute to raise ValueError")

try:
	composition.transition(before="chorus", fill=subsequence.Motif([], length=2.0))
except ValueError:
	pass
else:
	raise AssertionError("Expected transition(fill=...) without channel to raise ValueError")

CHORUS_FILL = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, "snare", velocity=96, duration=0.25),
		subsequence.MotifEvent(0.5, "snare", velocity=102, duration=0.25),
		subsequence.MotifEvent(1.0, "tom", velocity=108, duration=0.25),
		subsequence.MotifEvent(1.5, "crash", velocity=114, duration=0.5),
	],
	length=2.0,
)

ANY_FILL = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, "snare", velocity=84, duration=0.25),
		subsequence.MotifEvent(1.0, "tom", velocity=90, duration=0.25),
	],
	length=2.0,
)

# 1. Fill before chorus at beat 2.0 on channel 10.
composition.transition(
	before="chorus",
	fill=CHORUS_FILL,
	channel=DRUM_CHANNEL,
	beat=2.0,
	drum_note_map=DRUM_MAP,
)

# 2. Distinct fill before any *different* section (does not fire on verse -> verse).
composition.transition(
	before="*",
	fill=ANY_FILL,
	channel=DRUM_CHANNEL,
	beat=2.0,
	drum_note_map=DRUM_MAP,
)

# 3. Mute "pad" for 3.0 beats (rounds up to 1 full 4/4 bar) before chorus.
composition.transition(
	before="chorus",
	mute=["pad"],
	beats=3.0,
)

pad_bars: typing.List[int] = []


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Basic four-on-the-floor kick and backbeat snare."""

	p.note("kick", beat=0.0, velocity=100, duration=0.2)
	p.note("snare", beat=1.0, velocity=86, duration=0.2)
	p.note("kick", beat=2.0, velocity=98, duration=0.2)
	p.note("snare", beat=3.0, velocity=88, duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained pad muted on the bar immediately before chorus."""

	pad_bars.append(p.cycle)
	p.chord(chord, root=48, velocity=68, duration=3.8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	# Bar 7 (0-indexed) is the last bar of the second verse before chorus at bar 8.
	assert 7 not in pad_bars
	assert 8 in pad_bars
	print("pad played on bars:", pad_bars)
