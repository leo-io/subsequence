"""Example 01 - inspecting Motif transformations with Motif.describe().

Creates a short diatonic motif, prints ``Motif.describe()`` before and after
applying ``transpose()`` and ``reverse()``, and identifies the changed events.
Runs purely in the terminal with no MIDI hardware.

Run: ``uv run python examples/composition-inspection/01_describe_motif.py``
Inputs: none.
Expected output: prints readable one-line motif descriptions before and after
transformation and highlights which events changed.
"""

import subsequence


def main () -> None:

	"""Print Motif.describe() before and after transforming a short motif."""

	original = subsequence.Motif.degrees([1, 3, 5, 4], beats=[0.0, 1.0, 2.0, 3.0], length=4.0)
	transposed = original.transpose(2)
	reversed_motif = transposed.reverse()

	print("Original:")
	print(f"  {original.describe()}")
	print("After transpose(+2):")
	print(f"  {transposed.describe()}")
	print("After reverse():")
	print(f"  {reversed_motif.describe()}")

	print("\nChanged events (original -> transposed -> reversed):")
	before_events = original.events
	mid_events = transposed.events
	after_events = reversed_motif.events
	for i, (b, m, a) in enumerate(zip(before_events, mid_events, after_events)):
		print(f"  event {i}: {b.pitch}@{b.beat} -> {m.pitch}@{m.beat} -> {a.pitch}@{a.beat}")


if __name__ == "__main__":

	main()
