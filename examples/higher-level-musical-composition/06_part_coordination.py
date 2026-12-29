"""Higher-level musical composition example 06 - part coordination and hocketing.

Demonstrates ``comp.layer()``, ``p.data``, ``p.memory``, and
``min_energy=0.7`` coordinating a hocketing bass foundation, non-colliding
chord-tone reply, and high-energy upper colour voice.

Renders 16 bars to ``06_part_coordination.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HOCKET_CHANNEL = 1
COLOUR_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=6)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)
composition.form([
	subsequence.Section("sparse", bars=8, energy=0.45),
	subsequence.Section("full", bars=8, energy=0.85),
])

FOUNDATION_CELLS: typing.List[typing.List[int]] = [[0, 3, 6, 10, 12], [0, 4, 8, 12]]
REPLY_CANDIDATES: typing.List[typing.Tuple[int, ...]] = [(2, 5, 9, 14), (1, 5, 11, 15), (2, 7, 11, 14)]


def foundation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Publish occupied steps into p.data['occupied'] and play bass notes."""

	steps = FOUNDATION_CELLS[p.bar % len(FOUNDATION_CELLS)]
	p.data["occupied"] = set(steps)
	low = chord.bass_note(48, octave_offset=-1)
	p.hit_steps(low, steps, grid=16, velocity=(82, 96), duration=0.2)


def reply (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Fill unoccupied steps while avoiding consecutive identical reply cells."""

	occupied: typing.Set[int] = p.data.get("occupied", set())
	last_reply: typing.Tuple[int, ...] = p.memory.get("last_reply", ())

	available = [tuple(s for s in cell if s not in occupied) for cell in REPLY_CANDIDATES]
	chosen = p.rng.choice([cell for cell in available if cell and cell != last_reply])
	p.memory["last_reply"] = chosen
	p.sequence(chosen, chord.tones(root=60, count=3), grid=16, velocity=(68, 82), durations=0.2)


composition.layer(foundation, reply, channel=HOCKET_CHANNEL, beats=4)


@composition.pattern(channel=COLOUR_CHANNEL, beats=4, min_energy=0.7)
def colour_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Upper arpeggiated halo entering only in the full-energy section."""

	p.arpeggio(chord, root=72, count=3, beat=0.5, span=3.0, spacing=0.5, velocity=(58, 74), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
