"""Didactic example 01 - Progression.borrow modal interchange from the parallel mode.

Demonstrates ``Progression.borrow(slot)`` borrowing diatonic chords between
parallel major (``ionian``) and parallel minor (``aeolian``):

- Slot 2 borrows ``IV -> iv`` (F minor in C major).
- Slots 2 and 3 borrow ``IV -> iv`` and ``vi -> bVI`` (F minor and Ab major).

Four 4-bar sections move from the diatonic baseline through single-slot and
two-slot modal interchange before returning home, with voice-led harmony,
bass motion, and a sparse upper melody.

Renders 16 bars to ``01_borrow.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

BASELINE = subsequence.progression(["I", "IV", "vi", "V"], beats=4)
SINGLE_BORROW = BASELINE.borrow(2)
MULTI_BORROW = BASELINE.borrow([2, 3])

LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.75)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("baseline", bars=4, energy=0.45),
	subsequence.Section("borrow_iv", bars=4, energy=0.55),
	subsequence.Section("borrow_iv_vi", bars=4, energy=0.65),
	subsequence.Section("return_home", bars=4, energy=0.5),
], loop=True)
composition.harmony(cycle_beats=4)
composition.section_chords("baseline", BASELINE)
composition.section_chords("borrow_iv", SINGLE_BORROW)
composition.section_chords("borrow_iv_vi", MULTI_BORROW)
composition.section_chords("return_home", BASELINE)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each diatonic or borrowed chord smoothly across sections."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 84), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar on the active chord's bass note."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=1.75, velocity=(86, 98))
	p.note(chord.root_note(48), beat=2.0, duration=1.5, velocity=(72, 84))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Outline the borrowed modal colour notes in the upper register."""

	if p.section is not None and p.section.name != "baseline":
		p.melody(LEAD_STATE, spacing=1.0, velocity=(60, 80), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
