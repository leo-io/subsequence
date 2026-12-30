"""Didactic example 05 - p.build_velocity_ramp on a syncopated grid.

Demonstrates ``PatternBuilder.build_velocity_ramp(low, high, shape, grid)``
shaping dynamics across a sparse 16-step syncopated phrase.

Key indexing detail: ``build_velocity_ramp(..., grid=16)`` returns 16 values,
one per grid step.  Passing that list directly to ``p.sequence()`` with sparse
``ONSET_STEPS`` would consume only the first entries and let rests shift the
swell unintentionally.  Instead, we sample ``ramp[step]`` for each active
onset so every note receives the dynamic level belonging to its real beat
position.

``"ease_in"`` holds back early hits to drive into the end of the bar;
``"ease_out"`` drops quickly after the downbeat accent.

Run: ``uv run python examples/dynamics-and-expression/05_p_build_velocity_ramp.py``
Inputs: none.
Expected output: renders 8 bars to ``05_p_build_velocity_ramp.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
GRID = 16
# Syncopated 16-step onset indices (rests at steps 1,2,4,5,7,9,11,12,15).
ONSET_STEPS = [0, 3, 6, 8, 10, 13, 14]
# Alternating easing curves: swell into bar line, then decay from downbeat.
SECTION_RAMPS = {
	"swell": (36, 118, "ease_in"),
	"decay": (118, 38, "ease_out"),
}

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("swell", bars=4),
	subsequence.Section("decay", bars=4),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def syncopated_swell (p, chord):

	"""Index the 16-step velocity ramp by real onset step so rests stay aligned."""

	sec_name = p.section.name if p.section is not None else "swell"
	low, high, shape = SECTION_RAMPS[sec_name]
	full_ramp = p.build_velocity_ramp(low, high, shape=shape, grid=GRID)
	step_velocities = [full_ramp[step] for step in ONSET_STEPS]

	tones = chord.tones(root=60, count=4)
	pitches = [tones[idx % len(tones)] for idx in range(len(ONSET_STEPS))]
	p.sequence(steps=ONSET_STEPS, pitches=pitches, grid=GRID, durations=0.22, velocities=step_velocities)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
