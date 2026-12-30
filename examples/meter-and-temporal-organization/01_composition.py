"""Build a 7/8 ostinato from pulse groups and a quarter-note tempo.

Change GROUPS to (2, 2, 3) to move the accents, or (3, 3) for 6/8.
At 120 BPM each eighth lasts 250 ms. Keep the upper articulation near
160 ms as tempo changes, leaving a gap even at faster tempos.

Run: ``uv run python examples/meter-and-temporal-organization/01_composition.py``
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BPM = 120
GROUPS = (3, 2, 2)
DENOMINATOR = 8
UNIT_BEATS = 4 / DENOMINATOR
GATE_BEATS = min(0.160 * BPM / 60, UNIT_BEATS * 0.85)

composition = subsequence.Composition(
	bpm=BPM, time_signature=(sum(GROUPS), DENOMINATOR), key="C", scale="major", seed=42,
)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=composition.bar_beats)


@composition.pattern(channel=1, bars=1)
def metric_pulse (p, chord):

	"""Accent the first subdivision of each group."""

	tones = chord.tones(root=60, count=4)
	step = 0
	for size in GROUPS:
		for offset in range(size):
			velocity = (96, 108) if offset == 0 else (60, 72)
			p.note(tones[step % len(tones)], beat=step * UNIT_BEATS, duration=GATE_BEATS, velocity=velocity)
			step += 1


@composition.pattern(channel=2, bars=1)
def bass (p, chord):

	"""Leave one subdivision free before the next chord."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=p.bar_beats - UNIT_BEATS, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
