"""Didactic example 02 - Motif.notes absolute MIDI pitch motifs.

Focuses exclusively on ``Motif.notes()`` and its strict input contract:

- ``notes``: List of absolute MIDI ints (``60`` = middle C) or ``None`` for
  rests. Note-name strings (e.g. ``["C4"]``) and booleans (``[True]``) are
  rejected with ``TypeError``.
- ``beats``: Optional list of onset beats (defaults to one per beat).
- ``velocities``: Scalar int or parallel list matching ``notes``.
- ``durations``: Scalar float or parallel list matching ``notes``.
- ``probabilities``: Scalar float or parallel list in ``[0.0, 1.0]``.
- ``length``: Explicit cycle length in beats; trailing silence is preserved
  when concatenating with ``.then()`` or ``+``.

Absolute MIDI motifs ignore ``root``, ``key``, and ``scale`` at placement
(unless ``fit`` is explicitly passed to snap strong beats to chord tones).

Renders 16 bars to ``02_motif_notes.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
REFERENCE_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Strict input contract: strings and booleans must raise TypeError.
try:
	subsequence.Motif.notes(["C4"])
except TypeError:
	pass
else:
	raise AssertionError("Motif.notes must reject note-name strings")

try:
	subsequence.Motif.notes([True])
except TypeError:
	pass
else:
	raise AssertionError("Motif.notes must reject booleans")

# Scalar defaults with uneven beats and explicit trailing length=4.0.
scalar_motif = subsequence.Motif.notes(
	notes=[60, 64, None, 67],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=96,
	durations=0.5,
	probabilities=1.0,
	length=4.0,
)
assert len(scalar_motif.events) == 3
assert scalar_motif.onsets() == [0.0, 0.75, 2.5]
assert scalar_motif.length == 4.0

# Parallel lists for velocities, durations, and probabilities.
parallel_motif = subsequence.Motif.notes(
	notes=[60, 64, None, 67],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=[104, 78, 90, 96],
	durations=[0.6, 0.35, 0.5, 0.75],
	probabilities=[1.0, 0.85, 1.0, 1.0],
	length=4.0,
)
assert [event.velocity for event in parallel_motif.events] == [104, 78, 96]

# Verify trailing silence survives concatenation (both Phrase via + and Motif via .then()).
phrase_double = scalar_motif + scalar_motif
assert phrase_double.length == 8.0
motif_double = scalar_motif.then(scalar_motif)
assert motif_double.length == 8.0
assert motif_double.onsets() == [0.0, 0.75, 2.5, 4.0, 4.75, 6.5]

# Source motif remains unmutated.
assert scalar_motif.length == 4.0
assert len(scalar_motif.events) == 3


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def absolute_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place absolute MIDI motifs across contrasting root= arguments."""

	_ = chord
	phase = p.cycle % 4

	if phase == 0:
		p.motif(scalar_motif, root=48)
	elif phase == 1:
		# Same absolute MIDI pitches despite root=72.
		p.motif(scalar_motif, root=72)
	elif phase == 2:
		p.motif(parallel_motif, root=60)
	else:
		p.motif(scalar_motif, root=60, fit=1.0)


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def reference_pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play a quiet absolute chord reference to highlight root invariance."""

	_ = chord
	pad = subsequence.Motif.notes(
		notes=[48, 55],
		beats=[0.0, 2.0],
		velocities=58,
		durations=1.8,
		length=4.0,
	)
	p.motif(pad)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
