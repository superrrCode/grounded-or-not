import json
import unittest
from pathlib import Path

from checker import check, left_out, report


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        path = Path(__file__).with_name("examples.json")
        for case in json.loads(path.read_text(encoding="utf-8")):
            with self.subTest(answer=case["answer"]):
                rows = check(case["reference"], case["answer"])
                self.assertEqual([row[1] for row in rows], case["expected"])

    def test_negation(self):
        for a, b in [("Shipping is free.", "Shipping isn't free."),
                     ("Items can ship.", "Items can't ship."),
                     ("Returns are not allowed.", "Returns are allowed.")]:
            self.assertEqual(next(check(a, b))[1], "contradicted")

    def test_no_pooling(self):
        ref = "Returns are accepted. Exchanges qualify for a full refund."
        answer = "Returns are accepted for a full refund."
        self.assertEqual(next(check(ref, answer))[1], "unsupported")

    def test_pronoun_does_not_block_support(self):
        ref = "Customers can return unused items within 30 days."
        answer = "You can return unused items within 30 days."
        self.assertEqual(next(check(ref, answer))[1], "supported")

    def test_left_out_fact_is_flagged(self):
        required = "Returns expire after 30 days. Shipping fees are not refunded."
        answer = "Returns expire after thirty days."
        self.assertEqual(left_out(required, answer), ["Shipping fees are not refunded."])

    def test_compound_sentence_is_judged_in_halves(self):
        result = report("Shipping is free.", "Shipping is free, and returns are instant.")
        self.assertEqual([c["verdict"] for c in result["claims"]], ["supported", "unsupported"])
        self.assertEqual(result["overall"], "partly supported")

    def test_thousands_separator_is_one_number(self):
        ref = "The limit is 1,000 dollars."
        self.assertEqual(next(check(ref, "The limit is 1 dollars."))[1], "contradicted")
        self.assertEqual(next(check(ref, "The limit is 1000 dollars."))[1], "supported")

    def test_wont_reads_as_will_not(self):
        ref = "Refunds will not be issued."
        self.assertEqual(next(check(ref, "Refunds won't be issued."))[1], "supported")

    def verdict(self, ref, answer):
        return next(check(ref, answer))[1]

    def test_dropped_condition_is_not_supported(self):
        for ref, answer in [("Plans renew unless paused.", "Plans renew."),
                            ("Trainers are available only on weekends.", "Trainers are available."),
                            ("Customers can return unused items.", "Customers can return items.")]:
            self.assertEqual(self.verdict(ref, answer), "unsupported", answer)

    def test_reordered_words_are_not_supported(self):
        ref = "Bookings are credited to the account."
        self.assertEqual(self.verdict(ref, "The account is credited to bookings."), "unsupported")

    def test_before_and_after_contradict(self):
        ref = "Guests sign before entering."
        self.assertEqual(self.verdict(ref, "Guests sign after entering."), "contradicted")

    def test_plural_and_verb_s_match(self):
        ref = "The studio does not sell day passes."
        self.assertEqual(self.verdict(ref, "The studio sells day passes."), "contradicted")

    def test_no_stress_mutant_is_approved(self):
        from stress import run
        total, passed = run("Refunds are paid only after inspection within 5 days.")
        self.assertGreater(total, 3)
        self.assertEqual(passed, [])


if __name__ == "__main__":
    unittest.main()
