"""Didactic example 01 - p.memory pattern-local persistence across rebuilds.

Demonstrates ``PatternBuilder.memory`` keeping per-pattern state strictly
isolated across rebuilds. Each walk resumes from its own last scale
position using the same "index" key.

Renders 16 bars to ``01_pattern_memory.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

LEAD_SCALE = subsequence.scale_notes("C", "minor", low=60, high=72)
BASS_SCALE = subsequence.scale_notes("C", "minor_pentatonic", low=36, high=48)

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Carry the last step of a two-note walk into the next bar."""

	start, end = su.random_walk(2, low=0, high=len(LEAD_SCALE) - 1, step=2, rng=p.rng, start=p.memory.get("index"))
	p.memory["index"] = end
	p.note(LEAD_SCALE[start], beat=0.0, duration=1.5, velocity=(74, 90))
	p.note(LEAD_SCALE[end], beat=2.0, duration=1.25, velocity=(62, 78))


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Move more slowly, keeping an independent index in the pentatonic scale."""

	start, end = su.random_walk(2, low=0, high=len(BASS_SCALE) - 1, step=1, rng=p.rng, start=p.memory.get("index"))
	p.memory["index"] = end
	p.note(BASS_SCALE[start], beat=0.0, duration=3.3, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
