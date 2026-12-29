"""Didactic example 01 - comp.conductor.line ramped global signals.

Demonstrates ``Composition.conductor.line()`` shaping global dynamics across
three voices: a delayed non-looping linear rise, a looping linear fall, and an
eased ``ease_in_out`` counterpart over C-minor harmony.

Renders 16 bars to ``01_comp_conductor_line.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DELAYED_CHANNEL = 1
LOOPING_CHANNEL = 2
EASED_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=11)
composition.harmony(style="aeolian_minor", cycle_beats=8, key_pull=0.3)

cond = composition.conductor
cond.line(name="delayed_rise", start_val=0.2, end_val=1.0, duration_beats=16.0, start_beat=8.0, loop=False, shape="linear")
cond.line(name="looping_fall", start_val=1.0, end_val=0.2, duration_beats=16.0, start_beat=0.0, loop=True, shape="linear")
cond.line(name="eased_rise", start_val=0.2, end_val=1.0, duration_beats=16.0, start_beat=8.0, loop=False, shape="ease_in_out")


def _vel (level: float, low: int = 40, high: int = 112) -> int:

	"""Map a normalised signal in [0.0, 1.0] to MIDI velocity."""

	return round(low + level * (high - low))


@composition.pattern(channel=DELAYED_CHANNEL, beats=4)
def delayed_rise_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Arpeggiate chord tones following the delayed linear rise."""

	vel = _vel(p.signal("delayed_rise"))
	p.arpeggio(chord, root=60, count=4, beat=0.0, span=3.5, spacing=0.5, velocity=(max(1, vel - 5), min(127, vel + 5)), direction="low_to_high")


@composition.pattern(channel=LOOPING_CHANNEL, beats=4)
def looping_fall_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Pulse chord.bass_note() following the looping linear fall."""

	vel = _vel(p.signal("looping_fall"), low=48, high=108)
	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=1.6, velocity=vel)
	p.note(chord.root_note(48), beat=2.0, duration=1.5, velocity=max(1, vel - 8))


@composition.pattern(channel=EASED_CHANNEL, beats=4)
def eased_rise_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Trace upper chord tones following the eased rise."""

	vel = _vel(p.signal("eased_rise"))
	tones = chord.tones(root=72, count=3)
	for i, beat in enumerate((0.5, 1.5, 2.5, 3.5)):
		p.note(tones[i % len(tones)], beat=beat, duration=0.45, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
