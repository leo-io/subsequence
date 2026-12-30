"""Didactic example 07 - comp.set_bpm and comp.target_bpm tempo ramps.

Demonstrates ``comp.set_bpm(140)`` for an instant jump at bar 5 followed by
eased ``comp.target_bpm()`` accelerando and ritardando ramps over C-major
harmony and bass.

Renders 16 bars to ``07_comp_set_bpm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=100, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4)


@composition.pattern(channel=1, bars=1)
def tempo_pulse (p, chord):

	"""Trigger instant jump, ease_in_out accelerando, and s_curve ritardando."""

	if p.bar == 4:
		composition.set_bpm(140)
	elif p.bar == 8:
		composition.target_bpm(160, bars=4, shape="ease_in_out")
	elif p.bar == 12:
		composition.target_bpm(100, bars=4, shape="s_curve")

	tones = chord.tones(root=60, count=4)
	for beat in range(4):
		vel = (88, 102) if beat == 0 else (64, 78)
		pitch = tones[-1] + 12 if beat == 0 else tones[beat % len(tones)]
		p.note(pitch, beat=float(beat), duration=0.4, velocity=vel)


@composition.pattern(channel=2, bars=1)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.broken_chord(chord, root=36, order=[0, 2, 1, 2], spacing=1.0, duration=0.65, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
