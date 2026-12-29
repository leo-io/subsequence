"""Didactic example 02 - p.groove and Groove.from_agr template import.

Demonstrates ``Groove.from_agr()`` loading Ableton's ``Swing 16ths 57.agr``
template (inferred and explicit grid) and applying ``p.groove(template,
strength)`` to both drums and harmonic accompaniment.

Renders 16 bars to ``02_p_groove.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
AGR_PATH = str(pathlib.Path(__file__).resolve().parents[1] / "assets" / "Swing 16ths 57.agr")

DRUM_CHANNEL = 10
CHORD_CHANNEL = 1
BASS_CHANNEL = 2

INFERRED_GROOVE = subsequence.Groove.from_agr(AGR_PATH)
EXPLICIT_GROOVE = subsequence.Groove.from_agr(AGR_PATH, grid=0.25)

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def agr_groove_demo (p: subsequence.PatternBuilder) -> None:

	"""Compare inferred vs explicit grid and strength 0.5 vs 1.0."""

	phase = (p.cycle // 4) % 4
	p.hit_steps(36, [0, 8], velocity=(88, 100))
	p.hit_steps(42, range(16), velocity=(62, 82))
	template = INFERRED_GROOVE if phase < 2 else EXPLICIT_GROOVE
	p.groove(template, strength=0.5 if phase % 2 == 0 else 1.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply the same AGR groove template to soft chord accents."""

	phase = (p.cycle // 4) % 4
	p.strum(chord, root=60, count=4, beat=0.0, spacing=0.04, direction="low_to_high", velocity=(54, 68), duration=1.8)
	p.strum(chord, root=60, count=4, beat=2.0, spacing=0.04, direction="low_to_high", velocity=(50, 64), duration=1.7)
	p.groove(INFERRED_GROOVE, strength=0.5 if phase % 2 == 0 else 1.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.8, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
