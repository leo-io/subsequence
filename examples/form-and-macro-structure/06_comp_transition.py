"""Didactic example 06 - comp.transition fills and bar-granular mutes.

Demonstrates ``Composition.transition()`` scheduling a targeted drum fill and
bar-granular pad mute before ``"chorus"``, plus a general ``before="*"`` fill
for any transition to a different section.

Paired with voice-led G-minor harmony and bass.

Renders 16 bars to ``06_comp_transition.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
PAD_CHANNEL = 2
BASS_CHANNEL = 3
DRUM_MAP = {"kick": 36, "snare": 38, "tom": 45, "crash": 49}

composition = subsequence.Composition(bpm=122, key="G", scale="minor", seed=44)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("verse", 4, energy=0.55),
	subsequence.Section("chorus", 8, energy=0.9),
], at_end="loop")
composition.section_chords("verse", ["i", "VI", "III", "VII"])
composition.section_chords("chorus", ["i", "iv", "V", "i"])

CHORUS_FILL = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, "snare", velocity=94, duration=0.25),
		subsequence.MotifEvent(0.5, "snare", velocity=100, duration=0.25),
		subsequence.MotifEvent(1.0, "tom", velocity=106, duration=0.25),
		subsequence.MotifEvent(1.5, "crash", velocity=112, duration=0.5),
	],
	length=2.0,
)
ANY_FILL = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, "snare", velocity=82, duration=0.25),
		subsequence.MotifEvent(1.0, "tom", velocity=88, duration=0.25),
	],
	length=2.0,
)

composition.transition(before="chorus", fill=CHORUS_FILL, channel=DRUM_CHANNEL, beat=2.0, drum_note_map=DRUM_MAP)
composition.transition(before="*", fill=ANY_FILL, channel=DRUM_CHANNEL, beat=2.0, drum_note_map=DRUM_MAP)
composition.transition(before="chorus", mute=["pad"], beats=3.0)


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Steady kick-snare groove with subtle velocity movement."""

	p.note("kick", beat=0.0, velocity=(94, 104), duration=0.2)
	p.note("snare", beat=1.0, velocity=(78, 88), duration=0.2)
	p.note("kick", beat=2.0, velocity=(92, 102), duration=0.2)
	p.note("snare", beat=3.0, velocity=(82, 92), duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led pad muted automatically on the bar before chorus."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(58, 72), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor the harmonic groove with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.8, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
