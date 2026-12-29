"""Higher-level musical composition example 03 - harmonic boundary resolution.

Demonstrates ``p.harmony`` queries paired with ``Approach(ChordTone("third"))``
to craft three non-chord-tone treatments across a 16-bar form: suspension,
chromatic approach, and delayed resolution over 2-beat chord changes.

Renders 16 bars to ``03_boundary_resolution.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
LINE_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=104, key="C", scale="major", seed=3)
composition.form([
	subsequence.Section("suspension", bars=6),
	subsequence.Section("chromatic_approach", bars=6),
	subsequence.Section("delayed_resolution", bars=4),
])
composition.harmony(progression=subsequence.progression(["I", "IV", "V", "I", "vi", "ii", "V", "I"], beats=2.0))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def harmonic_bed (p: subsequence.PatternBuilder) -> None:

	"""Voice each 2-beat chord change smoothly."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.strum(active, root=48, count=4, spacing=0.03, direction="low_to_high", velocity=(52, 66), duration=1.85, beat=beat)


@composition.pattern(channel=LINE_CHANNEL, beats=4)
def boundary_line (p: subsequence.PatternBuilder) -> None:

	"""Contrast suspension, chromatic approach, and delayed resolution."""

	current = p.harmony.chord_at(0.0)
	upcoming = p.harmony.next_chord
	if current is None or upcoming is None:
		return

	curr_tones = current.tones(root=60, count=3)
	next_tones = upcoming.tones(root=60, count=3)
	sec = p.section.name if p.section is not None else "suspension"

	if sec == "suspension":
		next_pcs = {tone % 12 for tone in next_tones}
		candidates = [(n, n - s) for n in curr_tones for s in (1, 2) if n % 12 not in next_pcs and (n - s) % 12 in next_pcs]
		prep, target = candidates[0] if candidates else (curr_tones[-1], next_tones[0])
		p.note(prep, beat=1.0, velocity=(76, 88), duration=1.5)
		p.note(target, beat=2.5, velocity=(70, 82), duration=1.25)
	elif sec == "chromatic_approach":
		third = subsequence.ChordTone("third")
		lead_in = subsequence.Motif.from_events([
			subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=80, duration=1.25),
			subsequence.MotifEvent(beat=1.5, pitch=subsequence.Approach(third), velocity=84, duration=0.45),
			subsequence.MotifEvent(beat=2.0, pitch=third, velocity=88, duration=1.5),
		], length=4.0)
		p.motif(lead_in, root=60, fit=0.0)
	else:
		p.note(curr_tones[-1], beat=1.0, velocity=(76, 88), duration=2.0)
		p.note(next_tones[1 if len(next_tones) > 1 else 0], beat=3.0, velocity=(70, 82), duration=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Anchor each 2-beat chord change with chord.bass_note()."""

	for beat in (0.0, 2.0):
		active = p.harmony.chord_at(beat)
		if active is not None:
			p.note(active.bass_note(48, octave_offset=-1), beat=beat, velocity=(78, 90), duration=1.75)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
