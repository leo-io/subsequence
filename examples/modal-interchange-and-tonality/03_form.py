"""Didactic example 03 - comp.form tonal defaults and precedence order.

Demonstrates ``comp.form(sections, key=..., scale=...)`` and the tonal
precedence rule: ``Section`` override > ``Form`` default > ``Composition``
default.

The composition defaults to ``C ionian``, the form overrides to ``D dorian``,
and four sections selectively inherit or override ``key`` and ``scale``:
``D dorian``, ``F dorian``, ``D mixolydian``, and ``A harmonic_minor``.

Renders 16 bars to ``03_form.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
DRONE_CHANNEL = 2
CHORD_CHANNEL = 3

MOTIF = subsequence.Motif(
	events=[
		subsequence.MotifEvent(beat=b, pitch=subsequence.Degree(d), duration=dur, velocity=vel)
		for b, d, dur, vel in zip(
			[0.0, 0.75, 1.5, 2.25, 3.0],
			[1, 3, 5, 6, 7],
			[0.6, 0.6, 0.6, 0.6, 0.75],
			[94, 82, 88, 84, 80],
		)
	],
	length=4.0,
)
DRONE_MOTIF = subsequence.Motif(
	events=[subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), duration=3.7, velocity=74)],
	length=4.0,
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=11)
composition.form([
	subsequence.Section("inherit_form", bars=4, energy=0.5),
	subsequence.Section("override_key", bars=4, energy=0.55, key="F"),
	subsequence.Section("override_scale", bars=4, energy=0.6, scale="mixolydian"),
	subsequence.Section("override_both", bars=4, energy=0.65, key="A", scale="harmonic_minor"),
], key="D", scale="dorian", loop=True)
composition.harmony(cycle_beats=4)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def shared_motif (p: subsequence.PatternBuilder) -> None:

	"""Place the shared degree motif resolved against each effective mode."""

	p.motif(MOTIF, root=60, fit=0.0)


@composition.pattern(channel=DRONE_CHANNEL, beats=4)
def root_drone (p: subsequence.PatternBuilder) -> None:

	"""Sound degree 1 in a lower register so each tonic centre rings clear."""

	p.motif(DRONE_MOTIF, root=48, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Add gentle voice-led chords tracking the inherited/overridden tonality."""

	p.chord(chord, root=60, count=3, velocity=(48, 62), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
