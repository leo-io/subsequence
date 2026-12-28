"""Didactic example 01 - automatic voicings with voice_leading=True.

Compares ``voice_leading=False`` against ``voice_leading=True`` on both
``comp.pattern`` and ``comp.layer`` using the identical 4-chord progression
``["Cmaj7", "Am7", "Dm7", "G7"]``, identical starting ``root=60``, and
identical ``count=4``.

Parameters demonstrated:
- ``voice_leading``: Boolean flag on ``@composition.pattern(...)`` and
  ``composition.layer(..., voice_leading=...)``. When ``True``, each chord
  placement chooses an inversion/octave voicing that minimises movement from
  the previous chord via ``VoiceLeadingState``.
- ``p.chord(root=60, count=4, inversion=...)``: Note that when
  ``voice_leading=True``, the ``inversion`` argument is ignored by
  Subsequence's automatic voice-leading state.
- ``su.vl_distance(source, target, pitch_classes=False)``: Measures total
  literal semitone travel between consecutive voicings.

Renders 16 bars to ``01_automatic_voicings.mid``.
"""

import pathlib
import typing

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROGRESSION = ["Cmaj7", "Am7", "Dm7", "G7"]
ROOT = 60
COUNT = 4

composition = subsequence.Composition(bpm=96, key="C", scale="major", seed=42)
composition.harmony(progression=PROGRESSION, cycle_beats=4)

# Collect emitted voicings for each of the four configurations during render.
voicings: typing.Dict[str, typing.List[typing.List[int]]] = {
	"pattern_off": [],
	"pattern_on": [],
	"layer_off": [],
	"layer_on": [],
}


def _record_and_play (
	p: subsequence.PatternBuilder,
	chord: subsequence.Chord,
	label: str,
) -> None:

	"""Place a 4-note chord and record its exact MIDI pitches."""

	p.chord(chord, root=ROOT, count=COUNT, duration=3.5, velocity=78, inversion=0)
	notes = chord.tones(root=ROOT, count=COUNT, inversion=0)
	if notes:
		voicings[label].append(sorted(notes))


@composition.pattern(channel=1, beats=4, voice_leading=False)
def pattern_without_vl (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the progression in root position without voice leading."""

	_record_and_play(p, chord, "pattern_off")


@composition.pattern(channel=2, beats=4, voice_leading=True)
def pattern_with_vl (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the same progression with automatic voice leading enabled."""

	_record_and_play(p, chord, "pattern_on")


def layer_without_vl_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Layer voice without automatic voice leading."""

	_record_and_play(p, chord, "layer_off")


def layer_with_vl_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Layer voice with automatic voice leading."""

	_record_and_play(p, chord, "layer_on")


composition.layer(layer_without_vl_part, channel=3, beats=4, voice_leading=False)
composition.layer(layer_with_vl_part, channel=4, beats=4, voice_leading=True)


def total_movement (chords: typing.Sequence[typing.Sequence[int]]) -> int:

	"""Sum literal semitone vl_distance across consecutive voicings."""

	return sum(
		su.vl_distance(chords[i], chords[i + 1], pitch_classes=False)
		for i in range(len(chords) - 1)
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# Compute movement directly from the recorded voicings.
	vl_state = subsequence.voicings.VoiceLeadingState()
	raw_voicings: typing.List[typing.List[int]] = voicings["pattern_off"]
	smooth_voicings: typing.List[typing.List[int]] = []

	for raw in raw_voicings:
		smooth = vl_state.next([pitch - ROOT for pitch in raw], ROOT)
		smooth_voicings.append(smooth)

	raw_move = total_movement(raw_voicings)
	smooth_move = total_movement(smooth_voicings)

	print(f"Standalone progression raw movement:    {raw_move} semitones")
	print(f"Standalone progression smooth movement: {smooth_move} semitones")

	for label in ("pattern_off", "pattern_on", "layer_off", "layer_on"):
		if len(voicings[label]) >= 2:
			move = total_movement(voicings[label])
			print(f"{label:12s} recorded movement: {move} semitones ({len(voicings[label])} chords)")

	assert smooth_move <= raw_move, (
		f"Expected smooth movement ({smooth_move}) <= raw movement ({raw_move})"
	)
	if len(voicings["pattern_off"]) >= 2 and len(voicings["pattern_on"]) >= 2:
		assert total_movement(voicings["pattern_on"]) <= total_movement(voicings["pattern_off"])
	if len(voicings["layer_off"]) >= 2 and len(voicings["layer_on"]) >= 2:
		assert total_movement(voicings["layer_on"]) <= total_movement(voicings["layer_off"])

	print("All assertions passed.")
