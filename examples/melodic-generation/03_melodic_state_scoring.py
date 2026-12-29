"""Didactic example 03 - MelodicState scoring dials and custom factors.

Demonstrates ``MelodicState`` soft scoring dials (``nir_strength``,
``chord_weight``, ``pitch_diversity``, ``tessitura_strength``) and attaching a
custom ``ScoringContext`` factor favouring tonic notes on integer beats.

Paired with warm A-minor harmony and bass so every weighted choice sings in
tonal context.

Renders 16 bars to ``03_melodic_state_scoring.mid``.
"""

import pathlib

import subsequence
import subsequence.melodic_state as ms

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="A", scale="aeolian", seed=31)
composition.form([
	subsequence.Section("neutral", bars=4),
	subsequence.Section("nir_and_chord", bars=4),
	subsequence.Section("diversity_and_center", bars=4),
	subsequence.Section("custom_factor", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)


def beat_tonic_factor (state: subsequence.MelodicState, ctx: ms.ScoringContext) -> float:

	"""Strongly favour the tonic pitch class on integer quarter beats."""

	_ = state
	if ctx.beat is not None and ctx.beat % 1.0 == 0.0 and ctx.candidate % 12 == ctx.tonic_pc:
		return 6.0
	return 1.0


STUDY_STATE = subsequence.MelodicState(key="A", mode="aeolian", low=57, high=81)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def scored_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Activate different combinations of MelodicState scoring dials per section."""

	sec_name = p.section.name if p.section is not None else "neutral"
	if sec_name == "neutral":
		STUDY_STATE.nir_strength = 0.0
		STUDY_STATE.chord_weight = 0.0
		STUDY_STATE.pitch_diversity = 1.0
		STUDY_STATE.tessitura_strength = 0.0
		STUDY_STATE.factors = list(ms.DEFAULT_FACTORS)
	elif sec_name == "nir_and_chord":
		STUDY_STATE.nir_strength = 0.9
		STUDY_STATE.chord_weight = 0.9
		STUDY_STATE.pitch_diversity = 0.8
		STUDY_STATE.tessitura_strength = 0.0
		STUDY_STATE.factors = list(ms.DEFAULT_FACTORS)
	elif sec_name == "diversity_and_center":
		STUDY_STATE.nir_strength = 0.7
		STUDY_STATE.chord_weight = 0.6
		STUDY_STATE.pitch_diversity = 0.15
		STUDY_STATE.tessitura_strength = 0.9
		STUDY_STATE.factors = list(ms.DEFAULT_FACTORS)
	else:
		STUDY_STATE.nir_strength = 0.8
		STUDY_STATE.chord_weight = 0.7
		STUDY_STATE.pitch_diversity = 0.35
		STUDY_STATE.tessitura_strength = 0.65
		STUDY_STATE.factors = list(ms.DEFAULT_FACTORS) + [beat_tonic_factor]

	p.melody(state=STUDY_STATE, spacing=0.25, velocity=(68, 98), duration=0.2, chord_tones=chord.tones(root=57, count=4))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle A-minor harmony beneath the scored line."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
