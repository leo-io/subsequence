"""Didactic example 03 - p.cycle, p.bar and p.start_beat temporal context.

Demonstrates the read-only clock properties ``p.cycle``, ``p.bar``, and
``p.start_beat`` across a half-bar pattern (``beats=2.0``) and a 2-bar
pattern (``bars=2``) over live C-major harmony.

Renders 8 bars to ``03_cycle_context.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HALF_BAR_CHANNEL = 1
TWO_BAR_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=HALF_BAR_CHANNEL, beats=2.0)
def half_bar (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Step upward using p.cycle every half-bar with chord-aware tones."""

	tones = chord.tones(root=60, count=4)
	pitch = tones[p.cycle % len(tones)]
	vel = 74 + (p.bar % 4) * 5
	p.note(pitch, beat=0.0, duration=1.5 if p.start_beat % p.bar_beats == 0 else 0.85, velocity=(vel - 5, vel + 5))


@composition.pattern(channel=TWO_BAR_CHANNEL, bars=2)
def two_bar (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold a warm bass chord every 2 bars, shifting articulation by p.cycle."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=7.2, velocity=(80, 92))
	p.strum(chord, root=48, count=3, spacing=0.05, direction="low_to_high" if p.cycle % 2 == 0 else "high_to_low", beat=0.0, duration=7.0, velocity=(54, 68))


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
