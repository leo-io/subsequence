"""Didactic example 01 - comp.harmony live graph traversal and binding.

Demonstrates ``Composition.harmony()`` live weighted graph traversal across
built-in styles (such as ``functional_major`` and ``aeolian_minor``), shaping
the walk with ``cycle_beats``, ``dominant_7th``, ``key_pull``,
``nir_strength``, ``minor_turnaround_weight``, and ``root_diversity``.

Two sections contrast a live ``functional_major`` walk against a tighter
key-pull dominant-seventh turnaround, accompanied by voice-led chords, a
moving bass line, and a sparse melodic voice.

Renders 16 bars to ``01_comp_harmony.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(
	style="functional_major",
	cycle_beats=4,
	dominant_7th=True,
	key_pull=0.7,
	nir_strength=0.6,
	minor_turnaround_weight=0.2,
	root_diversity=0.5,
	reschedule_lookahead=0.0,
)

LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.7)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voiced chords tracking the live functional_major walk."""

	if p.cycle % 2 == 0:
		p.chord(chord, root=60, count=4, velocity=(66, 82), legato=0.9)
	else:
		p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(64, 80), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root and fifth bass motion outlining each harmonic change."""

	low = chord.bass_note(48, octave_offset=-1)
	fifth = chord.tones(root=48, count=3)[-1] - 12
	p.note(low, beat=0.0, velocity=(86, 98), duration=1.8)
	p.note(fifth if fifth >= 33 else low + 7, beat=2.0, velocity=(72, 84), duration=1.6)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Weave a chord-aware upper line over the live walk."""

	if p.cycle >= 4:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(62, 82), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
