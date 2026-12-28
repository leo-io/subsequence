"""Didactic example 07 - Approach, harmony window, and resolution (Partial).

Support status: **Partial** - non-chord-tone preparation and resolution logic
is authored explicitly using ``p.harmony`` and ``Approach``; Subsequence does
not provide an automatic counterpoint solver.

Key APIs demonstrated:

- ``Approach(target)``: Resolves one semitone below ``target`` (``int``,
  ``Degree``, or ``ChordTone``). A ``ChordTone`` target reads the *next*
  chord through the harmony window so the chromatic approach lands as the
  new harmony arrives.
- ``p.harmony.chord`` / ``p.harmony.next_chord``: Explicit chord-tone lookup
  around the boundary.

Across a 4-beat boundary, three textbook dissonance treatments alternate:

- Phase 0 (anticipation): Next chord's root arrives ``0.5`` beats early and
  repeats on the boundary.
- Phase 1 (suspension): A consonant tone prepared before the boundary is held
  across via duration, then resolves down by step after the boundary.
- Phase 2 (chromatic ``Approach``): ``Approach(ChordTone("third"))`` placed
  ``0.5`` beats before the boundary resolves up one semitone into the next
  chord's third.

Renders 16 bars to ``07_approach_and_resolution.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(
	progression=[1, 6, 4, 5],
	cycle_beats=4,
)

approach_motif = subsequence.Motif(
	events=[
		subsequence.MotifEvent(
			beat=3.5,
			pitch=subsequence.Approach(subsequence.ChordTone("third")),
			duration=0.45,
			velocity=84,
		),
	],
	length=4.0,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def dissonance_treatments (p: subsequence.PatternBuilder) -> None:

	"""Render anticipation, suspension, and chromatic Approach across bars."""

	current = p.harmony.chord
	upcoming = p.harmony.next_chord
	if current is None or upcoming is None:
		return

	phase = p.cycle % 3
	curr_tones = current.tones(root=60, count=3)
	next_tones = upcoming.tones(root=60, count=3)

	if phase == 0:
		# Anticipation: target chord tone arrives 0.5 beats early and repeats.
		p.note(curr_tones[0], beat=0.0, duration=3.0, velocity=80)
		p.note(next_tones[0], beat=3.5, duration=0.45, velocity=88)

	elif phase == 1:
		# Suspension: prepare a chord tone, hold across beat 4.0, resolve down.
		prep_pitch = curr_tones[2]
		p.note(curr_tones[0], beat=0.0, duration=1.8, velocity=78)
		p.note(prep_pitch, beat=2.0, duration=2.5, velocity=84)
		p.note(next_tones[1], beat=4.5 - 4.0, duration=1.0, velocity=76)

	else:
		# Chromatic Approach: one semitone below the upcoming chord's third.
		p.note(curr_tones[0], beat=0.0, duration=3.0, velocity=80)
		p.motif(approach_motif, beat=0.0, root=60)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice the active chord so each non-chord-tone treatment is audible."""

	p.chord(chord.tones(root=48, count=3), beat=0.0, duration=3.9, velocity=56)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
