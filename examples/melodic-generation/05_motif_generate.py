"""Didactic example 05 - Motif.generate reusable rhythm-first motifs.

Demonstrates ``Motif.generate()`` across named scales (late-resolved
``Degree`` values), interval masks, explicit MIDI pitch pools, and cloning a
``MelodicState`` seed without mutating its history.

Renders 16 bars to ``05_motif_generate.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
MASK_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="C", scale="minor_pentatonic", seed=12)
composition.form([
	subsequence.Section("pentatonic_scale", bars=8, scale="minor_pentatonic"),
	subsequence.Section("aeolian_scale", bars=8, scale="minor"),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)

SEED_STATE = subsequence.MelodicState(
	key="C",
	mode="dorian",
	low=48,
	high=60,
	nir_strength=0.85,
	rest_probability=0.5,
	pitch_diversity=0.3,
	tessitura_strength=0.7,
)
SEED_STATE.record(48)
SEED_STATE.record(55)

LEAD_CALL = subsequence.Motif.generate(
	rhythm=[0.0, 0.75, 1.5, 2.0, 2.5, 3.25],
	length=4.0,
	scale="minor_pentatonic",
	state=SEED_STATE,
	velocities=[98, 74, 86, 94, 72, 88],
	durations=[0.6, 0.5, 0.35, 0.4, 0.5, 0.65],
	seed=17,
)
LEAD_PHRASE = (
	LEAD_CALL
	+ LEAD_CALL.vary(notes=2, position="end", seed=5)
	+ LEAD_CALL.transpose(steps=2)
	+ LEAD_CALL.reverse()
)
MASK_MOTIF = subsequence.Motif.generate(
	rhythm=subsequence.Motif.preset("son_clave_3_2", length=8.0),
	length=8.0,
	scale=[0, 3, 7, 10],
	velocities=(68, 92),
	durations=0.7,
	seed=29,
)
BASS_POOL_MOTIF = subsequence.Motif.generate(
	rhythm=[0.0, 1.5, 2.0, 3.0, 3.5],
	length=4.0,
	scale=[36, 39, 43, 46, 48, 51],
	velocities=(80, 94),
	durations=[1.2, 0.4, 0.8, 0.4, 0.4],
	seed=41,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead_part (p: subsequence.PatternBuilder) -> None:

	"""Place the generated phrase with fit=0.0 so section scales shine."""

	p.phrase(LEAD_PHRASE, root=60, fit=0.0)


@composition.pattern(channel=MASK_CHANNEL, beats=4)
def mask_part (p: subsequence.PatternBuilder) -> None:

	"""Slice the 8-beat interval-mask motif with harmonic fit=0.7."""

	window = MASK_MOTIF.slice(0.0, 4.0) if p.cycle % 2 == 0 else MASK_MOTIF.slice(4.0, 8.0)
	p.motif(window, root=72, fit=0.7)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass_pool_part (p: subsequence.PatternBuilder) -> None:

	"""Place the explicit MIDI pool bass motif with occasional transposition."""

	variant = BASS_POOL_MOTIF if p.cycle % 4 < 3 else BASS_POOL_MOTIF.transpose(semitones=5)
	p.motif(variant, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
