"""Didactic example 07 - Approach, harmony window, and resolution.

Demonstrates ``Approach(ChordTone("third"))`` alongside ``p.harmony.chord``
and ``p.harmony.next_chord`` to craft three classic non-chord-tone treatments
across three sections:

- ``anticipation``: upcoming chord tone enters ``0.5`` beats early.
- ``suspension``: held tone prepares before the boundary and resolves by step.
- ``chromatic_approach``: ``Approach`` resolves up one semitone into the next
  chord's third.

Renders 16 bars to ``07_approach_and_resolution.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

APPROACH_MOTIF = subsequence.Motif(
	events=[
		subsequence.MotifEvent(
			beat=3.5,
			pitch=subsequence.Approach(subsequence.ChordTone("third")),
			duration=0.45,
			velocity=86,
		),
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("anticipation", bars=5),
	subsequence.Section("suspension", bars=5),
	subsequence.Section("chromatic_approach", bars=6),
], loop=True)
composition.harmony(progression=[1, 6, 4, 5], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def dissonance_treatments (p: subsequence.PatternBuilder) -> None:

	"""Render anticipation, suspension, and chromatic Approach across sections."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	if current is None or upcoming is None:
		return

	curr_tones = current.tones(root=60, count=3)
	next_tones = upcoming.tones(root=60, count=3)
	sec_name = p.section.name if p.section is not None else "anticipation"

	if sec_name == "anticipation":
		p.note(curr_tones[0], beat=0.0, duration=2.9, velocity=(72, 84))
		p.note(next_tones[0], beat=3.5, duration=0.45, velocity=(78, 92))
	elif sec_name == "suspension":
		p.note(curr_tones[0], beat=0.0, duration=1.8, velocity=(70, 82))
		p.note(curr_tones[2], beat=2.0, duration=2.5, velocity=(76, 88))
		p.note(next_tones[1], beat=0.5, duration=1.0, velocity=(68, 80))
	else:
		p.note(curr_tones[0], beat=0.0, duration=2.9, velocity=(72, 84))
		p.motif(APPROACH_MOTIF, beat=0.0, root=60)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chord_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each active chord softly beneath the resolution line."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 66), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.2, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
