"""Didactic example 02 - MelodicState tonal context, register, and rests.

Demonstrates ``MelodicState`` inheriting active section key/scale when
``key=None, mode=None``, contrasting against states locked to explicit modes
and registers (bass ``G minor_pentatonic``, high ``G harmonic_minor``) with
varying ``rest_probability``.

Renders 16 bars to ``02_melodic_state_basics.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

INHERITED_CHANNEL = 1
BASS_CHANNEL = 2
HIGH_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="G", scale="aeolian", seed=19)
composition.form([
	subsequence.Section("g_aeolian", bars=8, key="G", scale="aeolian"),
	subsequence.Section("bb_lydian", bars=8, key="Bb", scale="lydian"),
], loop=True)

INHERITED_MID = subsequence.MelodicState(key=None, mode=None, low=58, high=74, rest_probability=0.15)
LOCKED_BASS = subsequence.MelodicState(key="G", mode="minor_pentatonic", low=38, high=55, rest_probability=0.0)
HIGH_BREATH = subsequence.MelodicState(key="G", mode="harmonic_minor", low=72, high=88, rest_probability=0.4)

REST_CURVE = [0.0, 0.2, 0.4, 0.6]


@composition.pattern(channel=INHERITED_CHANNEL, beats=4)
def mid_inherited_line (p: subsequence.PatternBuilder) -> None:

	"""Track section key/scale automatically while shaping rest_probability."""

	INHERITED_MID.rest_probability = REST_CURVE[(p.cycle // 4) % len(REST_CURVE)]
	p.melody(state=INHERITED_MID, spacing=0.25, velocity=(68, 94), duration=0.2)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def low_locked_line (p: subsequence.PatternBuilder) -> None:

	"""Stay locked to G minor_pentatonic in the bass register."""

	p.melody(state=LOCKED_BASS, spacing=0.5, velocity=(80, 94), duration=0.44)


@composition.pattern(channel=HIGH_CHANNEL, beats=4)
def high_sparse_line (p: subsequence.PatternBuilder) -> None:

	"""Add sparse upper G harmonic_minor colour tones."""

	p.melody(state=HIGH_BREATH, spacing=0.5, velocity=(58, 82), duration=0.35)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
