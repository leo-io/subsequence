"""Didactic example 08 - ChordTone dynamic chord-relative resolution.

Focuses exclusively on ``ChordTone(index_or_name, octave=0)``:

- ``index_or_name``: 1-based chord-tone index (``1``, ``2``, ``3``, ``4``) or
  one of the valid names ``"root"``, ``"third"``, ``"fifth"``, ``"seventh"``.
- ``octave``: Whole-octave shift relative to the resolved chord tone (e.g.
  ``octave=1`` or ``octave=-1``).

Compares integer indices against name strings (asserting equality) and plays
the same motif over alternating ``Cm7`` and ``G7`` harmony to demonstrate
strictly chord-relative resolution at each placement beat.

Renders 16 bars to ``08_chord_tone.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ARPEGGIO_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Verify integer 1-based indices equal their string names.
assert subsequence.ChordTone(1) == subsequence.ChordTone("root")
assert subsequence.ChordTone(2) == subsequence.ChordTone("third")
assert subsequence.ChordTone(3) == subsequence.ChordTone("fifth")
assert subsequence.ChordTone(4) == subsequence.ChordTone("seventh")

# Reject unknown chord-tone name.
try:
	subsequence.ChordTone("ninth")
except ValueError:
	pass
else:
	raise AssertionError("ChordTone must reject unknown names")

# Build an arpeggiated ChordTone motif with octave shifts.
by_index = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.ChordTone(1, octave=-1), velocity=100, duration=0.8),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.ChordTone(2), velocity=88, duration=0.8),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.ChordTone(3), velocity=92, duration=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.ChordTone(4, octave=1), velocity=96, duration=0.8),
	],
	length=4.0,
)
by_name = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.ChordTone("root", octave=-1), velocity=100, duration=0.8),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.ChordTone("third"), velocity=88, duration=0.8),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.ChordTone("fifth"), velocity=92, duration=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.ChordTone("seventh", octave=1), velocity=96, duration=0.8),
	],
	length=4.0,
)
assert by_index == by_name


@composition.pattern(channel=ARPEGGIO_CHANNEL, beats=4)
def chord_tone_arp (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Replay the identical ChordTone motif across alternating Cm7 and G7 chords."""

	_ = chord

	if p.cycle % 2 == 0:
		p.motif(by_index, root=60)
	else:
		p.motif(by_name, root=60)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
