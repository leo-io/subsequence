"""Didactic example 01 - p.melody stateful melodic line generation.

Focuses exclusively on ``PatternBuilder.melody()`` and every one of its
parameters and determinism interactions:

- ``state``: Persistent module-level ``MelodicState`` carrying pitch history
  across bar boundaries so interval expectations continue across bar lines.
- ``spacing``: Beat interval between generated note onsets (quarter notes
  ``1.0``, eighth notes ``0.5``, sixteenth notes ``0.25``).
- ``velocity``: Both a fixed ``int`` level and a ``(low, high)`` uniform
  random range drawn per onset.
- ``duration``: Gate length in beats, from crisp staccato (``0.14``) to
  sustained tenuto (``0.85``).
- ``chord_tones``: MIDI pitches from the active ``Chord`` (``chord.tones()``)
  giving harmonic pull, contrasted with ``chord_tones=None`` (pure scale walk).
- ``seed`` and ``rng``:
  - ``rng``: An explicit ``random.Random`` stream advancing across calls.
  - ``seed``: Fixes the uniform random rolls for that call, NOT the output
    pitches in isolation. Exact phrase repetition requires identical scoring
    inputs as well (same pool, same ``history``, and invariant ``chord_tones``).
    When ``chord_tones`` follows changing harmony, the same ``seed`` and cleared
    ``history`` re-draw against new chord weights, adapting the phrase to each
    chord rather than repeating literal MIDI notes.

Renders 16 bars to ``01_p_melody.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
OSTINATO_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

# Persistent module-level states survive pattern rebuilds each bar.
lead_state = subsequence.MelodicState(low=60, high=79, chord_weight=0.6)
ostinato_state = subsequence.MelodicState(low=48, high=64, chord_weight=0.6)
stream_rng = random.Random(108)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle through spacing, velocity, duration, chord_tones, and rng settings."""

	phase = p.cycle % 4
	active_tones = chord.tones(root=60, count=4)

	if phase == 0:
		# Phase 0: eighth-note spacing, fixed int velocity, crisp duration, chord context.
		p.melody(
			state=lead_state,
			spacing=0.5,
			velocity=86,
			duration=0.35,
			chord_tones=active_tones,
		)

	elif phase == 1:
		# Phase 1: sixteenth-note spacing, dynamic (low, high) velocity tuple, short gate.
		p.melody(
			state=lead_state,
			spacing=0.25,
			velocity=(64, 106),
			duration=0.14,
			chord_tones=active_tones,
		)

	elif phase == 2:
		# Phase 2: quarter-note spacing, sustained duration, no chord pull (chord_tones=None).
		p.melody(
			state=lead_state,
			spacing=1.0,
			velocity=(78, 96),
			duration=0.85,
			chord_tones=None,
		)

	else:
		# Phase 3: explicit random.Random stream (rng= overrides seed= and p.rng).
		p.melody(
			state=lead_state,
			spacing=0.5,
			velocity=(72, 100),
			duration=0.42,
			chord_tones=active_tones,
			rng=stream_rng,
		)


@composition.pattern(channel=OSTINATO_CHANNEL, beats=4)
def seeded_counterline (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Contrast literal seeded repetition (invariant inputs) with chord-adapted seeding."""

	if p.cycle % 2 == 0:
		ostinato_state.history.clear()

	pair_seed = 7 + (p.cycle % 2)

	if p.cycle < 8:
		# Bars 1-8: chord_tones=None + cleared history + fixed seed pair -> every 2-bar
		# unit (bars 1-2, 3-4, 5-6, 7-8) emits the exact same MIDI pitch sequence.
		p.melody(
			state=ostinato_state,
			spacing=0.5,
			velocity=76,
			duration=0.4,
			chord_tones=None,
			seed=pair_seed,
		)

	else:
		# Bars 9-16: same seed pair and cleared history, now with live chord_tones.
		# Changing chord weights reshape candidate probabilities, so bars 9-10 and
		# 11-12 share random rolls but adapt their pitches to the active harmony.
		p.melody(
			state=ostinato_state,
			spacing=0.5,
			velocity=76,
			duration=0.4,
			chord_tones=chord.tones(root=48, count=3),
			seed=pair_seed,
		)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
