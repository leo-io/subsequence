"""Didactic example 05 - comp.pin_chord fiat harmonic override.

Demonstrates ``Composition.pin_chord(bar, chord)`` forcing a specific chord
at a 1-based bar inside a live harmony walk (here placing a surprising
``F#m7`` at bar 5 and ``Ebmaj7`` at bar 13). Passing ``chord=None`` clears a
previously set pin.

Renders 16 bars to ``05_comp_pin_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=True)
composition.pin_chord(bar=5, chord="F#m7")
composition.pin_chord(bar=13, chord="Ebmaj7")

LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.8)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain voice-led chords, spotlighting the pinned bars."""

	pinned_bar = p.cycle in (4, 12)
	vel = (80, 96) if pinned_bar else (64, 80)
	p.strum(chord, root=60, count=4, spacing=0.05 if pinned_bar else 0.03, direction="low_to_high", velocity=vel, legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each live and pinned chord with chord.bass_note()."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 98), duration=2.8)
	if p.cycle in (4, 12):
		p.note(chord.root_note(48), beat=3.0, velocity=(74, 84), duration=0.8)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Float a chord-aware line that adapts seamlessly to pinned overrides."""

	if p.cycle >= 4:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(60, 78), duration=0.85, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
