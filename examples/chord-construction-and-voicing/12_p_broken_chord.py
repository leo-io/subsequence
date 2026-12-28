"""Didactic example 12 - p.broken_chord: explicit tone-index patterns.

Focuses exclusively on ``PatternBuilder.broken_chord()``:

- ``chord_obj``: A ``Chord`` object from a 4-chord progression.
- ``root``: Required MIDI root note (held at ``60``).
- ``order``: 0-based indices into the chord's realised tones (after
  ``inversion``). Compares ascending ``[0, 1, 2, 3]`` against an Alberti-like
  cell with a repeated index ``[0, 2, 1, 2]``.
- ``beat=0.0`` and ``span=2.0`` held constant while varying ``inversion``
  (``0`` vs ``1``) and ``spacing`` (``0.25`` vs ``0.5``).
- ``duration``: Left as ``None`` to default to ``spacing``.

Renders 16 bars to ``12_p_broken_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BROKEN_CHANNEL = 1
ROOT = 60

PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)
ORDERS = [
	[0, 1, 2, 3],
	[0, 2, 1, 2],
]

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=12)


@composition.pattern(channel=BROKEN_CHANNEL, beats=4)
def broken_chords (p: subsequence.PatternBuilder) -> None:

	"""Compare ascending vs Alberti order across inversions 0/1 and spacings 0.25/0.5."""

	bar = p.cycle
	chord = PROG.resolve(key="C").spans[bar % len(PROG.spans)].chord

	order = ORDERS[0] if (bar // 4) % 2 == 0 else ORDERS[1]
	inversion = 0 if (bar // 2) % 2 == 0 else 1
	spacing = 0.25 if bar % 2 == 0 else 0.5

	p.broken_chord(
		chord,
		root=ROOT,
		order=order,
		spacing=spacing,
		velocity=86,
		duration=None,
		inversion=inversion,
		beat=0.0,
		span=2.0,
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
