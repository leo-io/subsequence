"""Didactic example 04 - comp.freeze advancing live harmony capture.

Demonstrates ``Composition.freeze()`` capturing reusable ``Progression``
windows while advancing the live harmony engine state across consecutive calls.

Four 4-bar captures (two consecutive continuing windows, one pinned window,
and one open-cadence window) form a coherent 16-bar piece with voice-led
harmony, bass, and upper arpeggios.

Renders 16 bars to ``04_comp_freeze.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

source = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
source.harmony(style="functional_major", cycle_beats=4)

window_1 = source.freeze(bars=4)
window_2 = source.freeze(bars=4)
pinned_window = source.freeze(bars=4, pins={4: "I"}, avoid=["vi"])
open_window = source.freeze(bars=4, cadence="open")

full_progression = subsequence.Progression(
	window_1.spans + window_2.spans + pinned_window.spans + open_window.spans
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=full_progression, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each frozen harmonic window smoothly."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 84), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the bass root beneath each captured chord."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 96), duration=3.1)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def chime (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Highlight each chord's upper tones during the second half."""

	if p.cycle >= 8:
		p.arpeggio(chord, root=72, count=3, beat=1.5, span=2.0, spacing=0.5, velocity=(54, 72), direction="high_to_low")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
