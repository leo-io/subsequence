"""Didactic example 08 - Progression.elaborate fifths-based elaboration.

Demonstrates ``Progression.elaborate(depth=1, seed=None)`` on a 4-bar diatonic
progression (``["C", "Am", "Dm", "G"]``, ``beats=4``) with fixed ``seed=42``:

- ``depth``: Number of recursive Steedman-inspired fifths-grammar passes:
  - ``0``: Identity (returns the same progression unchanged).
  - ``1``: Splits each target chord into ``[V7/X, X]``.
  - ``2``: Expands into ``[ii/X, V7/X, X]``.
  - ``3``: Extended fifth chain with stochastic tritone substitution (50%
    probability) controlled by ``seed``.
- ``seed``: Fixes the random choices for tritone substitution at
  ``depth >= 3``.

Because approach chords are carved out of each target chord's own duration, the
total ``.length`` remains constant while the span count grows.

Renders 16 bars to ``08_progression_elaborate.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

base = subsequence.progression(["C", "Am", "Dm", "G"], beats=4.0)

elab_0 = base.elaborate(depth=0, seed=42)
elab_1 = base.elaborate(depth=1, seed=42)
elab_2 = base.elaborate(depth=2, seed=42)
elab_3 = base.elaborate(depth=3, seed=42)

# Total length remains constant across all depths.
for elab in (elab_0, elab_1, elab_2, elab_3):
	assert elab.length == base.length

# Depth 0 is identity; deeper passes strictly increase span count.
assert elab_0.spans == base.spans
assert len(elab_1.spans) > len(elab_0.spans)
assert len(elab_2.spans) > len(elab_1.spans)
assert len(elab_3.spans) > len(elab_2.spans)

# Fixed seed reproduces identical depth-3 elaboration.
assert elab_3.spans == base.elaborate(depth=3, seed=42).spans

# Concatenate depth 0 -> 1 -> 2 -> 3 for a 16-bar harmonic evolution.
full_progression = subsequence.Progression(
	elab_0.spans + elab_1.spans + elab_2.spans + elab_3.spans
)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=full_progression, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play voiced chords following the elaborating fifths progression."""

	p.chord(chord.tones(root=60, count=4), velocity=78, duration=3.5)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play root bass notes outlining the secondary dominants and targets."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=92, duration=3.2)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
