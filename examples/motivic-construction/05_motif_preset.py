"""Didactic example 05 - Motif.preset world-rhythm timelines.

Demonstrates ``Motif.preset(name, pitch, length, velocities, durations)``
with ``"son_clave_3_2"`` and ``"bossa_nova_clave"``, paired with warm chords
and bass so the world-rhythm timelines sit in a full musical bed.

Renders 16 bars to ``05_motif_preset.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CLAVE_CHANNEL = 1
BOSSA_CHANNEL = 2
CHORD_CHANNEL = 3
BASS_CHANNEL = 4

composition = subsequence.Composition(bpm=118, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

SON_4 = subsequence.Motif.preset("son_clave_3_2", pitch=75, length=4.0, durations=0.15, velocities=(78, 96))
BOSSA_4 = subsequence.Motif.preset("bossa_nova_clave", pitch=37, length=4.0, durations=0.15, velocities=(68, 84))
SON_8 = subsequence.Motif.preset(
	"son_clave_3_2",
	pitch=75,
	length=8.0,
	velocities=[104, 78, 92, 76, 98],
	durations=[0.25, 0.15, 0.2, 0.15, 0.3],
)


@composition.pattern(channel=CLAVE_CHANNEL, beats=4)
def son_part (p: subsequence.PatternBuilder) -> None:

	"""Alternate 4-beat and 8-beat son clave timelines."""

	phase = p.cycle % 4
	if phase < 2:
		p.motif(SON_4)
	elif phase == 2:
		p.motif(SON_8.slice(0.0, 4.0))
	else:
		p.motif(SON_8.slice(4.0, 8.0))


@composition.pattern(channel=BOSSA_CHANNEL, beats=4)
def bossa_part (p: subsequence.PatternBuilder) -> None:

	"""Layer the bossa nova clave preset underneath."""

	p.motif(BOSSA_4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm chords framing the clave interlock."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 68), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground the groove with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.8, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
