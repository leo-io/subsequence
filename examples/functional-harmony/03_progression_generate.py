"""Didactic example 03 - Progression.generate constrained harmonic walks.

Demonstrates ``Progression.generate()`` steering a seeded walk with:

- ``pins``: 1-based slot overrides (``{1: "I", 5: "IV"}``).
- ``avoid``: Excluded chords or Roman numerals (``["iii"]``).
- ``cadence``: Final cadence flavour (``"strong"``).
- ``rng`` vs ``seed``: Passing an advancing ``random.Random`` stream takes
  precedence over ``seed``.

Two contrasting 8-bar walks join into a 16-bar piece with voice-led chords,
bass pulse, and a gentle upper melody.

Renders 16 bars to ``03_progression_generate.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

COMMON = {
	"style": "functional_major",
	"bars": 8,
	"beats": 4.0,
	"key": "C",
	"scale": "ionian",
}

stream = random.Random(42)
PINNED = subsequence.Progression.generate(**COMMON, pins={1: "I", 5: "IV"}, avoid=["iii"], rng=stream)
CADENCED = subsequence.Progression.generate(**COMMON, cadence="strong", rng=stream)
FULL_PROGRESSION = subsequence.Progression(PINNED.spans + CADENCED.spans)

LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.75)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=FULL_PROGRESSION, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained chords following the pinned and cadenced 8-bar walks."""

	p.chord(chord, root=60, count=4, velocity=(66, 84), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root pulses anchoring each bar of the generated walk."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(84, 96), duration=1.5)
	p.note(chord.root_note(48), beat=2.0, velocity=(68, 80), duration=1.4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Outline the generated harmony with a sparse melodic line."""

	if p.cycle >= 8:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(62, 82), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
