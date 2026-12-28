"""Didactic example 04 - p.harmony.next_chord_at shifted lookahead.

Focuses exclusively on ``p.harmony.next_chord_at(beat)``:

- ``beat`` (``float``): Cycle-relative offset in beats from ``p.start_beat``
  (0-based). Returns ``Optional[Chord | DecoratedChord]`` - the chord
  following the one sounding at *beat*, or ``None`` when unknown.

With a chord change at beat ``2.0`` (``cycle_beats=2``), querying
``p.harmony.next_chord_at(0.5)`` and ``p.harmony.next_chord_at(2.5)`` spans
the internal boundary. Under a bound progression both return distinct
upcoming chords; in live graph mode lookahead beyond the planned horizon
returns ``None`` and must be guarded.

Renders 16 bars to ``04_next_chord_at.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LOOKAHEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(
	progression=subsequence.progression([1, 6, 4, 5], beats=2),
)


@composition.pattern(channel=LOOKAHEAD_CHANNEL, beats=4)
def shifted_lookahead (p: subsequence.PatternBuilder) -> None:

	"""Query next_chord_at on both sides of the internal beat 2.0 boundary."""

	next_from_first = p.harmony.next_chord_at(0.5)
	next_from_second = p.harmony.next_chord_at(2.5)

	assert next_from_first is not None
	assert next_from_second is not None
	assert next_from_first.tones(root=48, count=3) != next_from_second.tones(root=48, count=3)

	# Anticipate the upcoming chord for each half of the bar.
	if next_from_first is not None:
		p.note(next_from_first.tones(root=60, count=1)[0], beat=1.5, duration=0.4, velocity=86)
	if next_from_second is not None:
		p.note(next_from_second.tones(root=60, count=1)[0], beat=3.5, duration=0.4, velocity=92)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_bed (p: subsequence.PatternBuilder) -> None:

	"""Play the sounding chords at beats 0.0 and 2.0 for reference."""

	first = p.harmony.chord_at(0.0)
	second = p.harmony.chord_at(2.0)

	if first is not None:
		p.chord(first.tones(root=48, count=3), beat=0.0, duration=1.9, velocity=58)
	if second is not None:
		p.chord(second.tones(root=48, count=3), beat=2.0, duration=1.9, velocity=58)


def verify_live_horizon () -> None:

	"""Confirm live graph mode returns None past its planned horizon."""

	live_comp = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
	live_comp.harmony(style="functional_major", cycle_beats=4)
	beyond: list = []

	@live_comp.pattern(channel=LOOKAHEAD_CHANNEL, beats=4)
	def query_far (p: subsequence.PatternBuilder) -> None:

		"""Guard against None when querying past the live horizon."""

		beyond.append(p.harmony.next_chord_at(20.0))

	live_comp.render(bars=2, filename=None, split_channels=False)
	assert beyond and all(c is None for c in beyond)


if __name__ == "__main__":

	verify_live_horizon()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
