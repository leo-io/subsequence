"""Didactic example 01 - p.harmony.chord cycle-start snapshot.

Demonstrates the read-only ``p.harmony.chord`` property returning the harmony
sounding at the start of the current pattern cycle (``None`` when no harmony
is configured).

With ``cycle_beats=2`` inside a 4-beat pattern, ``p.harmony.chord`` stays a
snapshot of beat 0.0 while a companion voice reads ``p.harmony.chord_at(2.0)``
to catch the mid-bar change.

Renders 16 bars to ``01_current_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ROOT_CHANNEL = 1
CHORD_CHANNEL = 2
MID_BAR_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(progression=subsequence.progression([1, 6, 4, 5], beats=2))


@composition.pattern(channel=ROOT_CHANNEL, beats=4)
def snapshot_root (p: subsequence.PatternBuilder) -> None:

	"""Anchor each bar on the cycle-start p.harmony.chord snapshot."""

	current = p.harmony.chord
	if current is None:
		return

	p.note(current.bass_note(48, octave_offset=-1), beat=0.0, duration=3.3, velocity=(84, 96))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def cycle_voicing (p: subsequence.PatternBuilder) -> None:

	"""Sustain the cycle-start chord across the full bar."""

	current = p.harmony.chord
	if current is None:
		return

	p.strum(current, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(58, 72), legato=0.9)


@composition.pattern(channel=MID_BAR_CHANNEL, beats=4)
def mid_bar_reply (p: subsequence.PatternBuilder) -> None:

	"""Contrast the cycle-start snapshot against p.harmony.chord_at(2.0)."""

	mid = p.harmony.chord_at(2.0)
	if mid is None:
		return

	p.arpeggio(mid, root=72, count=3, beat=2.0, span=1.5, spacing=0.5, velocity=(54, 70), direction="low_to_high")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
