"""Didactic example 05 - p.reverse temporal retrograde involution.

Focuses exclusively on ``PatternBuilder.reverse()`` (takes no arguments).

Populates an asymmetric 4-beat pattern with unequal durations and leading
silence (onset ``1.0`` dur ``0.5``, onset ``2.5`` dur ``0.25``). Compares
``reverse()`` (retrograde) against calling ``reverse()`` twice, asserting
exact round-trip return to the source positions.

Renders 16 bars to ``05_p_reverse.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=42)


def _asymmetric_phrase (p: subsequence.PatternBuilder) -> None:

	"""Place two notes with unequal durations and leading silence."""

	p.note(62, beat=1.0, velocity=96, duration=0.5)
	p.note(69, beat=2.5, velocity=82, duration=0.25)


def _snapshot (p: subsequence.PatternBuilder) -> list:

	"""Return sorted (pulse, pitch, velocity, duration) tuples."""

	rows = []
	for pulse, step in sorted(p._pattern.steps.items()):
		for note in step.notes:
			rows.append((pulse, note.pitch, note.velocity, note.duration))
	return rows


def _verify_contracts () -> None:

	"""Assert retrograde mirroring and exact involution (reverse twice)."""

	def build () -> subsequence.PatternBuilder:

		b = subsequence.PatternBuilder(subsequence.pattern.Pattern(channel=LEAD_CHANNEL, length=4.0), cycle=0)
		_asymmetric_phrase(b)
		return b

	src = build()
	rev = build().reverse()
	round_trip = build().reverse().reverse()

	src_snap = _snapshot(src)
	rev_snap = _snapshot(rev)
	rt_snap = _snapshot(round_trip)

	assert rev_snap != src_snap
	assert rt_snap == src_snap
	# In a 4-beat bar, beat 1.0 -> 3.0 and beat 2.5 -> 1.5.
	ppb = src._pattern.pulses_per_beat
	assert [row[0] for row in rev_snap] == [round(1.5 * ppb), round(3.0 * ppb)]


_verify_contracts()


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def reverse_showcase (p: subsequence.PatternBuilder) -> None:

	"""Alternate source, retrograde, and double-reverse round-trip."""

	_asymmetric_phrase(p)
	phase = p.cycle % 4

	if phase == 1:
		p.reverse()
	elif phase == 2:
		p.reverse().reverse()
	elif phase == 3:
		p.reverse()


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
