"""Didactic example 02 - comp.conductor.lfo periodic global oscillators.

Demonstrates ``Composition.conductor.lfo()`` across all four built-in shapes
(``"sine"``, ``"triangle"``, ``"saw"``, ``"square"``) modulating four
chord-aware voices over D-dorian harmony.

Renders 16 bars to ``02_comp_conductor_lfo.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=22)
composition.harmony(style="dorian_minor", cycle_beats=8, key_pull=0.3)

cond = composition.conductor
cond.lfo("sine", shape="sine", cycle_beats=16.0, min_val=0.1, max_val=0.9, phase=0.0)
cond.lfo("triangle", shape="triangle", cycle_beats=16.0, min_val=0.1, max_val=0.9, phase=0.0)
cond.lfo("saw", shape="saw", cycle_beats=16.0, min_val=0.1, max_val=0.9, phase=0.0)
cond.lfo("square", shape="square", cycle_beats=16.0, min_val=0.1, max_val=0.9, phase=0.0)


def _vel (level: float) -> int:

	"""Map a normalised LFO value to MIDI velocity."""

	return round(38 + level * 76)


@composition.pattern(channel=1, beats=4)
def sine_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Modulate mid-register chord tones with the sine LFO."""

	vel = _vel(p.signal("sine"))
	tones = chord.tones(root=62, count=3)
	p.note(tones[0], beat=0.0, duration=0.8, velocity=vel)
	p.note(tones[-1], beat=2.0, duration=0.8, velocity=vel)


@composition.pattern(channel=2, beats=4)
def triangle_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Modulate bass root/fifth pulses with the triangle LFO."""

	vel = _vel(p.signal("triangle"))
	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=0.9, velocity=vel)
	p.note(chord.root_note(48), beat=2.0, duration=0.9, velocity=vel)


@composition.pattern(channel=3, beats=4)
def saw_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Modulate upper chord accents with the saw LFO."""

	vel = _vel(p.signal("saw"))
	tones = chord.tones(root=69, count=3)
	p.note(tones[1], beat=1.0, duration=0.7, velocity=vel)
	p.note(tones[2], beat=3.0, duration=0.7, velocity=vel)


@composition.pattern(channel=4, beats=4)
def square_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Modulate off-beat bass echoes with the square LFO."""

	vel = _vel(p.signal("square"))
	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.5, duration=0.5, velocity=vel)
	p.note(low, beat=2.5, duration=0.5, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
