"""Didactic example 04 - p.progression pattern-local chord timelines.

Focuses on ``PatternBuilder.progression()`` and its parameters:

- ``source``: Explicit chord list (``["Dm7", "G7", "Cmaj7"]``) or built-in
  style name (``"functional_major"``).
- ``harmonic_rhythm``: Scalar ``4.0``, cyclic list ``[4.0, 2.0, 2.0]``, or
  ``between(2.0, 4.0, step=2.0)``.
- ``key``: Key name for style generation and key-relative elements (``"C"``).
- ``seed``: Fixes the realisation so repeated calls produce identical events.
- ``rng``: Advancing ``random.Random`` stream (overrides ``seed=``).

``p.progression()`` returns a realised ``Progression`` and does NOT place
MIDI notes by itself - each pattern iterates ``prog.events()`` and calls
``p.chord(...)`` explicitly.

Renders 16 bars to ``04_p_progression.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

EXPLICIT_CHANNEL = 1
STYLE_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=40)
style_rng = random.Random(99)


@composition.pattern(channel=EXPLICIT_CHANNEL, beats=16)
def explicit_progression_part (p: subsequence.PatternBuilder) -> None:

	"""Compare scalar, cyclic, and stepped harmonic rhythms on explicit chords."""

	source = ["Dm7", "G7", "Cmaj7"]
	phase = p.cycle % 3

	if phase == 0:
		prog = p.progression(source, harmonic_rhythm=4.0, seed=7)
	elif phase == 1:
		prog = p.progression(source, harmonic_rhythm=[4.0, 2.0, 2.0], seed=7)
	else:
		prog = p.progression(source, harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0), seed=7)
		replay = p.progression(source, harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0), seed=7)
		assert list(prog.events()) == list(replay.events())

	for chord, start, length in prog.events():
		p.chord(chord, root=60, beat=start, duration=length - 0.1, velocity=82)


@composition.pattern(channel=STYLE_CHANNEL, beats=16)
def style_progression_part (p: subsequence.PatternBuilder) -> None:

	"""Generate a functional_major progression with an advancing rng stream."""

	prog = p.progression(
		"functional_major",
		harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0),
		key="C",
		rng=style_rng,
	)

	for chord, start, length in prog.events():
		p.chord(chord, root=48, beat=start, duration=length - 0.1, velocity=76)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
