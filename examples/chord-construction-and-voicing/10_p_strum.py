"""Didactic example 10 - p.strum: staggered chord attacks and directions.

Focuses exclusively on ``PatternBuilder.strum()``:

- ``chord_obj``: Both an unsorted pitch list (``[67, 60, 71, 64]``) and a
  ``Chord`` object. The unsorted list makes the difference between input-order
  directions (``"forward"``, ``"reverse"``) and pitch-sorted directions
  (``"low_to_high"``, ``"high_to_low"``) immediately audible.
- ``spacing``: Beat offset between consecutive note onsets (``0.02`` vs
  ``0.08``).
- ``direction``: ``"forward"``, ``"reverse"``, ``"low_to_high"`` or
  ``"high_to_low"``.
- ``inversion`` and ``count``: Tested on the ``Chord`` object.
- Release policies: ``sustain=True``, ``legato=0.9`` and ``detached=0.15``
  each isolated in its own bar.

Renders 16 bars to ``10_p_strum.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STRUM_CHANNEL = 1
ROOT = 60

UNSORTED_VOICING = [67, 60, 71, 64]
PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)
DIRECTIONS = ["forward", "reverse", "low_to_high", "high_to_low"]

composition = subsequence.Composition(bpm=88, key="C", scale="ionian", seed=10)


@composition.pattern(channel=STRUM_CHANNEL, beats=4)
def strums (p: subsequence.PatternBuilder) -> None:

	"""Isolate strum direction, spacing, inversion, count and release policy."""

	bar = p.cycle
	chord = PROG.resolve(key="C").spans[bar % len(PROG.spans)].chord

	if bar < 4:
		# Unsorted pitch list at spacing=0.02 across all 4 directions.
		p.strum(UNSORTED_VOICING, velocity=86, spacing=0.02, direction=DIRECTIONS[bar], duration=1.5, beat=0.0)
		p.strum(UNSORTED_VOICING, velocity=86, spacing=0.02, direction=DIRECTIONS[bar], duration=1.5, beat=2.0)

	elif bar < 8:
		# Same unsorted list and 4 directions at wider spacing=0.08.
		p.strum(UNSORTED_VOICING, velocity=86, spacing=0.08, direction=DIRECTIONS[bar - 4], duration=1.5, beat=0.0)
		p.strum(UNSORTED_VOICING, velocity=86, spacing=0.08, direction=DIRECTIONS[bar - 4], duration=1.5, beat=2.0)

	elif bar < 11:
		# Chord object varying inversion (0, 1, 2).
		p.strum(chord, root=ROOT, velocity=84, spacing=0.05, direction="low_to_high", inversion=bar - 8, duration=1.5, beat=0.0)
		p.strum(chord, root=ROOT, velocity=84, spacing=0.05, direction="high_to_low", inversion=bar - 8, duration=1.5, beat=2.0)

	elif bar < 13:
		# Chord object varying count (3 vs 5).
		count = 3 if bar == 11 else 5
		p.strum(chord, root=ROOT, velocity=84, spacing=0.05, direction="low_to_high", count=count, duration=1.5, beat=0.0)

	elif bar == 13:
		# Release policy: sustain=True (all strings hold to end of pattern).
		p.strum(chord, root=ROOT, velocity=82, spacing=0.06, direction="low_to_high", sustain=True, beat=0.0)

	elif bar == 14:
		# Release policy: legato=0.9 (all strings ring together up to next chord).
		p.strum(chord, root=ROOT, velocity=82, spacing=0.06, direction="low_to_high", legato=0.9, beat=0.0)
		p.strum(chord, root=ROOT, velocity=82, spacing=0.06, direction="high_to_low", legato=0.9, beat=2.0)

	else:
		# Release policy: detached=0.15 (measured against pattern length).
		p.strum(chord, root=ROOT, velocity=82, spacing=0.06, direction="low_to_high", detached=0.15, beat=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
