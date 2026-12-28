"""Didactic example 09 - p.chord: block chord placement and articulation.

Focuses exclusively on ``PatternBuilder.chord()`` parameters and gate rules:

- ``chord_obj``: A ``Chord`` object (here from ``p.progression()``).
- ``root``: MIDI root note (isolated between ``48`` and ``60``).
- ``velocity``: Fixed ``int`` vs ``(low, high)`` uniform random tuple drawn
  per voice.
- ``inversion``: ``0``, ``1`` or ``2`` (ignored when ``voice_leading=True`` on
  the pattern).
- ``count``: Number of chord tones to emit (``3`` vs ``5``).
- Gate policies (each isolated in its own pass):
  - ``duration=0.5``: Explicit note length in beats.
  - ``sustain=True``: Holds to the end of the pattern (overrides ``duration``;
    mutually exclusive with ``legato`` and ``detached``).
  - ``legato=0.8``: Rings for 80% of the gap to the next attack.
  - ``detached=0.1``: Rings until ``0.1`` beats before the next cycle.

Renders 16 bars to ``09_p_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1

PROG = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=9)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def block_chords (p: subsequence.PatternBuilder) -> None:

	"""Isolate root, inversion, count, velocity and gate policies across 16 bars."""

	chord = PROG.resolve(key="C").spans[p.cycle % len(PROG.spans)].chord
	bar = p.cycle

	if bar < 2:
		# Root isolation: 48 vs 60, explicit duration=0.5.
		root = 48 if bar == 0 else 60
		p.chord(chord, root=root, velocity=86, duration=0.5, beat=0.0)
		p.chord(chord, root=root, velocity=86, duration=0.5, beat=2.0)

	elif bar < 5:
		# Inversion isolation: 0, 1, 2 at fixed root=60.
		inv = bar - 2
		p.chord(chord, root=60, velocity=86, duration=0.75, inversion=inv, beat=0.0)
		p.chord(chord, root=60, velocity=86, duration=0.75, inversion=inv, beat=2.0)

	elif bar < 7:
		# Count isolation: 3 vs 5 tones at fixed root=60.
		count = 3 if bar == 5 else 5
		p.chord(chord, root=60, velocity=86, duration=0.75, count=count, beat=0.0)
		p.chord(chord, root=60, velocity=86, duration=0.75, count=count, beat=2.0)

	elif bar < 9:
		# Velocity isolation: fixed int vs (low, high) tuple.
		vel = 88 if bar == 7 else (62, 108)
		p.chord(chord, root=60, velocity=vel, duration=0.75, beat=0.0)
		p.chord(chord, root=60, velocity=vel, duration=0.75, beat=2.0)

	elif bar < 11:
		# Gate policy: sustain=True (overrides duration).
		p.chord(chord, root=60, velocity=82, sustain=True, duration=0.25, beat=0.0)

	elif bar < 13:
		# Gate policy: legato=0.8 (80% of gap to next attack).
		p.chord(chord, root=60, velocity=82, legato=0.8, duration=0.25, beat=0.0)
		p.chord(chord, root=60, velocity=82, legato=0.8, duration=0.25, beat=2.0)

	elif bar < 15:
		# Gate policy: detached=0.1 (ends 0.1 beats before next cycle).
		p.chord(chord, root=60, velocity=82, detached=0.1, duration=0.25, beat=0.0)

	else:
		# Final bar: explicit duration=0.5.
		p.chord(chord, root=60, velocity=86, duration=0.5, beat=0.0)
		p.chord(chord, root=60, velocity=86, duration=0.5, beat=2.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
