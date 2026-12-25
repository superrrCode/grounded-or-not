"""Score the checker against hand-labelled claims, including ones it is expected to miss."""
import json
import sys
from collections import Counter
from pathlib import Path

from checker import check


def evaluate(name="labelled.json"):
    data = json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8"))
    return [(c["answer"], c["label"], next(check(data["reference"], c["answer"]))[1])
            for c in data["cases"]]


if __name__ == "__main__":
    rows = evaluate(*sys.argv[1:2])
    right = sum(label == got for _, label, got in rows)
    false_support = sum(got == "supported" != label for _, label, got in rows)
    print(f"accuracy: {right}/{len(rows)}")
    print(f"wrongly marked supported (the costly error): {false_support}")
    for (label, got), n in sorted(Counter((l, g) for _, l, g in rows).items()):
        print(f"  expected {label:12} got {got:12} {n}")
    print("misses:")
    for answer, label, got in rows:
        if label != got:
            print(f"  {answer}  (expected {label}, got {got})")
