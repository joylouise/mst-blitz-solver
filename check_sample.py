#!/usr/bin/env python3
"""Check main.py's output on sample.txt: MST of the sample graph is 6."""
import sys

got = sys.stdin.read().strip()
assert got == "6", f"expected 6, got {got!r}"
print("sample OK")
