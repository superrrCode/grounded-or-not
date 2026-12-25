# Grounded or not

Give it a reference text and an AI answer; it marks each claim `supported`, `unsupported` or
`contradicted`. Python 3.9+, standard library only.

**Live demo:** https://superrrcode.github.io/grounded-or-not/

```sh
python3 checker.py --demo          # example cases, one command
python3 -m unittest -v             # tests
python3 evaluate.py                # score against 20 hand-labelled claims
python3 checker.py "Returns expire after 30 days." "Returns expire after sixty days."
python3 checker.py --files reference.txt answer.txt --required must_say.txt --json
```

## Rules
Sentences (also split at ", and" / ", but") are claims. Support requires all content words of a
claim to be in one reference sentence. A negation flip, a known opposite or a changed integer
signals contradiction when the other terms match. Otherwise a missing word means unsupported.
`--required` lists facts the answer left out.

## Measured
`evaluate.py` scores 14 of 20. Two claims are wrongly marked supported, which is the costly
error for a support team. The set is small, written alongside the checker and not real traffic,
so read it as a list of failure types, not an accuracy estimate.

## Where it gets it wrong
- Valid rewordings are rejected ("money is returned" for "refunds are paid").
- Word sets lose order, so scrambled or reversed sentences can pass.
- Dropped conditions pass: "Customers can return items" when only unused items qualify.
- Ignoring pronouns means "we pay" and "you pay" look the same.
- Opposites are a short hand-written list. Number words cover 0 to 19 and tens up to 90.

## Decisions
- **Strict over lenient:** any extra content word blocks support. This rejects rewordings but
  stops invented extras such as "for a full refund".
- **Rules over a model:** repeatable, free, and every verdict has a stated reason.
- **Kept the misses:** the labelled set was not used to tune the rules.

## What I'd change next
Use an entailment model for the verdict, keep the number check, and compare both on real,
labelled support answers.
