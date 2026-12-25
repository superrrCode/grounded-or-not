"""Break the policy on purpose: make false variants of each sentence and see if any get approved."""
import argparse
import re
from pathlib import Path

from checker import check, sentences

CONDITIONS = ("only ", "unless ", "if ", "except ", "unused ", "business ", "up to ")


def mutants(sentence):
    """(kind, false claim) pairs made from one true policy sentence."""
    body = sentence.rstrip(".!?")
    for number in re.findall(r"\d+", body):
        yield "changed number", body.replace(number, str(int(number) * 2 + 1), 1)
    for word in CONDITIONS:
        if word in body:
            yield "dropped condition", body.replace(word, "", 1)
    yield "invented extra", body + " for a cash bonus"
    words = body.split()
    if len(words) > 3:
        yield "scrambled order", " ".join(words[len(words) // 2:] + words[:len(words) // 2])
    if re.search(r"\bnot |n't\b", body):
        yield "removed negation", re.sub(r"\bnot |n't\b", "", body, count=1)
    else:
        yield "added negation", re.sub(r"\b(are|is|can|may|must|will)\b", r"\1 not", body, count=1)


def run(reference):
    """Return (mutants tried, the ones wrongly approved)."""
    total, passed = 0, []
    for sentence in sentences(reference):
        for kind, claim in mutants(sentence):
            if claim == sentence.rstrip(".!?"):
                continue
            total += 1
            if all(row[1] == "supported" for row in check(reference, claim + ".")):
                passed.append((kind, claim))
    return total, passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stress-test the checker on your own policy")
    parser.add_argument("policy", nargs="?", help="text file; defaults to the labelled policy")
    args = parser.parse_args()
    if args.policy:
        text = Path(args.policy).read_text(encoding="utf-8")
    else:
        import json
        text = json.loads(Path(__file__).with_name("labelled.json").read_text("utf-8"))["reference"]
    total, passed = run(text)
    print(f"false variants tried: {total}, wrongly approved: {len(passed)}")
    for kind, claim in passed:
        print(f"  {kind}: {claim}")
