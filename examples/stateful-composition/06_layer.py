"""Didactic example 06 - comp.layer ordered multi-builder composition.

Demonstrates ``composition.layer()`` running builder functions in order on a
single ``PatternBuilder`` so downstream builders consume state written by
upstream builders, comparing ``beats=4`` against ``steps=16, step_duration=0.25``
and ``voice_leading=True``.

Renders 16 bars to ``06_layer.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LAYER_BEATS_CHANNEL = 1
LAYER_STEPS_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


def chord_foundation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""First builder: voice the active chord and publish tones to p.data."""

	tones = chord.tones(root=60, count=4)
	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", duration=3.5, velocity=(62, 76))
	p.data["layer_pitches"] = tones


def top_line_response (p: subsequence.PatternBuilder) -> None:

	"""Second builder: echo the upper chord tones published by chord_foundation."""

	top = p.data["layer_pitches"][-1]
	p.note(top + 12, beat=1.0, duration=0.55, velocity=(76, 90))
	p.note(top + 7, beat=2.5, duration=1.0, velocity=(68, 82))


def step_accent_a (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""First step-mode builder: sustain a voice-led triad and publish its bass."""

	p.chord(chord, root=48, count=3, beat=0.0, duration=1.7, velocity=(56, 70))
	p.data["step_bass"] = chord.bass_note(48, octave_offset=-1)


def step_accent_b (p: subsequence.PatternBuilder) -> None:

	"""Second step-mode builder: anchor the published bass on beat 2.0."""

	low = p.data["step_bass"]
	p.note(low, beat=0.0, duration=1.8, velocity=(82, 94))
	p.note(low + 7, beat=2.0, duration=1.5, velocity=(70, 82))


composition.layer(chord_foundation, top_line_response, channel=LAYER_BEATS_CHANNEL, beats=4, voice_leading=False)
composition.layer(step_accent_a, step_accent_b, channel=LAYER_STEPS_CHANNEL, steps=16, step_duration=0.25, voice_leading=True)

if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
