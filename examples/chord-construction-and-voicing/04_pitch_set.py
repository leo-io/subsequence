"""Didactic example 04 - PitchSet: fixed absolute MIDI sonorities.

Demonstrates ``subsequence.PitchSet(pitches)`` for fixed absolute MIDI
sonorities that ignore the ``root`` argument of ``.tones(root=...)`` and
``p.chord(..., root=...)``, while still honouring ``inversion`` and ``count``.

``PitchSet`` stores a sorted tuple without deduplicating repeated pitches.
Four sections showcase the sonority at its written register, rotated by
``inversion=1``, widened with ``count=7``, and lightly arpeggiated over a
low C pedal and quiet moving inner voice.

Renders 16 bars to ``04_pitch_set.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

SONORITY = subsequence.PitchSet([69, 60, 65, 74, 60])

composition = subsequence.Composition(bpm=84, key="C", scale="ionian", seed=4)
composition.form([
	subsequence.Section("written", bars=4),
	subsequence.Section("first_inversion", bars=4),
	subsequence.Section("wide_stack", bars=4),
	subsequence.Section("broken_halo", bars=4),
], loop=True)
composition.harmony(style="suspended", cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def sonority_pad (p: subsequence.PatternBuilder) -> None:

	"""Place the fixed PitchSet across sections, rotating inversion and count."""

	name = p.section.name if p.section is not None else "written"
	if name == "written":
		p.chord(SONORITY, root=48 if p.cycle % 2 == 0 else 72, velocity=(64, 80), legato=0.88)
	elif name == "first_inversion":
		p.strum(SONORITY, root=60, inversion=1, spacing=0.06, direction="low_to_high", velocity=(66, 82), legato=0.9)
	elif name == "wide_stack":
		p.chord(SONORITY, root=60, count=7, velocity=(62, 78), legato=0.92)
	else:
		p.strum(SONORITY, root=60, inversion=p.cycle % 2, spacing=0.05, direction="high_to_low", velocity=(60, 76), detached=0.2)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def pedal_bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground the fixed upper cluster with a slow harmonic bass."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(82, 92), duration=3.5)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def shimmer (p: subsequence.PatternBuilder) -> None:

	"""Ripple through the PitchSet tones as a gentle upper texture."""

	if p.section is not None and p.section.name in ("wide_stack", "broken_halo"):
		tones = SONORITY.tones(count=5)
		p.arpeggio(tones, beat=0.5, span=3.0, spacing=0.5, velocity=(52, 68), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
