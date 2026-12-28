"""Didactic example 03 - MelodicState scoring dials isolated against a baseline.

Focuses exclusively on ``MelodicState`` soft-factor scoring and isolates each
individual dial against a single neutral baseline before combining them:

- **Neutral baseline** (``nir_strength=0.0``, ``chord_weight=0.0``,
  ``pitch_diversity=1.0``, ``tessitura_strength=0.0``): Every built-in soft
  dial returns ``1.0`` except ``range_gravity_factor``. Holding initial
  ``history=[64, 77]`` (an upward 13-semitone leap landing near the top of the
  ``57..81`` register), ``chord_tones=[57, 60, 64]`` (A minor triad), and
  ``seed=404`` constant across A/B bar pairs attributes 100% of any pitch
  difference between bar A and bar B to the single activated dial:
  1. Bars 1 vs 2 - ``nir_strength`` (``0.0`` vs ``1.0``): Narmour post-leap
     reversal, step continuation, proximity, and tonic closure.
  2. Bars 3 vs 4 - ``chord_weight`` (``0.0`` vs ``1.0``): ``1 + chord_weight``
     multiplier for A, C, and E pitch classes.
  3. Bars 5 vs 6 - ``pitch_diversity`` (``1.0`` vs ``0.05``): Exponential
     penalty ``pitch_diversity ** recent_occurrences`` across the 4-note memory.
  4. Bars 7 vs 8 - ``tessitura_strength`` (``0.0`` vs ``1.0``): Regression
     pull toward the register centre ``(57 + 81) / 2 = 69.0`` from ``77``.
  5. Bars 9 vs 10 - ``state.factors`` / ``ScoringContext``: Appending a custom
     ``beat_tonic_factor`` while keeping all four built-in dials neutral.
- **Bars 11 to 16**: Continuous multi-bar walk with all dials active together
  and history persisting freely across bar boundaries.

Renders 16 bars to ``03_melodic_state_scoring.mid``.
"""

import pathlib

import subsequence
import subsequence.melodic_state as ms

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

AB_STUDY_CHANNEL = 1

composition = subsequence.Composition(bpm=116, key="A", scale="aeolian", seed=31)

# Fixed harmonic reference (A minor triad: A, C, E) and initial leap (E4 -> F5)
# so neither changing chords nor drifting history confounds the A/B comparisons.
FIXED_CHORD_TONES = [57, 60, 64]
INITIAL_LEAP_HISTORY = [64, 77]
TRIAL_SEED = 404

study_state = subsequence.MelodicState(
	key="A",
	mode="aeolian",
	low=57,
	high=81,
)


def beat_tonic_factor (state: subsequence.MelodicState, ctx: ms.ScoringContext) -> float:

	"""Custom soft factor: strongly boost tonic pitch class on integer quarter beats."""

	_ = state
	if ctx.beat is not None and ctx.beat % 1.0 == 0.0 and ctx.candidate % 12 == ctx.tonic_pc:
		return 6.0

	return 1.0


def reset_to_neutral_baseline (state: subsequence.MelodicState) -> None:

	"""Reset dials, factors, and initial leap history to the exact neutral baseline."""

	state.nir_strength = 0.0
	state.chord_weight = 0.0
	state.pitch_diversity = 1.0
	state.tessitura_strength = 0.0
	state.factors = list(ms.DEFAULT_FACTORS)
	state.history = list(INITIAL_LEAP_HISTORY)


@composition.pattern(channel=AB_STUDY_CHANNEL, beats=4)
def isolated_dial_study (p: subsequence.PatternBuilder) -> None:

	"""Run five 2-bar (baseline vs single-dial) trials, then a 6-bar combined walk."""

	if p.cycle < 10:
		reset_to_neutral_baseline(study_state)

		if p.cycle == 1:
			# Bar 2: isolate nir_strength (compare directly against Bar 1 baseline).
			study_state.nir_strength = 1.0

		elif p.cycle == 3:
			# Bar 4: isolate chord_weight (compare directly against Bar 3 baseline).
			study_state.chord_weight = 1.0

		elif p.cycle == 5:
			# Bar 6: isolate pitch_diversity penalty (compare against Bar 5 baseline).
			study_state.pitch_diversity = 0.05

		elif p.cycle == 7:
			# Bar 8: isolate tessitura_strength pull from F5 (77) toward A4 (69).
			study_state.tessitura_strength = 1.0

		elif p.cycle == 9:
			# Bar 10: isolate custom ScoringFactor in state.factors (compare against Bar 9).
			study_state.factors.append(beat_tonic_factor)

		p.melody(
			state=study_state,
			spacing=0.25,
			velocity=86,
			duration=0.2,
			chord_tones=FIXED_CHORD_TONES,
			seed=TRIAL_SEED,
		)

	else:
		# Bars 11-16: combine all dials and custom factor in a continuous multi-bar walk.
		if p.cycle == 10:
			study_state.nir_strength = 0.75
			study_state.chord_weight = 0.6
			study_state.pitch_diversity = 0.35
			study_state.tessitura_strength = 0.65
			study_state.factors = list(ms.DEFAULT_FACTORS) + [beat_tonic_factor]
			study_state.history = list(INITIAL_LEAP_HISTORY)

		p.melody(
			state=study_state,
			spacing=0.25,
			velocity=(72, 102),
			duration=0.2,
			chord_tones=FIXED_CHORD_TONES,
		)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
