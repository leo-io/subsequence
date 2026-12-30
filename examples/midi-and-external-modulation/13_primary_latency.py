"""Example 13 - compensating a slower primary output with latency_ms.

Demonstrates ``Composition(output_device=..., latency_ms=...)`` paired with
``comp.midi_output(...)`` for aligning two independent MIDI outputs when the
primary output device has measurable processing or USB latency relative to a
faster secondary output.

This script separates offline click generation from the live two-output
measurement procedure:

- **Offline mode** (default, no hardware required): opens no MIDI devices,
  makes no physical timing claim, and renders two 4-bar transient click tracks
  to explicit files:
  - ``13_primary_latency_baseline.mid`` (``latency_ms=0.0``)
  - ``13_primary_latency_compensated.mid`` (``latency_ms=15.0``)
- **Live two-output procedure** (pass ``--live --primary NAME --secondary NAME``):
  1. Connect the primary device (device 0, slower) and secondary device
     (device 1, faster) to two inputs of an audio interface or a timestamped
     MIDI monitor.
  2. Run with ``--latency-ms 0.0`` and record identical quarter-note
     transients on both outputs.  Measure
     ``delta_ms = primary_arrival_ms - secondary_arrival_ms``.
  3. Re-run with ``--latency-ms <delta_ms>``.  Positive ``latency_ms`` on the
     primary device delays faster secondary events so both transients arrive
     together.
  4. Remeasure to confirm alignment within your hardware tolerance (1-2 ms).

Run: ``uv run python examples/midi-and-external-modulation/13_primary_latency.py``
Inputs: none for offline mode; two distinct MIDI outputs for ``--live``.
Expected output: writes ``13_primary_latency_baseline.mid`` and
``13_primary_latency_compensated.mid`` (no ``render.mid`` or split-channel
files) and prints the measurement checklist with hardware verification marked
pending unless run live.
"""

import argparse
import pathlib
import typing

import subsequence

HERE = pathlib.Path(__file__).resolve().parent
BASELINE_MIDI = str(HERE / "13_primary_latency_baseline.mid")
COMPENSATED_MIDI = str(HERE / "13_primary_latency_compensated.mid")
LATENCY_MS = 15.0


def build_transient_comp (
	latency_ms: float,
	primary_device: typing.Optional[str] = None,
	secondary_device: typing.Optional[str] = None,
) -> subsequence.Composition:

	"""Build a composition firing matching quarter-note transients.

	When ``secondary_device`` is provided, it is registered as a distinct
	secondary output via ``comp.midi_output()`` and receives identical
	transients to the primary device (device 0).
	"""

	comp = subsequence.Composition(
		output_device=primary_device,
		bpm=120,
		key="C",
		scale="major",
		seed=42,
		latency_ms=latency_ms,
	)

	@comp.pattern(channel=1, beats=4)
	def primary_click (p):

		"""Quarter-note transients on the primary output (device 0)."""

		for beat in range(4):
			p.note(72, beat=float(beat), duration=0.05, velocity=110)

	if secondary_device is not None:
		secondary = comp.midi_output(secondary_device, name="secondary")

		@comp.pattern(channel=1, beats=4, device=secondary)
		def secondary_click (p):

			"""Matching quarter-note transients on the secondary output."""

			for beat in range(4):
				p.note(72, beat=float(beat), duration=0.05, velocity=110)

	return comp


composition = build_transient_comp(LATENCY_MS)


def _print_checklist (baseline_ms: float, compensated_ms: float, hardware_status: str) -> None:

	"""Print the two-output latency measurement and compensation steps."""

	print("Primary latency compensation:")
	print(f"  baseline   : latency_ms={baseline_ms}")
	print(f"  compensated: latency_ms={compensated_ms}")
	print("Live measurement steps (two distinct outputs required):")
	print("  1. Route primary (device 0, slower) and secondary (device 1, faster) to a timestamped monitor or two audio inputs.")
	print("  2. Run with --live --primary <name> --secondary <name> --latency-ms 0.0.")
	print("  3. Measure delta_ms = primary_arrival_ms - secondary_arrival_ms.")
	print("  4. Re-run with --latency-ms <delta_ms> (delays the faster secondary to match the slower primary) and remeasure.")
	print(f"  hardware status: {hardware_status}")


if __name__ == "__main__":

	parser = argparse.ArgumentParser(description="Primary MIDI output latency compensation demo.")
	parser.add_argument("--live", action="store_true", help="Run live click tracks to two distinct MIDI output devices.")
	parser.add_argument("--primary", default=None, help="Primary MIDI output port pattern (device 0, slower).")
	parser.add_argument("--secondary", default=None, help="Secondary MIDI output port pattern (device 1, faster).")
	parser.add_argument("--latency-ms", type=float, default=LATENCY_MS, help="Primary output latency compensation in ms.")
	args = parser.parse_args()

	if args.live:
		if not args.primary or not args.secondary:
			parser.error("--live requires both --primary and --secondary device names")
		if args.primary == args.secondary:
			parser.error("--primary and --secondary must be distinct output devices")
		live_comp = build_transient_comp(args.latency_ms, primary_device=args.primary, secondary_device=args.secondary)
		_print_checklist(0.0, args.latency_ms, "live run started (remeasure external inputs to confirm alignment)")
		live_comp.play()
	else:
		baseline_comp = build_transient_comp(0.0)
		baseline_comp.render(bars=4, filename=BASELINE_MIDI, split_channels=False)
		composition.render(bars=4, filename=COMPENSATED_MIDI, split_channels=False)
		_print_checklist(0.0, args.latency_ms, "pending (offline mode opened no MIDI devices)")
		print(f"Retained offline outputs:")
		print(f"  {BASELINE_MIDI}")
		print(f"  {COMPENSATED_MIDI}")
