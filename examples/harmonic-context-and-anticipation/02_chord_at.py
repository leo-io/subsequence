"""Didactic example 02 - p.harmony.chord_at cycle-relative queries.

Demonstrates ``p.harmony.chord_at(beat)`` querying the active chord at any
cycle-relative offset inside a 4-beat bar. With a harmonic boundary at beat
2.0, beats ``0.0`` and ``1.99`` read the first chord while ``2.0`` and ``2.5``
read the second.

Renders 16 bars to ``02_chord_at.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROBE_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(progression=subsequence.progression([1, 5, 6, 4], beats=2))


@composition.pattern(channel=PROBE_CHANNEL, beats=4)
def boundary_probe (p: subsequence.PatternBuilder) -> None:

	"""Articulate chord_at() queries straddling the internal beat 2.0 change."""

	probes = [
		(0.0, 0.0, 1.4, (78, 92)),
		(1.5, 1.5, 0.4, (60, 72)),
		(2.0, 2.0, 0.55, (82, 96)),
		(2.75, 2.75, 1.0, (66, 80)),
	]
	for query_beat, place_beat, duration, vel in probes:
		active = p.harmony.chord_at(query_beat)
		if active is not None:
			tone = active.tones(root=67, count=3)[p.cycle % 3]
			p.note(tone, beat=place_beat, duration=duration, velocity=vel)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def split_pad (p: subsequence.PatternBuilder) -> None:

	"""Voice both halves of the bar using chord_at(0.0) and chord_at(2.0)."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.strum(active, root=55, count=4, beat=beat, spacing=0.03, direction="low_to_high", duration=1.85, velocity=(54, 68))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def split_bass (p: subsequence.PatternBuilder) -> None:

	"""Track each half-bar chord change with chord.bass_note()."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.note(active.bass_note(48, octave_offset=-1), beat=beat, duration=1.75, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
