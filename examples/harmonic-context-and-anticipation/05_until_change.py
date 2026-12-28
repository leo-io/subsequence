"""Didactic example 05 - p.harmony.until_change duration capping.

Focuses exclusively on the read-only ``p.harmony.until_change`` property:

- ``p.harmony.until_change``: Returns ``Optional[float]`` - beats from the
  cycle start until the next known harmonic boundary, or ``None`` when no
  boundary is known (for example, when no harmony is configured).

Caps a held bass/chord gate to ``min(4.0, remaining)`` when ``remaining`` is
not ``None``, and falls back to a fixed ``2.0``-beat gate otherwise. This
prevents sustained notes from bleeding dissonantly across a chord change.

Renders 16 bars to ``05_until_change.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=42)
composition.harmony(
	progression=subsequence.progression([1, 4, 6, 5], beats=2),
)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def capped_bass (p: subsequence.PatternBuilder) -> None:

	"""Cap sustained bass duration using p.harmony.until_change."""

	remaining = p.harmony.until_change
	assert remaining == 2.0

	gate = min(4.0, remaining) if remaining is not None else 2.0
	assert gate == 2.0

	current = p.harmony.chord
	if current is None:
		return

	p.note(current.tones(root=36, count=1)[0], beat=0.0, duration=gate - 0.05, velocity=94)

	# Second half of the bar plays the chord at beat 2.0 with a matching gate.
	second = p.harmony.chord_at(2.0)
	if second is not None:
		p.note(second.tones(root=36, count=1)[0], beat=2.0, duration=gate - 0.05, velocity=86)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def capped_pad (p: subsequence.PatternBuilder) -> None:

	"""Cap sustained chord voicing to the next harmonic boundary."""

	remaining = p.harmony.until_change
	gate = min(4.0, remaining) if remaining is not None else 2.0

	current = p.harmony.chord
	if current is not None:
		p.chord(current.tones(root=54, count=3), beat=0.0, duration=gate - 0.05, velocity=60)


def verify_unknown_horizon () -> None:

	"""Verify until_change returns None when no harmony is configured."""

	empty_comp = subsequence.Composition(bpm=104, key="C", scale="major", seed=42)
	observed: list = []

	@empty_comp.pattern(channel=BASS_CHANNEL, beats=4)
	def fallback_gate (p: subsequence.PatternBuilder) -> None:

		"""Use the fixed 2.0-beat fallback gate when until_change is None."""

		remaining = p.harmony.until_change if p.harmony is not None else None
		observed.append(remaining)
		gate = min(4.0, remaining) if remaining is not None else 2.0
		assert gate == 2.0

	empty_comp.render(bars=2, filename=None, split_channels=False)
	assert observed and all(r is None for r in observed)


if __name__ == "__main__":

	verify_unknown_horizon()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
