"""Didactic example 03 - comp.request_cadence steering live harmony.

Focuses exclusively on ``Composition.request_cadence(cadence, bar)``:

- ``cadence``: The cadence name (``"strong"`` V-I, ``"soft"`` IV-I,
  ``"open"`` IV-V, ``"fakeout"`` V-vi; theory aliases accepted).
- ``bar``: The 1-based bar at which the cadence's **final** chord arrives.
  Spec deviation: the real API *requires* ``bar`` (the signature default is
  ``None`` but a missing or non-positive ``bar`` raises ``ValueError``), so
  every call here passes it explicitly and the assertions confirm the error.

Unlike ``pin_chord`` (fiat), a request is a *steered approach*: from the next
chord boundary the clock plans the remaining changes up to ``bar`` as a
constrained walk through the engine's real weights, pinned to the cadence
tail. Chords still commit one boundary at a time, so the harmony carries on
naturally after the arrival. Requests are one-shot and live harmony only.

Two renders share one ``build`` function with identical key (C major),
style (``functional_major``), ``cycle_beats=4``, ``dominant_7th=False``,
rhythm and ``seed``:

1. A baseline with no requests, rendered to a temporary file only to record
   its chords (the unsteered walk).
2. The real render with ``request_cadence("strong", bar=8)`` and
   ``request_cadence("open", bar=16)``, written to ``03_request_cadence.mid``.

Assertions confirm bars 7-8 are V then I and bars 15-16 are IV then V in the
steered render, and that the steering changed the walk against the baseline.

Renders 16 bars to ``03_request_cadence.mid``.
"""

import pathlib
import tempfile
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

SEED = 64


def build (requests: typing.List[typing.Tuple[str, int]]) -> typing.Tuple[subsequence.Composition, typing.Dict[int, str]]:

	"""Build the composition with the given cadence requests, recording chords per bar."""

	composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=SEED)
	composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=False, key_pull=0.3)

	heard: typing.Dict[int, str] = {}

	for cadence, bar in requests:
		composition.request_cadence(cadence, bar=bar)

	@composition.pattern(channel=CHORD_CHANNEL, beats=4)
	def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

		"""Hold the live chord and record it against its 1-based bar."""

		heard[p.cycle + 1] = chord.name()
		p.chord(chord, root=48, velocity=76, duration=3.8, count=4)

	@composition.pattern(channel=BASS_CHANNEL, beats=4)
	def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

		"""Play the live chord root through the bar."""

		root = chord.root_note(36)
		p.note(root, beat=0.0, velocity=96, duration=1.5)
		p.note(root, beat=2.0, velocity=84, duration=1.5)

	return composition, heard


# Contract: bar is mandatory on the real API.
_probe = subsequence.Composition(bpm=104, key="C", scale="major", seed=SEED)
for bad_bar in (None, 0, -1):
	try:
		_probe.request_cadence("strong", bar=bad_bar)  # type: ignore[arg-type]
		raise AssertionError("request_cadence needs a positive integer bar")
	except ValueError:
		pass

REQUESTS = [("strong", 8), ("open", 16)]

# 1. Baseline: no requests (render goes to a temporary file, only chords are kept).
baseline, baseline_heard = build([])

# 2. Steered: both requests registered before render.
steered, steered_heard = build(REQUESTS)

composition = steered


if __name__ == "__main__":

	with tempfile.TemporaryDirectory() as scratch:
		baseline.render(bars=16, filename=str(pathlib.Path(scratch) / "baseline.mid"), split_channels=False)

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# The pattern also builds one bar of lookahead past the render, so keep bars 1-16.
	assert all(bar in baseline_heard and bar in steered_heard for bar in range(1, 17))
	baseline_heard = {bar: baseline_heard[bar] for bar in range(1, 17)}
	steered_heard = {bar: steered_heard[bar] for bar in range(1, 17)}

	# Bars 7-8 close V-I; bars 15-16 hang IV-V.
	assert steered_heard[7] == "G" and steered_heard[8] == "C", (steered_heard[7], steered_heard[8])
	assert steered_heard[15] == "F" and steered_heard[16] == "G", (steered_heard[15], steered_heard[16])

	# The unsteered walk is a different path; the requests did the steering.
	assert baseline_heard != steered_heard
