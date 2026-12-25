# Grounded or not

Give it a reference text and an AI answer; it marks each claim `supported`, `unsupported` or
`contradicted`. Python 3.9+, standard library only.

**Live demo:** https://superrrcode.github.io/grounded-or-not/

```sh
python3 checker.py --demo          # example cases, one command
python3 -m unittest -v             # tests
python3 evaluate.py                # score against 20 labelled claims
python3 evaluate.py heldout.json   # 20 claims written before the latest rule changes
python3 stress.py [policy.txt]     # make false variants of a policy, list any approved
python3 checker.py "Returns expire after 30 days." "Returns expire after sixty days."
python3 checker.py --files reference.txt answer.txt --required must_say.txt --json
```

## Rules
Sentences (also split at ", and" / ", but") are claims. A claim is supported only if, against one
reference sentence, all its content words are there, in the same order, and it keeps that
sentence's limiting words (only, unless, if, except, unused, business, up to). A negation flip,
a known opposite or a changed number means contradicted. Anything else is unsupported.

## Measured
The costly error for a support team is a false claim marked supported.

| Check | Before | After |
|---|---|---|
| Labelled set: correct | 14/20 | 16/20 |
| Labelled set: wrongly supported | 2 | 0 |
| Second set: correct | 12/20 | 17/20 |
| Second set: wrongly supported | 5 | 0 |
| Stress variants wrongly approved | 7/18 | 0/18 |

Read these with care. All claims were written with AI help by someone who could see the code,
none is real traffic, and the rules were changed to fix failures the first set showed. The
second set was written before the changes. The stress variants target the same failure types
the rules handle, so 0 there means those types are covered, not that the checker is safe.

## Where it gets it wrong
- Valid rewordings are rejected ("money is returned" for "refunds are paid"), including passives.
- Dropping a limit that is not on the list still passes: "Customers can return unused items"
  when the policy adds "within 30 days".
- Stricter rules reject some fair shortenings, such as leaving out "only".
- Opposites and limiting words are short hand-written lists.

## How it was built
I used Codex for the plan and first version and Claude to review and extend it. The prompts to
Codex were typed by Claude on my behalf.

## What I'd change next
Use an entailment model for rewordings, keep the rules as a veto on numbers, negation and
limits, and compare both on real support answers labelled by someone who has not seen the code.
