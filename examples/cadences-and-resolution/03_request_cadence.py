"""Didactic example 03 - comp.request_cadence steering live harmony.

Demonstrates ``Composition.request_cadence(cadence, bar)`` steering a live
chord-graph walk toward a specific cadential arrival at a 1-based bar:

- ``request_cadence("strong", bar=8)`` guides bars 7-8 into V-I.
- ``request_cadence("open", bar=16)`` guides bars 15-16 into IV-V.

Unlike ``pin_chord()`` (a fiat override), a request plans a natural weighted
approach from the next boundary up to the target bar.

Renders 16 bars to ``03_request_cadence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=64)
composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=True, key_pull=0.3)
composition.request_cadence("strong", bar=8)
composition.request_cadence("open", bar=16)

LEAD_STATE = subsequence.MelodicState(key="C", mode="major", low=67, high=84, chord_weight=0.75)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords gliding into the steered cadences at bars 8 and 16."""

	cadence_bar = p.cycle in (6, 7, 14, 15)
	vel = (74, 90) if cadence_bar else (64, 78)
	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=vel, legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Outline each chord root with breathing space before cadences."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 98), duration=1.6)
	p.note(chord.root_note(48), beat=2.0, velocity=(70, 82), duration=1.4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Weave a gentle chord-aware line over the steered live walk."""

	if p.cycle >= 4:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(60, 78), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
