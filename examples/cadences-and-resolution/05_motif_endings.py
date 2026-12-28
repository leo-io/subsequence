"""Didactic example 05 - Motif.generate melodic closure (cadence= and end_on=).

Focuses exclusively on the two closing parameters of ``Motif.generate``:

- ``cadence``: A cadence name (``"open"``, ``"strong"``, ``"soft"``,
  ``"fakeout"`` or a theory alias). **Melodic only** - it reads just
  ``cadence_formula(name).close_degree`` (``5`` for ``"open"``; ``1`` for
  ``"strong"``, ``"soft"`` and ``"fakeout"``) and never alters harmony.
- ``end_on``: An explicit closing scale degree, as an ``int`` (``3``) or a
  ``Degree`` (``Degree(1, octave=1)``, the tonic an octave up). Sugar for
  ``pins={-1: ...}``.
- Passing both ``cadence`` and ``end_on`` raises ``ValueError``.

Six variants share one rhythm, scale (A minor), ``velocities``,
``durations`` and ``seed``, so only the closing degree differs:
``cadence="open"``, ``"strong"``, ``"soft"``, ``"fakeout"``, ``end_on=3`` and
``end_on=Degree(1, octave=1)``. Each variant occupies one bar of an 8-bar
cycle (bars 7-8 rest on a tonic pad), and the cycle plays twice for 16
bars.

The bound harmony supplies the matching harmonic arrivals in 2-beat chords:
``iv V`` under the open close, ``V i`` under the strong close, ``iv i`` under
the soft close, ``V VI`` under the fakeout, then ``V i`` and ``iv i`` under
the two explicit ``end_on`` closes. The harmony is written by hand - the
melodic cadence never creates it.

Generated events are stamped with ``fit=0.7`` (strong-beat notes may snap
to chord tones), so the lead is placed with ``fit=0.0`` to preserve every
cadential degree verbatim.

Renders 16 bars to ``05_motif_endings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PAD_CHANNEL = 1
LEAD_CHANNEL = 2

composition = subsequence.Composition(bpm=96, key="A", scale="minor", seed=73)
composition.harmony(cycle_beats=2)
composition.form([subsequence.Section("study", bars=16)])

# Eight bars of 2-beat chords: iv-V, V-i, iv-i, V-VI, V-i, iv-i, i-i, i-i.
CYCLE = ["iv", "V", "V", "i", "iv", "i", "V", "VI", "V", "i", "iv", "i", "i", "i", "i", "i"]
composition.section_chords("study", subsequence.progression(CYCLE * 2, beats=2))

SHARED_RHYTHM = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]
SHARED_SEED = 19


def close_with (**closing: object) -> subsequence.Motif:

	"""Generate the shared one-bar line, varying only the closing parameter."""

	return subsequence.Motif.generate(
		rhythm=SHARED_RHYTHM,
		length=4.0,
		scale="minor",
		velocities=(78, 96),
		durations=0.45,
		seed=SHARED_SEED,
		**closing,  # type: ignore[arg-type]
	)


VARIANTS = [
	close_with(cadence="open"),
	close_with(cadence="strong"),
	close_with(cadence="soft"),
	close_with(cadence="fakeout"),
	close_with(end_on=3),
	close_with(end_on=subsequence.Degree(1, octave=1)),
]

EXPECTED_CLOSES = [
	subsequence.Degree(5),
	subsequence.Degree(1),
	subsequence.Degree(1),
	subsequence.Degree(1),
	subsequence.Degree(3),
	subsequence.Degree(1, octave=1),
]

for variant, expected in zip(VARIANTS, EXPECTED_CLOSES):
	assert [event.beat for event in variant.events] == SHARED_RHYTHM
	assert variant.events[-1].pitch == expected, (variant.events[-1].pitch, expected)

# cadence= is exactly end_on= with the cadence's close degree (melodic only).
assert close_with(cadence="open") == close_with(end_on=subsequence.cadences.cadence_formula("open").close_degree)
assert close_with(cadence="strong") == close_with(end_on=1)
assert close_with(cadence="soft") == close_with(end_on=1)
assert close_with(cadence="fakeout") == close_with(end_on=1)

# cadence= and end_on= name the same position: together they raise.
try:
	close_with(cadence="strong", end_on=1)
	raise AssertionError("cadence= with end_on= should raise ValueError")
except ValueError:
	pass


@composition.pattern(channel=PAD_CHANNEL, beats=2)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sound the bound chord so each melodic close is heard against its arrival."""

	p.chord(chord, root=48, velocity=70, duration=1.9, count=3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Place one variant per bar with fit=0.0 so the close is never snapped."""

	index = p.cycle % 8

	if index >= len(VARIANTS):
		return

	p.motif(VARIANTS[index], root=69, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
