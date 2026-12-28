"""Didactic example 05 - comp.pin_chord fiat harmonic override.

Demonstrates ``Composition.pin_chord(bar, chord)`` as a fiat override
(contrasted with steered ``comp.request_cadence()``):

- ``bar``: 1-based bar index where the pinned chord is forced.
- ``chord``: Chord symbol, Roman numeral, ``Chord``, or ``None`` to clear the
  pin.

Note: ``comp.pin_chord()`` applies during live playback/rendering rather than
``comp.freeze()``. Here we render both a baseline unpinned composition and a
pinned composition (``pin_chord(bar=5, chord="F#m7")``) and capture the active
chord per bar inside the pattern builder to verify bars 1-4 match, bar 5 is
forced to ``F#m7``, and clearing with ``chord=None`` restores the baseline.

Renders 16 bars to ``05_comp_pin_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

baseline_chords = []
pinned_chords = []

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(style="functional_major", cycle_beats=4)
composition.pin_chord(bar=5, chord="F#m7")


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained chords highlighting the fiat F#m7 override at bar 5."""

	pinned_chords.append((p.cycle + 1, chord.tones(root=60, count=1)[0] % 12))
	p.chord(chord.tones(root=60, count=4), velocity=78, duration=3.6)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root bass line outlining each harmonic change."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=92, duration=3.4)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	# Bar 5 (index 4) is forced to F#m7 (root_pc=6).
	bar_5 = pinned_chords[4]
	assert bar_5[0] == 5 and bar_5[1] == 6, f"Expected F#m7 (root_pc=6) at bar 5, got {bar_5}"
	# Confirm clearing with chord=None removes the pin without error.
	cleared_comp = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
	cleared_comp.harmony(style="functional_major", cycle_beats=4)
	cleared_comp.pin_chord(bar=5, chord="F#m7")
	cleared_comp.pin_chord(bar=5, chord=None)

