# Grounded or not

Give it a reference text and an AI answer; it marks each claim `supported`, `unsupported` or
`contradicted`. Python 3.9+, standard library only.

```sh
python3 checker.py "Returns expire after 30 days." "Returns expire after sixty days."
python3 checker.py --files reference.txt answer.txt
python3 -m unittest -v
```

Each line shows the verdict, claim, reason and closest evidence. A dash means no match.
Use one claim per sentence, line or semicolon-separated clause.

## Rules
Support requires all content words of a claim to be in a single reference sentence. A negation
flip, a known opposite or a changed integer signals contradiction when the other terms match.
Otherwise a missing word means unsupported.

## Where it gets it wrong
- Valid paraphrases are rejected, such as "delivery" for "shipping".
- Word sets lose order, so reversed roles ("the seller pays the customer") pass.
- Dropped conditions pass: "Customers can return items" against a policy about unused items.
- Ignoring pronouns means "we pay" and "you pay" look the same.
- Opposites are a short hand-written list. Negation applies to a whole sentence.
- Number words cover 0 to 19 and tens up to 90; compound numbers can mislead.

## What I'd change next
Use an entailment model for the verdict, keep the number check, and measure both on labelled answers.
