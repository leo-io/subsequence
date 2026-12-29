"""Didactic example 10 - comp.lock and comp.unlock stream pinning.

Demonstrates ``composition.lock(name)`` pinning a pattern's random stream so
the figure repeats for eight bars. Then composition.unlock(name) lets
it evolve alongside the bass.

Renders 16 bars to ``10_lock_unlock.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LOCKED_CHANNEL = 1
FREE_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="F", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)
composition.form([subsequence.Section("fixed", bars=8), subsequence.Section("free", bars=8)])
composition.lock("locked_part")


def release (info: typing.Optional[subsequence.form_state.SectionInfo]) -> None:

	"""Let the lead stream advance from the second section onwards."""

	if info is not None and info.name == "free":
		composition.unlock("locked_part")


composition.on_section(release)


@composition.pattern(channel=LOCKED_CHANNEL, bars=1)
def locked_part (p: subsequence.PatternBuilder) -> None:

	"""Draw from the same pool before and after unlocking."""

	pool = subsequence.scale_notes("F", "minor", low=65, high=75)
	for i in range(4):
		p.note(p.rng.choice(pool), beat=i * 1.0, duration=0.5, velocity=(74, 88))


@composition.pattern(channel=FREE_CHANNEL, bars=1)
def free_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Evolve freely across bars using the unlocked pattern RNG."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=1.8, velocity=(82, 94))
	beat = p.rng.choice((2.0, 2.5, 3.0))
	p.note(chord.root_note(48), beat=beat, duration=0.8, velocity=(68, 82))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle F-minor chords beneath locked and free voices."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
