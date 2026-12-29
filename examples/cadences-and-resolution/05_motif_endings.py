"""Didactic example 05 - Motif.generate melodic closure (cadence= and end_on=).

Demonstrates the two closing parameters of ``Motif.generate()``:

- ``cadence``: Uses the cadence descriptor's ``close_degree`` (melodic only;
  does not modify harmony).
- ``end_on``: Sets an explicit closing scale degree such as ``3`` or
  ``Degree(1, octave=1)``.

Passing both together raises ``ValueError``. Six one-bar phrases share the
same rhythm and seed over matched two-beat A-minor cadential pairs, leaving
two bars of tonic breathing room before repeating. Placed with ``fit=0.0`` so
every closing degree rings verbatim.

Renders 16 bars to ``05_motif_endings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PAD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=96, key="A", scale="minor", seed=73)
composition.harmony(cycle_beats=2)
composition.form([subsequence.Section("study", bars=16)])

CYCLE = ["iv", "V", "V", "i", "iv", "i", "V", "VI", "V", "i", "iv", "i", "i", "i", "i", "i"]
composition.section_chords("study", subsequence.progression(CYCLE * 2, beats=2))

SHARED_RHYTHM = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]


def _make_close (**closing: object) -> subsequence.Motif:

	"""Generate the shared A-minor phrase with a single closing override."""

	return subsequence.Motif.generate(
		rhythm=SHARED_RHYTHM,
		length=4.0,
		scale="minor",
		velocities=(74, 94),
		durations=0.45,
		seed=19,
		**closing,  # type: ignore[arg-type]
	)


VARIANTS = [
	_make_close(cadence="open"),
	_make_close(cadence="strong"),
	_make_close(cadence="soft"),
	_make_close(cadence="fakeout"),
	_make_close(end_on=3),
	_make_close(end_on=subsequence.Degree(1, octave=1)),
]


@composition.pattern(channel=PAD_CHANNEL, beats=2, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the matching two-beat harmonic cadence beneath each phrase."""

	p.chord(chord, root=57, count=3, velocity=(60, 74), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=2)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support each harmonic arrival with its bass root."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(82, 92), duration=1.6)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Place one closing motif per bar with fit=0.0, resting on bars 7-8."""

	index = p.cycle % 8
	if index < len(VARIANTS):
		p.motif(VARIANTS[index], root=69, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
