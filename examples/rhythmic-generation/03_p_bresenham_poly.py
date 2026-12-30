"""Example 03 - p.bresenham_poly interlocking multi-voice rhythms.

Showcases ``PatternBuilder.bresenham_poly()`` assigning mutually exclusive
steps across voices, contrasting weights summing below and above ``1.0``,
``grid=12`` triplet feel vs ``grid=16``, per-part velocity maps, and
``no_overlap=True`` - framed by voice-led harmony and bass.

Renders 16 bars to ``03_p_bresenham_poly.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(style="aeolian_minor", cycle_beats=8, key_pull=0.35)
composition.form([
	subsequence.Section("open", bars=4, energy=0.45),
	subsequence.Section("scaled", bars=4, energy=0.70),
	subsequence.Section("triplets", bars=4, energy=0.80),
	subsequence.Section("anchored", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def pad (p, chord):

	"""Voice-led chords tracing the minor modal vamp."""

	low = int(52 + p.energy * 14)
	p.broken_chord(chord, root=60, order=[0, 1, 2] if p.energy < 0.65 else [0, 2, 1, 3], spacing=1.0 if p.energy < 0.65 else 0.5, velocity=(low, low + 14), duration=0.85)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Octave-leaping bass figure grounding the interlocking percussion."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=0.9, velocity=(86, 100))
	p.note(root + 12, beat=1.5, duration=0.5, velocity=(72, 86))
	p.note(root, beat=2.5, duration=0.9, velocity=(80, 94))


@composition.pattern(channel=10, beats=4)
def poly_drums (p):

	"""Interlock kick, snare, and hi-hat via p.bresenham_poly."""

	name = p.section.name if p.section else "open"

	if name == "open":
		p.bresenham_poly(
			{KICK: 0.25, SNARE: 0.25},
			velocity=94,
			duration=0.12,
			grid=16,
		)

	elif name == "scaled":
		p.bresenham_poly(
			{KICK: 0.6, SNARE: 0.6, HAT: 0.4},
			velocity={KICK: 112, SNARE: 92, HAT: 70},
			duration=0.12,
			grid=16,
		)

	elif name == "triplets":
		p.bresenham_poly(
			{KICK: 0.4, SNARE: 0.3, HAT: 0.5},
			velocity={KICK: 108, SNARE: 88, HAT: 68},
			duration=0.12,
			grid=12,
			probability=0.8,
		)

	else:
		p.hit_steps(KICK, [0], velocity=(110, 120), duration=0.12)
		p.bresenham_poly(
			{KICK: 0.5, SNARE: 0.5, HAT: 0.4},
			velocity={KICK: 106, SNARE: 88, HAT: 68},
			duration=0.12,
			grid=16,
			no_overlap=True,
		)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
