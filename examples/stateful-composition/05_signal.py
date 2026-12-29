"""Didactic example 05 - p.signal conductor sampling at pattern rebuild bar.

Demonstrates ``PatternBuilder.signal(name)`` sampling a conductor ramp
(``"drive"``, ``0.0 -> 1.0`` over 16 beats) once at each pattern rebuild bar
across both a 1-bar pattern and a 2-bar bass pattern.

Renders 16 bars to ``05_signal.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ONE_BAR_CHANNEL = 1
TWO_BAR_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)
composition.conductor.line("drive", 0.0, 1.0, duration_beats=16.0)


@composition.pattern(channel=ONE_BAR_CHANNEL, bars=1)
def one_bar_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sample drive once per bar to swell arpeggiated chord tones."""

	drive = p.signal("drive")
	vel = round(54 + drive * 46)
	p.arpeggio(chord, root=64, count=4, beat=0.0, span=3.5, spacing=0.5, velocity=(vel - 6, vel + 6), direction="low_to_high_and_back")


@composition.pattern(channel=TWO_BAR_CHANNEL, bars=2)
def two_bar_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sample drive every two bars to swell the sustained bass note."""

	drive = p.signal("drive")
	vel = round(60 + drive * 42)
	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=7.2, velocity=(vel - 6, vel + 6))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
