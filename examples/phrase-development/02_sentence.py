"""Didactic example 02 - sentence classical phrase form.

Demonstrates ``subsequence.sentence(motif, bars, cadence, seed,
beats_per_bar)`` building 4-bar and 8-bar classical sentences (idea, idea,
continuation, cadential close) with ``"open"`` and ``"strong"`` endings.

Each of the four sentences is presented separately in G major with coordinated
harmony and bass so the cadential arrival is clear:

- ``four_bar_open`` (4 bars): arrives on ``D`` major (degree 5 in melody).
- ``four_bar_strong`` (4 bars): resolves ``D7 -> G`` major (degree 1 in melody).
- ``eight_bar_open`` (8 bars): arrives on ``D`` major (degree 5 in melody).
- ``eight_bar_strong`` (8 bars): resolves ``D7 -> G`` major (degree 1 in melody).

Run: ``uv run python examples/phrase-development/02_sentence.py``
Inputs: none.
Expected output: renders 24 bars to ``02_sentence.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

IDEA = subsequence.motif([5, 6, 5, 3, None, 1, 2, 3], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], length=4.0)
SENT_OPEN_4 = subsequence.sentence(IDEA, bars=4, cadence="open", seed=11, beats_per_bar=4.0)
SENT_STRONG_4 = subsequence.sentence(IDEA, bars=4, cadence="strong", seed=11, beats_per_bar=4.0)
SENT_OPEN_8 = subsequence.sentence(IDEA, bars=8, cadence="open", seed=11, beats_per_bar=4.0)
SENT_STRONG_8 = subsequence.sentence(IDEA, bars=8, cadence="strong", seed=11, beats_per_bar=4.0)

SENTENCES: typing.Dict[str, subsequence.Phrase] = {
	"four_bar_open": SENT_OPEN_4,
	"four_bar_strong": SENT_STRONG_4,
	"eight_bar_open": SENT_OPEN_8,
	"eight_bar_strong": SENT_STRONG_8,
}

SECTION_HARMONY: typing.Dict[str, typing.List[str]] = {
	"four_bar_open": ["G", "C", "Am", "D"],
	"four_bar_strong": ["G", "C", "D7", "G"],
	"eight_bar_open": ["G", "Em", "C", "G", "G", "Em", "Am", "D"],
	"eight_bar_strong": ["G", "Em", "C", "G", "G", "Em", "D7", "G"],
}

composition = subsequence.Composition(bpm=112, key="G", scale="major", seed=42)
composition.form([
	subsequence.Section("four_bar_open", bars=4),
	subsequence.Section("four_bar_strong", bars=4),
	subsequence.Section("eight_bar_open", bars=8),
	subsequence.Section("eight_bar_strong", bars=8),
], loop=True)
composition.harmony(cycle_beats=4)
for sec_name, chords in SECTION_HARMONY.items():
	composition.section_chords(sec_name, chords)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def sentence_lead (p):

	"""Play the active section's sentence starting at each section boundary."""

	if p.section is None:
		return
	phrase = SENTENCES[p.section.name]
	offset = p.section.bar * 4.0
	bar_motif = phrase.flatten().slice(offset, offset + 4.0)
	p.motif(bar_motif, root=67, velocity=(74, 92), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain G-major harmony coordinated with each sentence close."""

	p.chord(chord, root=48, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar and cadential arrival with chord.bass_note()."""

	bass_midi = chord.bass_note(43, octave_offset=0)
	p.note(bass_midi, beat=0.0, duration=3.2, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=24, filename=OUTPUT_MIDI, split_channels=False)
