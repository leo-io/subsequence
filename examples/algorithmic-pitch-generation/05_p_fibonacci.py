"""Didactic example 05 - p.fibonacci modular Pisano melodic cycles.

Demonstrates ``PatternBuilder.fibonacci()`` across four sections comparing
starting pairs ``(a, b)``, varying ``modulus``, omitting ``count=None`` for
natural Pisano periods, and supplying a custom ``mapping(value, index)``
callback with rests and velocity shaping.

Renders 16 bars to ``05_p_fibonacci.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 66
POOL = [60, 63, 65, 67, 70]

composition = subsequence.Composition(bpm=112, key="C", scale="minor_pentatonic", seed=SEED)
composition.form([
	subsequence.Section("starting_pairs", bars=4),
	subsequence.Section("moduli", bars=4),
	subsequence.Section("pisano_periods", bars=4),
	subsequence.Section("custom_mapping", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


def _custom_mapping (value: int, index: int) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map Fibonacci values to pitches with velocity shaping and rests."""

	if index % 4 == 3:
		return None
	pitch = POOL[value % len(POOL)] + (12 if value >= len(POOL) else 0)
	return (pitch, 68 + (value % 5) * 9, 0.22 if index % 2 == 0 else 0.14)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Compare starting pairs, modulus, Pisano periods, and custom mapping."""

	sec = p.section.name if p.section is not None else "starting_pairs"
	if sec == "starting_pairs":
		p.fibonacci(POOL, count=16, a=0 if (p.cycle % 4) < 2 else 1, b=1, spacing=0.25, velocity=(70, 90), duration=0.2)
	elif sec == "moduli":
		p.fibonacci(POOL, modulus=(3, 5, 7, 7)[p.cycle % 4], count=16, spacing=0.25, velocity=(70, 90), duration=0.2)
	elif sec == "pisano_periods":
		p.fibonacci(POOL, modulus=(3, 5, 7, 5)[p.cycle % 4], count=None, spacing=None, velocity=(70, 90), duration=0.18)
	else:
		mapping = None if (p.cycle % 4) < 2 else _custom_mapping
		p.fibonacci(POOL, modulus=7, count=16, spacing=0.25, mapping=mapping, velocity=(70, 90), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle minor harmony behind the Fibonacci cycles."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
