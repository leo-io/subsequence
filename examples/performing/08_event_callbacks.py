"""Example 08 - sequencer event callbacks in 6/8 meter.

Registers ``on_event()`` callbacks for ``start``, ``beat``, ``bar``, and
``stop`` in 6/8 time. The bar cue arms the counterline and beat 0
brings it in on the downbeat of bar 3.

Listen for:
- Compound 6/8 feel (two dotted-quarter pulses, six eighth-note beats per bar).
- Bars 1-2: kick/rim groove only.
- Bars 3-4: upper arpeggio enters on the bar cue.

Run: ``uv run python examples/performing/08_event_callbacks.py``
Inputs: none.
Expected output: renders 4 bars in 6/8 to ``08_event_callbacks.mid``.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
arp_pending = False
arp_active = False

composition = subsequence.Composition(bpm=108, time_signature=(6, 8), key="D", scale="minor", seed=42)
composition.harmony(progression=["Dm", "Bb", "C", "Am"], cycle_beats=3)


def on_start () -> None:

	"""Begin with percussion alone."""

	global arp_active
	arp_active = False


def on_bar (bar_index: int) -> None:

	"""Arm the arpeggio for bar 3."""

	global arp_pending
	arp_pending = bar_index == 2


def on_beat (beat_in_bar: int) -> None:

	"""Bring in the armed part on the first of the six eighth notes."""

	global arp_active
	if beat_in_bar == 0 and arp_pending:
		arp_active = True


def on_stop () -> None:

	"""Cancel any pending entrance when the transport stops."""

	global arp_pending
	arp_pending = False


composition.on_event("start", on_start)
composition.on_event("bar", on_bar)
composition.on_event("beat", on_beat)
composition.on_event("stop", on_stop)


@composition.pattern(channel=10, beats=3, drum_note_map=gm_drums.GM_DRUM_MAP)
def pulse (p):

	"""Compound 6/8 percussion pulse."""

	p.hit_steps("kick_1", [0], grid=6, velocity=(96, 108), duration=0.2)
	p.hit_steps("side_stick", [3], grid=6, velocity=(74, 88), duration=0.12)
	p.hit_steps("hi_hat_closed", range(6), grid=6, velocity=(54, 72), duration=0.08)


@composition.pattern(channel=1, beats=3)
def arp (p, chord):

	"""Arpeggio introduced by the bar 3 cue."""

	if not arp_active:
		return
	tones = chord.tones(root=60, count=4)
	for i in range(6):
		p.note(tones[i % len(tones)], beat=i * 0.5, duration=0.35, velocity=(68, 84))


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
