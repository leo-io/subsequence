"""Didactic example 02 - MelodicState tonal context, register, and rests.

Focuses exclusively on ``MelodicState`` constructor configuration and how
omitted vs explicit tonal arguments behave across section key changes:

- ``key`` and ``mode`` omitted (``None``): Defers to the active section or
  composition key and scale via ``configure_defaults()`` on every bar rebuild.
  When a ``Form`` section overrides ``key`` and ``scale`` (here shifting from
  ``G aeolian`` in bars 1-8 to ``Bb lydian`` in bars 9-16), the pitch pool and
  tonic re-track automatically while the 4-note melodic ``history`` carries on.
- Explicit ``key`` and ``mode``: Locks a state permanently to its constructor
  tonal centre and scale mode (``G minor_pentatonic`` and ``G harmonic_minor``)
  even when surrounding sections change key or scale.
- ``low`` and ``high``: Inclusive MIDI note boundaries defining the hard
  candidate pitch pool register (bass ``38..55``, mid ``58..74``, high
  ``72..88``).
- ``rest_probability``: Step-by-step probability (``0.0`` to ``1.0``) that
  ``choose_next()`` emits ``None`` (a rest), demonstrated both statically
  and modulated across 4-bar windows.

Renders 16 bars to ``02_melodic_state_basics.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

INHERITED_CHANNEL = 1
BASS_STATE_CHANNEL = 2
HIGH_BREATH_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="G", scale="aeolian", seed=19)

# Bars 1-8 run in G aeolian; bars 9-16 move the section context to Bb lydian.
composition.form([
	subsequence.Section("g_aeolian", bars=8),
	subsequence.Section("bb_lydian", bars=8, key="Bb", scale="lydian"),
])

# 1. key=None, mode=None: tracks G aeolian in bars 1-8 and Bb lydian in bars 9-16.
inherited_mid_state = subsequence.MelodicState(
	key=None,
	mode=None,
	low=58,
	high=74,
	rest_probability=0.15,
)

# 2. Explicit key and mode with rest_probability=0.0: stays locked in G minor_pentatonic.
locked_bass_state = subsequence.MelodicState(
	key="G",
	mode="minor_pentatonic",
	low=38,
	high=55,
	rest_probability=0.0,
)

# 3. High register with explicit G harmonic_minor colour and 40% rest probability.
high_breath_state = subsequence.MelodicState(
	key="G",
	mode="harmonic_minor",
	low=72,
	high=88,
	rest_probability=0.4,
)

REST_CURVE = [0.0, 0.25, 0.5, 0.7]


@composition.pattern(channel=INHERITED_CHANNEL, beats=4)
def mid_inherited_line (p: subsequence.PatternBuilder) -> None:

	"""Mid-register voice tracking section key/scale and modulating rest_probability."""

	inherited_mid_state.rest_probability = REST_CURVE[(p.cycle // 4) % len(REST_CURVE)]
	p.melody(state=inherited_mid_state, spacing=0.25, velocity=(70, 96), duration=0.2)


@composition.pattern(channel=BASS_STATE_CHANNEL, beats=4)
def low_locked_line (p: subsequence.PatternBuilder) -> None:

	"""Low register permanently locked to G minor_pentatonic with zero rests."""

	p.melody(state=locked_bass_state, spacing=0.5, velocity=88, duration=0.45)


@composition.pattern(channel=HIGH_BREATH_CHANNEL, beats=4)
def high_sparse_line (p: subsequence.PatternBuilder) -> None:

	"""High register permanently locked to G harmonic_minor with 40% rest probability."""

	p.melody(state=high_breath_state, spacing=0.5, velocity=(62, 88), duration=0.35)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
