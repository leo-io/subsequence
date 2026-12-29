"""Didactic example 03 - su.logistic_map nonlinear and chaotic evolution.

Demonstrates ``subsequence.sequence_utils.logistic_map(r, steps, x0)`` across
four deterministic regimes: fixed point (``r=2.8``), period-2 (``r=3.2``),
chaos (``r=3.9, x0=0.5``), and perturbed chaos (``r=3.9, x0=0.5001``) mapped
to MIDI velocities over C-minor harmony.

Renders 16 bars to ``03_su_logistic_map.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
STEPS = 16
PITCHES = [60, 62, 63, 65, 67, 70, 72, 74]

REGIMES: typing.Dict[str, typing.List[float]] = {
	"fixed_point": su.logistic_map(r=2.8, steps=STEPS, x0=0.5),
	"period_two": su.logistic_map(r=3.2, steps=STEPS, x0=0.5),
	"chaos_a": su.logistic_map(r=3.9, steps=STEPS, x0=0.5),
	"chaos_b": su.logistic_map(r=3.9, steps=STEPS, x0=0.5001),
}

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)
composition.form([subsequence.Section(name, bars=4) for name in REGIMES], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def logistic_velocities (p: subsequence.PatternBuilder) -> None:

	"""Map logistic-map outputs to velocities across four bifurcation regimes."""

	sec = p.section.name if p.section is not None else "fixed_point"
	for i, val in enumerate(REGIMES[sec]):
		p.note(pitch=PITCHES[i % len(PITCHES)], beat=i * 0.25, velocity=round(44 + val * 74), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the logistic-map velocities."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
