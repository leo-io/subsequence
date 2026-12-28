"""Didactic example 04 - Motif.euclidean maximally even rhythms.

Focuses exclusively on ``Motif.euclidean()``:

- ``pulses``: Number of active onsets distributed as evenly as possible.
- ``steps``: Total grid steps in the cycle.
- ``pitch``: Single MIDI int or drum name.
- ``length``: Total cycle length in beats (default ``4.0``). Doubling
  ``length`` from ``4.0`` to ``8.0`` doubles every onset time linearly while
  keeping the pulse distribution identical.
- ``velocities`` / ``durations`` / ``probabilities``: Scalar or parallel lists.

The returned immutable ``Motif`` works with ``+``, ``&``, ``p.motif()``, and
its ``.onsets()`` can feed ``Motif.generate(rhythm=...)``.

Renders 16 bars to ``04_motif_euclidean.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

EUCLID_CHANNEL = 1
GEN_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

# E(3, 8) and E(5, 16) at length=4.0.
e38_4 = subsequence.Motif.euclidean(pulses=3, steps=8, pitch=62, length=4.0, durations=0.25)
e516_4 = subsequence.Motif.euclidean(pulses=5, steps=16, pitch=69, length=4.0, durations=0.2)

assert len(e38_4.events) == 3
assert len(e516_4.events) == 5

# Compare length=4.0 vs length=8.0: onset times double linearly.
e38_8 = subsequence.Motif.euclidean(pulses=3, steps=8, pitch=62, length=8.0, durations=0.4)
assert e38_8.onsets() == [onset * 2.0 for onset in e38_4.onsets()]

# Stack (&) and concatenate (+) two immutable Euclidean motifs.
stacked = e38_4 & e516_4
assert len(stacked.events) == 8
assert len(e38_4.events) == 3
assert len(e516_4.events) == 5

phrase_euclid = e38_4 + e516_4
assert phrase_euclid.length == 8.0

# Feed .onsets() into Motif.generate(rhythm=...).
generated_from_euclid = subsequence.Motif.generate(
	rhythm=e516_4.onsets(),
	length=4.0,
	scale="dorian",
	velocities=88,
	durations=0.35,
	seed=11,
)
assert generated_from_euclid.onsets() == e516_4.onsets()


@composition.pattern(channel=EUCLID_CHANNEL, beats=4)
def euclid_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle through E(3, 8), E(5, 16), stacked (&), and doubled-length E(3, 8)."""

	_ = chord
	phase = p.cycle % 4

	if phase == 0:
		p.motif(e38_4)
	elif phase == 1:
		p.motif(e516_4)
	elif phase == 2:
		p.motif(stacked)
	else:
		p.motif(e38_8.slice(0.0, 4.0))


@composition.pattern(channel=GEN_CHANNEL, beats=4)
def generated_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the generated melodic line built from E(5, 16).onsets()."""

	_ = chord
	p.motif(generated_from_euclid, root=62)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
