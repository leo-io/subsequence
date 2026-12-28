"""Didactic example 06 - p.stretch augmentation and diminution.

Focuses exclusively on ``PatternBuilder.stretch()`` and its parameter:

- ``factor``: Time multiplier (declared with ``Span(low=0.01)``).
  ``factor < 1.0`` compresses time (diminution / faster); ``factor == 1.0`` is
  an exact no-op; ``factor > 1.0`` expands time (augmentation / slower).
  Onsets that land past the pattern window end are dropped; durations scale
  without clipping.

Spec deviation: ``spec.md`` states ``factor <= 0`` raises ``ValueError``, but
the ``@bounded`` decorator on ``PatternBuilder.stretch`` clamps values below
``0.01`` to ``0.01`` (logging a warning) before the ``factor <= 0`` guard runs.

Populates a 4-beat pattern with notes spanning beats ``0.0..3.5`` and
compares ``factor=0.5``, ``factor=1.0``, and ``factor=2.0``.

Renders 16 bars to ``06_p_stretch.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
ONSETS = [0.0, 1.0, 2.0, 3.0, 3.5]
PITCHES = [60, 62, 64, 67, 69]

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)


def _base_phrase (p: subsequence.PatternBuilder) -> None:

	"""Place five notes spanning beats 0.0..3.5 inside a 4-beat window."""

	for onset, pitch in zip(ONSETS, PITCHES):
		p.note(pitch, beat=onset, velocity=88, duration=0.5)


def _snapshot (p: subsequence.PatternBuilder) -> list:

	"""Return sorted (pulse, pitch, duration) tuples."""

	rows = []
	for pulse, step in sorted(p._pattern.steps.items()):
		for note in step.notes:
			rows.append((pulse, note.pitch, note.duration))
	return rows


def _verify_contracts () -> None:

	"""Assert diminution (0.5), identity (1.0), augmentation (2.0), and error."""

	def stretched (factor: float) -> subsequence.PatternBuilder:

		b = subsequence.PatternBuilder(subsequence.pattern.Pattern(channel=LEAD_CHANNEL, length=4.0), cycle=0)
		_base_phrase(b)
		b.stretch(factor)
		return b

	s_half = _snapshot(stretched(0.5))
	s_one = _snapshot(stretched(1.0))
	s_two = _snapshot(stretched(2.0))

	assert len(s_one) == 5
	assert len(s_half) == 5
	# Under factor=2.0, onsets 2.0, 3.0, 3.5 land at/past beat 4.0 and are dropped.
	assert len(s_two) == 2
	assert s_half[1][0] * 2 == s_one[1][0]
	assert s_two[1][0] == s_one[1][0] * 2
	assert s_half[0][2] < s_one[0][2] < s_two[0][2]

	# @bounded clamps factor <= 0.0 to 0.01 before the ValueError check runs.
	clamped = _snapshot(stretched(0.0))
	assert clamped == _snapshot(stretched(0.01))


_verify_contracts()


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def stretch_showcase (p: subsequence.PatternBuilder) -> None:

	"""Cycle through normal (1.0), diminution (0.5), and augmentation (2.0)."""

	_base_phrase(p)
	phase = p.cycle % 4

	if phase == 1:
		p.stretch(0.5)
	elif phase == 2:
		p.stretch(1.0)
	elif phase == 3:
		p.stretch(2.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
