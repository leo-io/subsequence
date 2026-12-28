"""Didactic example 01 - p.harmony.chord cycle-start snapshot.

Focuses exclusively on the read-only ``p.harmony.chord`` property on
``PatternBuilder.harmony``:

- ``p.harmony.chord``: Returns ``Optional[Chord | DecoratedChord]`` - the
  harmony sounding at the beginning of the current pattern cycle. It is
  identical to ``p.harmony.chord_at(0.0)`` and to the two-parameter
  ``chord`` argument injected into the pattern callback.

Two passes illustrate the behaviour across 16 bars:

- Bars 1-12 (bound progression with ``cycle_beats=2``): two chord changes
  occur inside every 4-beat bar. Reading ``p.harmony.chord`` yields the
  cycle-start snapshot and does not change automatically mid-bar; its root
  is placed on beat ``0.0`` while a pulse highlights the beat ``2.0`` mark.
- Bars 13-16 (no-harmony pass): a separate ``Composition`` with no harmony
  configured shows ``p.harmony.chord`` returning ``None``, handled
  explicitly with a rest (no note emitted).

Renders 16 bars to ``01_current_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ROOT_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(
	progression=subsequence.progression([1, 6, 4, 5], beats=2),
)


@composition.pattern(channel=ROOT_CHANNEL, beats=4)
def snapshot_root (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place the cycle-start chord root on beat 0.0 and assert snapshot identity."""

	current = p.harmony.chord
	at_zero = p.harmony.chord_at(0.0)

	assert current is not None
	assert at_zero is not None
	assert current.tones(root=48, count=3) == at_zero.tones(root=48, count=3)
	assert current.tones(root=48, count=3) == chord.tones(root=48, count=3)

	# p.harmony.chord does not change automatically mid-bar even though
	# cycle_beats=2 changes the underlying harmony at beat 2.0.
	mid_bar = p.harmony.chord_at(2.0)
	assert mid_bar is not None
	assert mid_bar.tones(root=48, count=3) != current.tones(root=48, count=3)
	assert p.harmony.chord.tones(root=48, count=3) == current.tones(root=48, count=3)

	root_note = current.tones(root=48, count=1)[0]
	p.note(root_note, beat=0.0, duration=3.5, velocity=92)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def cycle_voicing (p: subsequence.PatternBuilder) -> None:

	"""Voice the cycle-start snapshot as a soft sustained triad."""

	current = p.harmony.chord
	if current is None:
		return

	p.chord(current.tones(root=60, count=3), beat=0.0, duration=3.5, velocity=60)


def verify_no_harmony () -> None:

	"""Verify that p.harmony.chord returns None when no harmony is configured."""

	empty_comp = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
	observed: list = []

	@empty_comp.pattern(channel=ROOT_CHANNEL, beats=4)
	def rest_when_none (p: subsequence.PatternBuilder) -> None:

		"""Handle None explicitly with a rest."""

		current = p.harmony.chord if p.harmony is not None else None
		observed.append(current)
		if current is None:
			return

		p.note(current.tones(root=48, count=1)[0], beat=0.0, duration=1.0, velocity=80)

	empty_comp.render(bars=4, filename=None, split_channels=False)
	assert observed and all(c is None for c in observed)


if __name__ == "__main__":

	verify_no_harmony()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
