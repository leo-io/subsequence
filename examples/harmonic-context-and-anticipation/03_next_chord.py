"""Didactic example 03 - p.harmony.next_chord lookahead anticipation.

Focuses exclusively on the read-only ``p.harmony.next_chord`` property:

- ``p.harmony.next_chord``: Returns ``Optional[Chord | DecoratedChord]`` - the
  upcoming chord after the current cycle-start chord.
  - Under bound progressions it reads directly from the timeline data.
  - In live graph mode it returns the engine's pre-committed, revocable
    planned next chord.

Pairs ``p.harmony.next_chord`` with ``p.harmony.until_change``. When
``next_chord`` is non-``None`` and a boundary falls inside the 4-beat bar,
the pattern anticipates the upcoming root ``0.5`` beats before the change;
when ``None``, anticipation is skipped cleanly.

Renders 16 bars to ``03_next_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(
	progression=subsequence.progression([1, 6, 4, 5], beats=2),
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def anticipate_next (p: subsequence.PatternBuilder) -> None:

	"""Anticipate the upcoming chord root 0.5 beats before the boundary."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	remaining = p.harmony.until_change

	assert current is not None
	assert upcoming is not None
	assert remaining == 2.0

	curr_root = current.tones(root=48, count=1)[0]
	p.note(curr_root, beat=0.0, duration=1.4, velocity=88)

	if upcoming is not None and remaining is not None and remaining <= 4.0:
		next_root = upcoming.tones(root=60, count=1)[0]
		# Anticipate 0.5 beats before the chord boundary, then land on it.
		p.note(next_root, beat=remaining - 0.5, duration=0.45, velocity=82)
		p.note(next_root, beat=remaining, duration=1.8, velocity=94)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_bed (p: subsequence.PatternBuilder) -> None:

	"""Voice current and upcoming chords across the bar."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord

	if current is not None:
		p.chord(current.tones(root=48, count=3), beat=0.0, duration=1.9, velocity=58)
	if upcoming is not None:
		p.chord(upcoming.tones(root=48, count=3), beat=2.0, duration=1.9, velocity=58)


def verify_no_harmony_guard () -> None:

	"""Verify next_chord returns None when no harmony is configured."""

	empty_comp = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
	seen: list = []

	@empty_comp.pattern(channel=LEAD_CHANNEL, beats=4)
	def skip_when_none (p: subsequence.PatternBuilder) -> None:

		"""Skip anticipation cleanly when next_chord is None."""

		upcoming = p.harmony.next_chord if p.harmony is not None else None
		seen.append(upcoming)
		if upcoming is not None:
			p.note(upcoming.tones(root=60, count=1)[0], beat=3.5, duration=0.4, velocity=70)

	empty_comp.render(bars=2, filename=None, split_channels=False)
	assert seen and all(c is None for c in seen)


if __name__ == "__main__":

	verify_no_harmony_guard()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
