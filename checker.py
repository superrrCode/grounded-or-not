import argparse
import json
import re
from pathlib import Path

SMALL = ("zero one two three four five six seven eight nine ten eleven twelve "
         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
NUMBERS = {word: str(i) for i, word in enumerate(SMALL)}
NUMBERS.update({word: str(i * 10) for i, word in enumerate(TENS, 2)})
IGNORE = set("a an the is are was were be and you your we our they their".split())
NEG = {"not", "never", "no"}
PAIRS = [("used", "unused"), ("open", "closed"), ("before", "after")]
OPPOSITE = {**dict(PAIRS), **{b: a for a, b in PAIRS}}
# Words that limit a policy sentence. A claim that leaves one out says more than the policy does.
CONDITIONS = {"only", "unless", "if", "except", "unused", "business", "up"}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if s.strip()]


def claims(answer):
    """Sentences, also split at ', and' / ', but' so a half-true sentence is judged in halves."""
    return [p.strip() for s in sentences(answer)
            for p in re.split(r",\s+(?:and|but)\s+", s) if p.strip()]


def stem(word):
    """Drop a plural or third-person 's', so 'sells' matches 'sell'."""
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def tokens(text):
    """Content words and numbers in the order written."""
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text.lower())
    text = re.sub(r"\bwon['’]t\b", "will not", text)
    text = re.sub(r"\bcan(?:not|['’]t)\b", "can not", text)
    text = re.sub(r"n['’]t\b", " not", text)
    found = re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", text)
    return [NUMBERS.get(t, stem(t)) for t in found if t not in IGNORE]


def terms(text):
    return set(tokens(text))


def in_order(claim, ref):
    """True if the claim's words appear in the reference in the same order."""
    rest = iter(ref)
    return all(word in rest for word in claim if word not in NEG)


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
    for sentence in claims(answer):
        claim = terms(sentence)
        matches = []
        for evidence, ref in refs:
            verdict, reason = compare(claim, ref)
            if verdict == "supported":
                dropped = (ref - claim) & CONDITIONS
                if dropped:
                    verdict, reason = "unsupported", "drops condition: " + ", ".join(sorted(dropped))
                elif not in_order(tokens(sentence), tokens(evidence)):
                    verdict, reason = "unsupported", "same words, different order"
            overlap = len((claim & ref) - NEG)
            rank = (verdict == "supported", verdict == "contradicted", overlap)
            matches.append((rank, (verdict, reason, evidence if overlap else "")))
        fallback = ((), ("unsupported", "empty reference", ""))
        result = max(matches, key=lambda m: m[0], default=fallback)[1]
        yield sentence, *result


def left_out(required, answer):
    """Required facts (one per sentence) that no claim in the answer covers."""
    return [fact for fact in sentences(required)
            if not any(row[1] == "supported" for c in claims(answer) for row in check(fact, c))]


def report(reference, answer, required=""):
    rows = [dict(zip(("claim", "verdict", "reason", "evidence"), row))
            for row in check(reference, answer)]
    good = sum(r["verdict"] == "supported" for r in rows)
    overall = ("supported" if rows and good == len(rows)
               else "partly supported" if good else "not supported")
    return {"overall": overall, "claims": rows, "left_out": left_out(required, answer)}


def show(result):
    print(f"overall: {result['overall']}")
    for r in result["claims"]:
        print(f"{r['verdict']} | {r['claim']} | {r['reason']} | {r['evidence'] or '-'}")
    for fact in result["left_out"]:
        print(f"left out | {fact}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Grounded or not")
    parser.add_argument("reference", nargs="?")
    parser.add_argument("answer", nargs="?")
    parser.add_argument("--files", action="store_true", help="arguments are file paths")
    parser.add_argument("--required", default="", help="facts the answer must include")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--demo", action="store_true", help="run the example cases")
    args = parser.parse_args(argv)
    if args.demo:
        path = Path(__file__).with_name("examples.json")
        for case in json.loads(path.read_text(encoding="utf-8")):
            print(f"\nreference: {case['reference']}")
            show(report(case["reference"], case["answer"]))
        return
    if args.reference is None or args.answer is None:
        parser.error("give a reference and an answer, or --demo")
    inputs, required = [args.reference, args.answer], args.required
    if args.files:
        inputs = [Path(p).read_text(encoding="utf-8") for p in inputs]
        required = Path(required).read_text(encoding="utf-8") if required else ""
    result = report(*inputs, required)
    print(json.dumps(result, indent=2)) if args.json else show(result)


if __name__ == "__main__":
    main()
