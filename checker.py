import argparse
import re
from pathlib import Path

SMALL = ("zero one two three four five six seven eight nine ten eleven twelve "
         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
NUMBERS = {word: str(i) for i, word in enumerate(SMALL)}
NUMBERS.update({word: str(i * 10) for i, word in enumerate(TENS, 2)})
IGNORE = set("a an the is are was were be and you your we our they their".split())
NEG = {"not", "never", "no"}
OPPOSITE = {"used": "unused", "unused": "used", "open": "closed", "closed": "open"}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if s.strip()]


def terms(text):
    text = re.sub(r"\bcan(?:not|['’]t)\b", "can not", text.lower())
    text = re.sub(r"n['’]t\b", " not", text)
    tokens = re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", text)
    return {NUMBERS.get(t, t) for t in tokens} - IGNORE


def compare(claim, ref):
    words, source = claim - NEG, ref - NEG
    shared = words & source
    missing = words - source
    flipped = bool(claim & NEG) != bool(ref & NEG)
    if not shared:
        return "unsupported", "no shared terms"
    if not missing:
        if flipped:
            return "contradicted", "negation differs"
        return "supported", "all terms present"
    if len(missing) == 1 and not flipped:
        term = next(iter(missing))
        if OPPOSITE.get(term) in source:
            return "contradicted", "opposite terms"
        numbers = [t for t in source if t.isdigit()]
        if term.isdigit() and len(numbers) == 1 and numbers[0] not in words:
            return "contradicted", "different numbers"
    return "unsupported", "missing " + ", ".join(sorted(missing))


def check(reference, answer):
    refs = [(s, terms(s)) for s in sentences(reference)]
    for sentence in sentences(answer):
        claim = terms(sentence)
        matches = []
        for evidence, ref in refs:
            verdict, reason = compare(claim, ref)
            overlap = len((claim & ref) - NEG)
            rank = (verdict == "supported", verdict == "contradicted", overlap)
            matches.append((rank, (verdict, reason, evidence if overlap else "")))
        fallback = ((), ("unsupported", "empty reference", ""))
        result = max(matches, key=lambda m: m[0], default=fallback)[1]
        yield sentence, *result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Grounded or not")
    parser.add_argument("reference")
    parser.add_argument("answer")
    parser.add_argument("--files", action="store_true")
    args = parser.parse_args()
    inputs = [args.reference, args.answer]
    if args.files:
        inputs = [Path(p).read_text(encoding="utf-8") for p in inputs]
    for claim, verdict, reason, evidence in check(*inputs):
        print(f"{verdict} | {claim} | {reason} | {evidence or '-'}")
