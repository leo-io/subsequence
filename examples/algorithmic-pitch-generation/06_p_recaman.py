"""Didactic example 06 - p.recaman irregular reflected melodic trajectories.

Demonstrates ``PatternBuilder.recaman()`` isolating ``skip``, ``start``,
``octave_span`` folding, and a custom ``mapping(value, index)`` callback over
C-minor harmony and bass.

Renders 16 bars to ``06_p_recaman.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 77
POOL = [60, 62, 63, 65, 67, 68, 70]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("baseline", bars=3),
	subsequence.Section("skip_ahead", bars=3),
	subsequence.Section("shifted_start", bars=3),
	subsequence.Section("octave_spans", bars=3),
	subsequence.Section("custom_mapping", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


def _custom_mapping (value: int, index: int) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map rebased Recaman values to pitches with rests and dynamic shaping."""

	if index % 5 == 4:
		return None
	return (POOL[value % len(POOL)], 65 + (index % 4) * 11, 0.24 if value % 2 == 0 else 0.14)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Isolate skip, start, octave_span reflection, and custom mapping."""

	sec = p.section.name if p.section is not None else "baseline"
	if sec == "baseline":
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, velocity=(70, 90), duration=0.2)
	elif sec == "skip_ahead":
		p.recaman(POOL, count=16, start=0, skip=12, octave_span=2, spacing=0.25, velocity=(70, 90), duration=0.2)
	elif sec == "shifted_start":
		p.recaman(POOL, count=16, start=3, skip=0, octave_span=2, spacing=0.25, velocity=(70, 90), duration=0.2)
	elif sec == "octave_spans":
		span = p.section.bar if p.section is not None else 1
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=span, spacing=0.25, velocity=(70, 90), duration=0.2)
	else:
		p.recaman(POOL, count=16, start=0, skip=0, octave_span=2, spacing=0.25, mapping=_custom_mapping)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony beneath the Recaman line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
