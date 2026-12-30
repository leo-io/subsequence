"""Example 02 - inspecting developed phrase boundaries with Phrase.describe().

Builds a classical 8-bar sentence phrase from a short motif using
``subsequence.sentence()``, then prints ``Phrase.describe()`` to inspect
total length and every segment boundary. Runs purely in the terminal with no
MIDI hardware.

Run: ``uv run python examples/composition-inspection/02_describe_phrase.py``
Inputs: none.
Expected output: prints total phrase length and each segment boundary.
"""

import subsequence


def main () -> None:

	"""Inspect a developed sentence phrase and its segment boundaries."""

	seed_motif = subsequence.Motif.degrees([1, 3, 5, 3], beats=[0.0, 1.0, 2.0, 3.0], length=4.0)
	phrase = subsequence.sentence(seed_motif, seed=42)

	print("Sentence phrase description:")
	print(phrase.describe())


if __name__ == "__main__":

	main()
