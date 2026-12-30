"""Didactic example 03 - su.offbeatness supporting-pulse control.

Demonstrates ``subsequence.sequence_utils.offbeatness(onsets, grid)`` counting
how many 0-based onset indices in a 16-step bar (``grid=16``) fall on pulses
coprime to 16 (``{1, 3, 5, 7, 9, 11, 13, 15}``).

Data flow (producer before consumer):
- ``offbeat_rhythm`` measures the active onset list with ``su.offbeatness()``,
  preserves the source rhythm's own dynamics, and stores the count in
  ``p.data["offbeat_count"]``.
- ``pulse_guide`` reads ``p.data["offbeat_count"]`` and strengthens a
  quarter-note supporting pulse whenever the source rhythm pulls off the grid.

Change ``ON_GRID``, ``ONE_OFFBEAT``, or ``ALL_OFFBEAT`` to test other 16-step
patterns; because ``offbeat_rhythm`` is registered first, it always updates
``p.data`` before ``pulse_guide`` runs on the same cycle.

Run: ``uv run python examples/rhythmic-analysis/03_su_offbeatness.py``
Inputs: none.
Expected output: renders 8 bars to ``03_su_offbeatness.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
# 0-based 16th-note step indices (0 = beat 1, 4 = beat 2, 8 = beat 3, 12 = beat 4).
ON_GRID = [0, 4, 8, 12]       # 0 coprime pulses (all on divisor metres)
ONE_OFFBEAT = [0, 5, 8, 12]   # 1 coprime pulse (step 5)
ALL_OFFBEAT = [1, 3, 5, 7]    # 4 coprime pulses (all odd 16th steps)

SOURCE_VELOCITY = (78, 88)
BASE_PULSE_VELOCITY = 44
VELOCITY_PER_OFFBEAT = 15

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def offbeat_rhythm (p, chord):

	"""Play the source rhythm at steady dynamics and publish its offbeat count."""

	if p.cycle < 2:
		active = ON_GRID
	elif p.cycle < 5:
		active = ONE_OFFBEAT
	else:
		active = ALL_OFFBEAT

	p.data["offbeat_count"] = su.offbeatness(active, GRID)
	tones = chord.tones(root=60, count=4)
	p.sequence(active, tones, grid=GRID, velocities=SOURCE_VELOCITY, durations=0.28)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.repeat(chord.bass_note(48, octave_offset=-1), spacing=2.0, velocity=(78, 90), duration=1.4)


@composition.pattern(channel=10, beats=4)
def pulse_guide (p):

	"""Strengthen the quarter-note reference pulse as offbeatness rises."""

	count = int(p.data.get("offbeat_count", 0))
	pulse_vel = min(116, BASE_PULSE_VELOCITY + count * VELOCITY_PER_OFFBEAT)
	p.hit_steps(42, ON_GRID, grid=GRID, velocity=(pulse_vel - 4, pulse_vel + 4), duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
