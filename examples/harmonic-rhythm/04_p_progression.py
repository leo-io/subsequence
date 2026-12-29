"""Didactic example 04 - p.progression pattern-local chord timelines.

Demonstrates ``PatternBuilder.progression(source, harmonic_rhythm, key, seed,
rng)`` creating realised pattern-local ``Progression`` timelines from both
explicit chord lists and built-in styles (``"functional_major"``).

Two sections contrast an explicit ``Dm7 - G7 - Cmaj7`` progression with a
live-seeded ``functional_major`` walk driven by ``p.rng``, paired with bass.

Renders 16 bars to ``04_p_progression.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=40)
composition.form([
	subsequence.Section("explicit_cyclic", bars=8),
	subsequence.Section("style_between", bars=8),
], loop=True)


@composition.pattern(channel=CHORD_CHANNEL, beats=16, voice_leading=True)
def progression_chords (p: subsequence.PatternBuilder) -> None:

	"""Switch between explicit cyclic rhythm and style-generated between() rhythm."""

	if p.section is not None and p.section.name == "explicit_cyclic":
		prog = p.progression(["Dm7", "G7", "Cmaj7"], harmonic_rhythm=[4.0, 2.0, 2.0], key="C")
	else:
		prog = p.progression(
			"functional_major",
			harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0),
			key="C",
		)

	# Each pattern has its own RNG. Share one realisation across the ensemble.
	p.data["progression"] = prog
	for chord, start, length in prog.events():
		p.strum(chord, root=60, count=4, beat=start, spacing=0.04, direction="low_to_high", duration=max(0.25, length - 0.15), velocity=(66, 84))


@composition.pattern(channel=BASS_CHANNEL, beats=16)
def progression_bass (p: subsequence.PatternBuilder) -> None:

	"""Anchor each pattern-local progression with bass roots."""

	prog = p.data["progression"]
	for chord, start, length in prog.events():
		p.note(chord.bass_note(48, octave_offset=-1), beat=start, duration=max(0.25, length - 0.25), velocity=(84, 96))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
