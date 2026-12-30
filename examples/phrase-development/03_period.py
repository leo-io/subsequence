"""Didactic example 03 - period antecedent-consequent phrase form.

Demonstrates ``subsequence.period(antecedent, cadence, beats_per_bar)``
forming parallel antecedent-consequent periods from both a single ``Motif``
and a multi-bar ``Phrase`` with ``"open"`` and ``"strong"`` closes.

``period()`` supplies the melodic side of the cadence only; it does not create
an authentic cadence by itself.  Here each period is presented in its own
4-bar section in F major with aligned chords and bass:

- ``motif_open`` / ``phrase_open``: antecedent and consequent both close on
  degree 5 over dominant ``C``.
- ``motif_strong`` / ``phrase_strong``: antecedent closes on degree 5 over
  dominant ``C``, and consequent resolves ``C7 -> F`` with degree 1 in the
  melody and tonic ``F`` in the bass.

Run: ``uv run python examples/phrase-development/03_period.py``
Inputs: none.
Expected output: renders 16 bars to ``03_period.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

MOTIF_ANT = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0, 5.0, 6.0, 7.0],
	length=8.0,
	scale="major",
	contour="arch",
	cadence="open",
	durations=0.85,
	seed=42,
)
P_MOTIF_OPEN = subsequence.period(MOTIF_ANT, cadence="open", beats_per_bar=4.0)
P_MOTIF_STRONG = subsequence.period(MOTIF_ANT, cadence="strong", beats_per_bar=4.0)

PHRASE_ANT = subsequence.Phrase([
	subsequence.motif([1, 2, 3, 5], length=4.0),
	subsequence.motif([4, 3, 2, 3], length=4.0),
])
P_PHRASE_OPEN = subsequence.period(PHRASE_ANT, cadence="open", beats_per_bar=4.0)
P_PHRASE_STRONG = subsequence.period(PHRASE_ANT, cadence="strong", beats_per_bar=4.0)

PERIODS: typing.Dict[str, subsequence.Phrase] = {
	"motif_open": P_MOTIF_OPEN,
	"motif_strong": P_MOTIF_STRONG,
	"phrase_open": P_PHRASE_OPEN,
	"phrase_strong": P_PHRASE_STRONG,
}

SECTION_HARMONY: typing.Dict[str, typing.List[str]] = {
	"motif_open": ["F", "C", "Bb", "C"],
	"motif_strong": ["F", "C", "C7", "F"],
	"phrase_open": ["F", "C", "Gm", "C"],
	"phrase_strong": ["F", "C", "C7", "F"],
}

composition = subsequence.Composition(bpm=108, key="F", scale="major", seed=42)
composition.form([
	subsequence.Section("motif_open", bars=4),
	subsequence.Section("motif_strong", bars=4),
	subsequence.Section("phrase_open", bars=4),
	subsequence.Section("phrase_strong", bars=4),
], loop=True)
composition.harmony(cycle_beats=4)
for sec_name, chords in SECTION_HARMONY.items():
	composition.section_chords(sec_name, chords)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def period_lead (p):

	"""Play the active section's 16-beat period bar by bar."""

	if p.section is None:
		return
	p.phrase(PERIODS[p.section.name], root=65, velocity=(74, 92), fit=0.0, align="section")


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain F-major harmony aligned with antecedent and consequent closes."""

	p.chord(chord, root=53, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar and cadential close with chord.bass_note()."""

	bass_midi = chord.bass_note(41, octave_offset=0)
	p.note(bass_midi, beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
