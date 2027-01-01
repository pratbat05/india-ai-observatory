import re
import unittest

from pipeline.classify import activities, funding, stage
from pipeline.evidence import assess, excerpt, source_tier
from pipeline.extract_events import in_scope
from pipeline.filter import classify
from pipeline.parse import canonical_url
from pipeline.schema import Event
from pipeline.score import score

D = "2026-06-01"


class Scope(unittest.TestCase):
    def test_state_spellings_normalise(self):
        for name in ("Uttar Pradesh", "Uttar-Pradesh", "UP govt"):
            self.assertEqual(classify(f"{name} government launches AI mission", D)[0], "Uttar Pradesh", name)

    def test_sixth_state_and_union_are_separate(self):
        self.assertEqual(classify("Odisha government signs MoU for AI centre", D)[0], "Odisha")
        self.assertEqual(classify("MeitY launches AI safety guidelines", D)[0], "Union")

    def test_state_outside_the_sample_is_rejected(self):
        self.assertEqual(classify("Lakshadweep government launches AI policy", D)[1], "other_state")

    def test_punjab_in_pakistan_is_left_out(self):
        row = {"article_id": "x", "title": "Punjab CM launches AI mission", "date": D, "publisher_url": "https://www.dawn.com"}
        for publisher, expected in (("Dawn", 0), ("The Tribune", 1)):
            kept, _ = in_scope([{**row, "publisher": publisher}])
            self.assertEqual(len(kept["Punjab"]), expected, publisher)

    def test_union_minister_in_a_state_is_national(self):
        self.assertEqual(classify("Union Minister launches AI service for farmers from Jaipur", D)[0], "Union")

    def test_indiaai_counts_as_an_ai_term(self):
        self.assertEqual(classify("IndiaAI Mission released foundation models EKA-1", D)[0], "Union")

    def test_non_ai_story_is_rejected(self):
        self.assertEqual(classify("Telangana government launches bus service", D)[1], "no_ai_term")


class Tags(unittest.TestCase):
    def test_unknown_stage_fails_loudly(self):
        with self.assertRaises(ValueError):
            stage("nearly done")

    def test_mou_value_is_never_public_spending(self):
        amount, currency, status = funding("X signed an MoU for a ₹70,000 crore AI data centre.", "MoU signed", "DEV")
        self.assertEqual((amount, currency), (700_000_000_000, "INR"))
        self.assertIn("not public spending", status)

    def test_no_amount_stays_empty(self):
        self.assertEqual(funding("Odisha launched an AI course.", "Operational", "TAL"), ("", "", ""))

    def test_unmatched_activity_is_not_called_policy(self):
        self.assertEqual(activities("Odisha did a thing."), ["Not classified"])

    def test_trai_is_not_found_inside_training(self):
        self.assertNotIn("Regulation and legislation", activities("Gujarat began AI training for teachers."))


class Evidence(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(source_tier("PIB", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1"), "E2")
        self.assertEqual(source_tier("DD News", "https://ddnews.gov.in/en/x/"), "E3")
        self.assertEqual(source_tier("The Hindu", "https://www.thehindu.com/a"), "E3")
        self.assertEqual(source_tier("Some blog", "https://example.com/a"), "E4")

    def test_same_publisher_twice_is_not_corroboration(self):
        m = {"source_tier": "E3", "verification_status": "Pending verification", "publisher": "The Hindu"}
        self.assertEqual(assess([m, dict(m)])[1], "Pending verification")
        self.assertEqual(assess([m, {**m, "publisher": "Mint"}])[1], "Partially verified")

    def test_unrelated_official_text_gives_no_excerpt(self):
        text = "Share this page with others and add it to your list of favourites for reading at a later time. " * 2
        self.assertEqual(excerpt(text, "IndiaAI launches foundation model challenge"), "")

    def test_canonical_url_drops_tracking(self):
        self.assertNotIn("utm_", canonical_url("https://a.com/x?utm_source=b&id=3"))


class Score(unittest.TestCase):
    def event(self, **kw):
        return {"state": "Odisha", "event_summary": "Odisha did a thing.", "funding_amount": None, "funding_currency": None,
                "implementation_stage": "Announced", "government_involvement": "Direct government initiative",
                "activity_types": ["Education and skilling"], "safl_lens": [], "scope_relevance": "Contextual", **kw}

    def test_bounds_and_order(self):
        low = score(self.event(implementation_stage="Proposed"))
        high = score(self.event(state="Union", implementation_stage="Approved", safl_lens=["Control"],
                                scope_relevance="Direct", activity_types=["Regulation and legislation"]))
        self.assertTrue(0 <= low["significance_score"] < high["significance_score"] <= 100)
        self.assertTrue(re.search(r"Scale \d/5", low["significance_rationale"]))

    def test_schema_rejects_extra_columns(self):
        with self.assertRaises(ValueError):
            Event(made_up="x")


if __name__ == "__main__":
    unittest.main()
