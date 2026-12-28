"""Didactic example 02 - p.harmony.chord_at cycle-relative queries.

Focuses exclusively on ``p.harmony.chord_at(beat)``:

- ``beat`` (``float``): Cycle-relative offset in beats from ``p.start_beat``
  (0-based).

With a bound progression changing every ``cycle_beats=2`` beats inside a
4-beat pattern, there is an internal chord boundary at beat ``2.0``. Each
cycle queries ``0.0``, ``1.99`` (just before), ``2.0`` (exact boundary), and
``2.5`` (after boundary), placing each returned chord's root at its query
beat so the harmonic change is audible.

Under bound/frozen progressions the future is known data. A separate
verification helper checks live graph mode, where queries beyond
``[current, next]`` clamp to the last known chord.

Renders 16 bars to ``02_chord_at.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROBE_CHANNEL = 1
PAD_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(
	progression=subsequence.progression([1, 5, 6, 4], beats=2),
)


@composition.pattern(channel=PROBE_CHANNEL, beats=4)
def boundary_probe (p: subsequence.PatternBuilder) -> None:

	"""Query chord_at around the internal beat 2.0 boundary and play each root."""

	c_start = p.harmony.chord_at(0.0)
	c_before = p.harmony.chord_at(1.99)
	c_at = p.harmony.chord_at(2.0)
	c_after = p.harmony.chord_at(2.5)

	assert c_start is not None and c_before is not None
	assert c_at is not None and c_after is not None

	# Just before the boundary matches cycle start; exact boundary matches after.
	assert c_before.tones(root=48, count=3) == c_start.tones(root=48, count=3)
	assert c_at.tones(root=48, count=3) == c_after.tones(root=48, count=3)
	assert c_before.tones(root=48, count=3) != c_at.tones(root=48, count=3)

	probes = [
		(0.0, c_start, 92, 1.5),
		(1.99, c_before, 68, 0.2),
		(2.0, c_at, 96, 0.45),
		(2.5, c_after, 80, 1.2),
	]

	for beat, active_chord, velocity, duration in probes:
		root_pitch = active_chord.tones(root=60, count=1)[0]
		p.note(root_pitch, beat=beat, duration=duration, velocity=velocity)


@composition.pattern(channel=PAD_CHANNEL, beats=4)
def split_pad (p: subsequence.PatternBuilder) -> None:

	"""Voice both halves of the bar using chord_at(0.0) and chord_at(2.0)."""

	first = p.harmony.chord_at(0.0)
	second = p.harmony.chord_at(2.0)
	if first is not None:
		p.chord(first.tones(root=48, count=3), beat=0.0, duration=1.9, velocity=56)
	if second is not None:
		p.chord(second.tones(root=48, count=3), beat=2.0, duration=1.9, velocity=56)


def verify_live_clamping () -> None:

	"""Verify live graph mode answers far future beats by clamping."""

	live_comp = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
	live_comp.harmony(style="functional_major", cycle_beats=4)
	seen_far: list = []

	@live_comp.pattern(channel=PROBE_CHANNEL, beats=4)
	def far_query (p: subsequence.PatternBuilder) -> None:

		"""Query well beyond the [current, next] live horizon."""

		far = p.harmony.chord_at(24.0)
		seen_far.append(far)

	live_comp.render(bars=2, filename=None, split_channels=False)
	assert seen_far and all(c is not None for c in seen_far)


if __name__ == "__main__":

	verify_live_clamping()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
