"""Higher-level musical composition example 03 - harmonic boundary resolution.

Support: **Partial**. Subsequence does not run an automatic
dissonance-resolution engine. Preparation, sustaining across a chord change,
and resolution timing are authored explicitly via ``p.harmony`` queries.

Parameters demonstrated:

- ``p.harmony.chord_at(beat)`` / ``p.harmony.next_chord(beat)`` /
  ``p.harmony.until_change(beat)``: Query the active chord boundary.
- ``Degree`` / ``ChordTone`` / ``Approach(target)``: Express preparation,
  resolution, and chromatic half-step approach targets.
- Note ``duration``: Hold a prepared consonant tone across the 2-beat
  harmonic boundary to create a suspension.

Three phases across 16 bars over a fixed 2-beat progression:

1. **Suspension (bars 1-6)**: Prepare a consonant tone before the boundary,
   sustain it across beat ``2.0``, and resolve down a step on beat ``2.5``.
2. **Chromatic approach (bars 7-12)**: Place ``Approach(ChordTone("third"))``
   ``0.5`` beats before the harmonic change.
3. **Delayed resolution (bars 13-16)**: Resolve ``1.0`` beat after the
   harmonic change (beat ``3.0``).

Renders 16 bars to ``03_boundary_resolution.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
LINE_CHANNEL = 2

composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=3)

two_beat_prog = subsequence.progression(
	["I", "IV", "V", "I", "vi", "ii", "V", "I"],
	beats=2.0,
)
composition.harmony(progression=two_beat_prog)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def harmonic_bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the fixed 2-beat chord changes so boundaries fall at beats 0 and 2."""

	if p.harmony is None:
		return

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.chord(active, root=48, count=3, velocity=64, duration=1.9, beat=beat)


@composition.pattern(channel=LINE_CHANNEL, beats=4)
def boundary_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Contrast suspension, chromatic approach, and delayed resolution."""

	if p.harmony is None:
		return

	current = p.harmony.chord_at(0.0)
	upcoming = p.harmony.next_chord
	until = p.harmony.until_change
	assert current is not None and upcoming is not None
	assert until == 2.0

	current_tones = current.tones(root=60, count=3)
	next_tones = upcoming.tones(root=60, count=3)

	if p.bar < 6:
		# Phase 1: 4-3 / 9-8 style suspension.
		# Prepare a consonant tone before the boundary and sustain past beat 2.0.
		candidates = [(note, note - step) for note in current_tones for step in (1, 2)
			if note % 12 not in {tone % 12 for tone in next_tones}
			and (note - step) % 12 in {tone % 12 for tone in next_tones}]
		assert candidates, "Expected a prepared suspension resolving down a step"
		prep_pitch, target = candidates[0]
		p.note(prep_pitch, beat=1.0, velocity=84, duration=1.5)
		# Resolve down a step to a tone of the new chord on beat 2.5.
		p.note(target, beat=2.5, velocity=80, duration=1.25)

	elif p.bar < 12:
		# Phase 2: chromatic Approach 0.5 beats before the change.
		third_tone = subsequence.ChordTone("third")
		approach = subsequence.Approach(third_tone)
		assert approach.target == third_tone

		lead_in_motif = subsequence.Motif.from_events(
			[
				subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=82, duration=1.25),
				subsequence.MotifEvent(beat=1.5, pitch=approach, velocity=86, duration=0.45),
				subsequence.MotifEvent(beat=2.0, pitch=third_tone, velocity=90, duration=1.5),
			],
			length=4.0,
		)
		p.motif(lead_in_motif, root=60, fit=0.0)

	else:
		# Phase 3: delayed resolution resolving 1.0 beat after the harmonic change.
		held_pitch = current_tones[-1]
		p.note(held_pitch, beat=1.0, velocity=84, duration=2.0)
		target = next_tones[1] if len(next_tones) > 1 else next_tones[0]
		p.note(target, beat=3.0, velocity=80, duration=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
