"""Didactic example 01 - motif and Motif.degrees scale-relative figures.

Focuses exclusively on ``subsequence.motif()`` and ``Motif.degrees()`` and
their parameters:

- ``degrees``: List of 1-based scale degree ints (``1`` = tonic, ``8`` =
  tonic an octave up), ``Degree`` instances, or ``None`` for rests.
- ``beats``: Optional list of onset beats. When omitted (``None``), events
  are placed one per beat (``0.0, 1.0, 2.0, ...``).
- ``velocities``: Scalar int or parallel list matching ``degrees``.
- ``durations``: Scalar float or parallel list matching ``degrees`` (default
  ``1.0`` beat so each note holds its slot).
- ``probabilities``: Scalar float or parallel list in ``[0.0, 1.0]``
  controlling per-event playback probability.
- ``length``: Explicit cycle length in beats; when supplied (e.g. ``4.0``),
  trailing silence after the last note is preserved.

Hand-written motifs have ``fit=None`` by default, so they are never
chord-snapped unless ``p.motif(m, fit=...)`` is passed at placement.

Renders 16 bars to ``01_motif.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
COUNTER_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# 1. Equivalence between subsequence.motif() and Motif.degrees() with beats=None.
via_helper = subsequence.motif([1, 3, 5, 3])
via_classmethod = subsequence.Motif.degrees([1, 3, 5, 3])
assert via_helper == via_classmethod
assert via_helper.onsets() == [0.0, 1.0, 2.0, 3.0]
assert via_helper.length == 4.0
assert all(event.fit is None for event in via_helper.events)

# 2. Rest (None), uneven beats, and explicit trailing length=4.0.
syncopated = subsequence.Motif.degrees(
	degrees=[1, None, 3, 5],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=100,
	durations=0.5,
	probabilities=1.0,
	length=4.0,
)
assert len(syncopated.events) == 3
assert syncopated.onsets() == [0.0, 1.5, 2.5]
assert syncopated.length == 4.0

# 3. Parallel lists for velocities, durations, and probabilities (1.0 vs 0.5).
probabilistic = subsequence.motif(
	degrees=[5, 6, 4, 2],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[108, 72, 96, 84],
	durations=[0.75, 0.25, 0.5, 0.5],
	probabilities=[1.0, 0.5, 1.0, 0.5],
	length=4.0,
)
assert [event.velocity for event in probabilistic.events] == [108, 72, 96, 84]
assert [event.duration for event in probabilistic.events] == [0.75, 0.25, 0.5, 0.5]
assert [event.probability for event in probabilistic.events] == [1.0, 0.5, 1.0, 0.5]

# Verify immutability: combining motifs leaves source motifs unchanged.
combined = via_helper.then(syncopated)
assert len(via_helper.events) == 4
assert len(syncopated.events) == 3
assert combined.length == 8.0


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle through the default, syncopated, and probabilistic degree motifs."""

	_ = chord
	phase = p.cycle % 4

	if phase == 0:
		p.motif(via_helper, root=60)
	elif phase == 1:
		p.motif(via_classmethod, root=60)
	elif phase == 2:
		p.motif(syncopated, root=60)
	else:
		p.motif(probabilistic, root=60)


@composition.pattern(channel=COUNTER_CHANNEL, beats=4)
def bass_anchor (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold a quiet tonic-fifth anchor on beats 1 and 3."""

	_ = chord
	anchor = subsequence.motif(
		degrees=[1, 5],
		beats=[0.0, 2.0],
		velocities=68,
		durations=1.5,
		length=4.0,
	)
	p.motif(anchor, root=48)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
