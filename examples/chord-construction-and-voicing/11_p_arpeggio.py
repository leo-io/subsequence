"""Didactic example 11 - p.arpeggio: traversal directions and spans.

Focuses exclusively on ``PatternBuilder.arpeggio()``:

- ``notes``: Compares a ``Chord`` object (varying ``root``, ``count`` and
  ``inversion``) against an unsorted pitch list (``[67, 60, 71, 64]``).
- ``direction``: Cycles through all 7 valid directions:
  ``"forward"``, ``"reverse"``, ``"forward_and_back"``, ``"low_to_high"``,
  ``"high_to_low"``, ``"low_to_high_and_back"`` and ``"random"``.
- ``span``: Limits the total arpeggio window from ``beat`` (here ``span=2.0``).
- ``spacing``: Beat interval between consecutive notes (``0.25`` vs ``0.5``).
- ``duration``: Left as ``None`` to default to ``spacing``.
- ``seed`` / ``rng``: ``"random"`` consumes ``rng > seed > p.rng``.

Renders 16 bars to ``11_p_arpeggio.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ARP_CHANNEL = 1
ROOT = 60

UNSORTED_NOTES = [67, 60, 71, 64]
CHORD = subsequence.Chord(0, "major_7th")

DIRECTIONS = [
	"forward",
	"reverse",
	"forward_and_back",
	"low_to_high",
	"high_to_low",
	"low_to_high_and_back",
	"random",
]

RANDOM_RNG = random.Random(11)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=11)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def arpeggios (p: subsequence.PatternBuilder) -> None:

	"""Walk through all 7 arpeggio directions, spacing=0.25 vs 0.5, and Chord options."""

	bar = p.cycle

	if bar < 7:
		# Unsorted pitch list: all 7 directions over span=2.0 at spacing=0.25 vs 0.5.
		direction = DIRECTIONS[bar]
		kwargs = {"rng": RANDOM_RNG} if direction == "random" else {}
		p.arpeggio(UNSORTED_NOTES, velocity=86, beat=0.0, span=2.0, spacing=0.25, duration=None, direction=direction, **kwargs)
		p.arpeggio(UNSORTED_NOTES, velocity=82, beat=2.0, span=2.0, spacing=0.5, duration=None, direction=direction, **kwargs)

	elif bar < 14:
		# Chord object: same 7 directions over span=2.0 at spacing=0.25 vs 0.5.
		direction = DIRECTIONS[bar - 7]
		kwargs = {"seed": 110 + bar} if direction == "random" else {}
		p.arpeggio(CHORD, root=ROOT, count=4, inversion=0, velocity=86, beat=0.0, span=2.0, spacing=0.25, duration=None, direction=direction, **kwargs)
		p.arpeggio(CHORD, root=ROOT, count=4, inversion=0, velocity=82, beat=2.0, span=2.0, spacing=0.5, duration=None, direction=direction, **kwargs)

	elif bar == 14:
		# Isolate root (48 vs 60) and inversion (0 vs 1).
		p.arpeggio(CHORD, root=48, count=4, inversion=0, velocity=86, beat=0.0, span=2.0, spacing=0.25, direction="low_to_high")
		p.arpeggio(CHORD, root=60, count=4, inversion=1, velocity=86, beat=2.0, span=2.0, spacing=0.25, direction="low_to_high")

	else:
		# Isolate count (3 vs 5).
		p.arpeggio(CHORD, root=ROOT, count=3, inversion=0, velocity=86, beat=0.0, span=2.0, spacing=0.25, direction="low_to_high_and_back")
		p.arpeggio(CHORD, root=ROOT, count=5, inversion=0, velocity=86, beat=2.0, span=2.0, spacing=0.25, direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
