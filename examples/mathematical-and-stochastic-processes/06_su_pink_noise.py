"""Didactic example 06 - su.pink_noise Voss-McCartney 1/f fluctuations.

Demonstrates ``subsequence.sequence_utils.pink_noise(steps, sources, seed)``
comparing octave source depth (``sources=2`` vs ``sources=16``) and seed
selection mapped to pitch and velocity over C-minor harmony.

Renders 16 bars to ``06_su_pink_noise.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
STEPS = 64
PITCHES = [60, 62, 63, 65, 67, 70, 72]

SEQS: typing.Dict[str, typing.List[float]] = {
	"shallow_sources": su.pink_noise(steps=STEPS, sources=2, seed=42),
	"deep_sources": su.pink_noise(steps=STEPS, sources=16, seed=42),
	"deep_repeat": su.pink_noise(steps=STEPS, sources=16, seed=42),
	"alt_seed": su.pink_noise(steps=STEPS, sources=16, seed=99),
}

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)
composition.form([subsequence.Section(name, bars=4) for name in SEQS], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def pink_noise_part (p: subsequence.PatternBuilder) -> None:

	"""Slice pink-noise trajectories into 16 sixteenth-note bars."""

	sec = p.section.name if p.section is not None else "shallow_sources"
	bar_idx = p.section.bar if p.section is not None else 0
	chunk = SEQS[sec][bar_idx * 16:(bar_idx + 1) * 16]
	for i, val in enumerate(chunk):
		clamped = max(0.0, min(1.0, val))
		pitch = PITCHES[min(len(PITCHES) - 1, int(clamped * len(PITCHES)))]
		p.note(pitch=pitch, beat=i * 0.25, velocity=round(46 + clamped * 70), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony beneath the 1/f line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
