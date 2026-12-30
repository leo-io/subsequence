"""Didactic example 08 - independent pattern RNG streams.

Demonstrates how ``composition.seed`` and ``composition.seed_for(name)`` give
each registered pattern its own deterministic ``p.rng`` stream keyed by pattern
name rather than registration order:

- ``lead`` draws chord-tone pitch choices from its own stream.
- ``bass`` draws only the displacement from its own stream. An on-time
  response plays a fifth above the bass. A half-beat delay selects the octave.

Renaming, reordering, or adding a pattern never disturbs another pattern's
sequence.  Adjust ``DISPLACEMENTS`` or ``SEED`` to explore alternate takes.

Run: ``uv run python examples/stateful-composition/08_random_streams.py``
Inputs: none.
Expected output: prints the composition seed and derived per-pattern seeds,
and renders 16 bars to ``08_random_streams.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SEED = 42
LEAD_CHANNEL = 1
BASS_CHANNEL = 2
PAD_CHANNEL = 3

# Musical choices owned independently by the bass pattern's RNG stream.
DISPLACEMENTS = (0.0, 0.5)
FIFTH_SEMITONES = 7

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=SEED)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p, chord):

	"""Decision 1: choose upper chord-tone pitches from the lead stream."""

	tones = chord.tones(root=62, count=5)
	for beat in range(4):
		p.note(p.rng.choice(tones), beat=float(beat), duration=0.45, velocity=(72, 92))


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p, chord):

	"""Decision 2: displace the second bass hit independently of the lead."""

	low = chord.bass_note(48, octave_offset=-1)
	beat_offset = p.rng.choice(DISPLACEMENTS)
	response_pitch = low + FIFTH_SEMITONES if beat_offset == 0.0 else chord.root_note(48)

	p.note(low, beat=0.0, duration=1.8, velocity=(82, 94))
	p.note(response_pitch, beat=2.0 + beat_offset, duration=1.2, velocity=(68, 80))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle D-minor harmony tying both seeded streams together."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	print("Composition seed:", composition.seed)
	for name in ("lead", "bass"):
		print(f"  seed_for({name!r}): {composition.seed_for(name)}")
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
