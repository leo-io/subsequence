"""Didactic example 11 - cellular automata and reaction-diffusion fields.

Demonstrates ``generate_cellular_automaton_1d()``,
``generate_cellular_automaton_2d()``, ``reaction_diffusion_1d()``, and
``su.threshold()`` paired with C-minor harmony and bass.

Renders 16 bars to ``11_simulation_fields.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
CHORD_CHANNEL = 1
BASS_CHANNEL = 2
VOICE_PITCHES = [36, 38, 42, 46]

CA1D_R30_G0 = su.generate_cellular_automaton_1d(16, rule=30, generation=0, seed=1)
CA1D_R30_G4 = su.generate_cellular_automaton_1d(16, rule=30, generation=4, seed=1)
CA1D_R90_G4 = su.generate_cellular_automaton_1d(16, rule=90, generation=4, seed=1)
CA2D_D25 = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=2, seed=1, density=0.25)
CA2D_D55 = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=2, seed=1, density=0.55)
CA2D_EXPLICIT = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=1, seed=[[1 if (r + c) % 3 == 0 else 0 for c in range(16)] for r in range(4)])
RD_FIELD = su.reaction_diffusion_1d(width=16, steps=1000)
RD_LOW = su.threshold(RD_FIELD, cutoff=0.2)
RD_HIGH = su.threshold(RD_FIELD, cutoff=0.5)

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)
composition.form([
	subsequence.Section("ca_1d", bars=4),
	subsequence.Section("ca_2d_density", bars=4),
	subsequence.Section("ca_2d_seed", bars=4),
	subsequence.Section("reaction_diffusion", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def simulation_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle 1D CA, 2D CA, and thresholded reaction-diffusion gates."""

	sec = p.section.name if p.section is not None else "ca_1d"
	if sec == "ca_1d":
		row = CA1D_R30_G0 if p.cycle == 0 else (CA1D_R30_G4 if p.cycle < 3 else CA1D_R90_G4)
		for i, cell in enumerate(row):
			if cell:
				p.note(pitch=36, beat=i * 0.25, velocity=(84, 100), duration=0.12)
	elif sec == "ca_2d_density":
		grid = CA2D_D25 if p.cycle % 2 == 0 else CA2D_D55
		for r, row in enumerate(grid):
			for i, cell in enumerate(row):
				if cell:
					p.note(pitch=VOICE_PITCHES[r], beat=i * 0.25, velocity=(72, 92), duration=0.12)
	elif sec == "ca_2d_seed":
		for r, row in enumerate(CA2D_EXPLICIT):
			for i, cell in enumerate(row):
				if cell:
					p.note(pitch=VOICE_PITCHES[r], beat=i * 0.25, velocity=(74, 92), duration=0.12)
	else:
		row = RD_LOW if p.cycle % 2 == 0 else RD_HIGH
		for i, cell in enumerate(row):
			if cell:
				p.note(pitch=42, beat=i * 0.25, velocity=(74, 92), duration=0.12)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm C-minor harmony framing the simulation gates."""

	p.chord(chord, root=60, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
