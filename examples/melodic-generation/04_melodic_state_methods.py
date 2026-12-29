"""Didactic example 04 - Fine-grained MelodicState methods and pool control.

Demonstrates ``configure_defaults()``, ``record()``, ``choose_next()``,
``clone()``, and ``set_pool()`` for manual melodic decision loops without
mutating the source state's history.

Paired with warm C-dorian harmony and bass.

Renders 16 bars to ``04_melodic_state_methods.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PRIMARY_CHANNEL = 1
BRANCH_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=114, key="C", scale="dorian", seed=55)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.3)

PRIMARY_STATE = subsequence.MelodicState(
	low=60,
	high=79,
	nir_strength=0.85,
	chord_weight=0.5,
	rest_probability=0.1,
	pitch_diversity=0.4,
	tessitura_strength=0.5,
)
QUARTAL_POOL = [53, 58, 60, 65, 67, 72, 74, 79]


@composition.pattern(channel=PRIMARY_CHANNEL, beats=4)
def manual_decision_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Drive MelodicState manually via configure_defaults, record, and choose_next."""

	PRIMARY_STATE.configure_defaults(p.key, p.scale)
	p.note(pitch=60, beat=0.0, velocity=(84, 96), duration=0.4)
	PRIMARY_STATE.record(60)
	p.note(pitch=74, beat=0.5, velocity=(88, 100), duration=0.4)
	PRIMARY_STATE.record(74)

	tones = chord.tones(root=60, count=4)
	beats = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
	for idx, beat in enumerate(beats):
		pos = idx / (len(beats) - 1)
		chosen = PRIMARY_STATE.choose_next(
			chord_tones=tones,
			rng=p.rng,
			beat=beat,
			position=pos,
			contour_target=0.75 - 0.55 * pos,
		)
		if chosen is not None:
			p.note(pitch=chosen, beat=beat, velocity=(70, 88), duration=0.36)


@composition.pattern(channel=BRANCH_CHANNEL, beats=4)
def cloned_custom_pool_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Clone PRIMARY_STATE and swap in a quartal pool on alternating bars."""

	branch = PRIMARY_STATE.clone()
	branch.rest_probability = 0.0
	if p.cycle % 2 == 1:
		branch.set_pool(QUARTAL_POOL)

	tones = chord.tones(root=60, count=4)
	for step in range(4):
		chosen = branch.choose_next(chord_tones=tones, rng=p.rng, beat=step * 1.0)
		if chosen is not None:
			p.note(pitch=chosen - 12, beat=step * 1.0, velocity=(60, 76), duration=0.8)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
