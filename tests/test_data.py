"""Checks on the exported files themselves."""
import unittest

from pipeline.config import DATA
from pipeline.parse import read_csv


class Exports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ev, cls.ar, cls.st = (read_csv(DATA / f"{n}.csv") for n in ("events", "articles", "stakeholders"))
        cls.ids = {e["event_id"] for e in cls.ev}

    def test_ids_are_unique(self):
        self.assertEqual(len(self.ids), len(self.ev))
        self.assertEqual(len({a["article_id"] for a in self.ar}), len(self.ar))

    def test_links_between_tables_hold(self):
        linked = {a["event_id"] for a in self.ar if a["event_id"]}
        self.assertEqual(linked, self.ids)
        self.assertEqual({s["event_id"] for s in self.st}, self.ids)

    def test_article_counts_match(self):
        for e in self.ev:
            self.assertEqual(int(e["article_count"]), sum(a["event_id"] == e["event_id"] for a in self.ar), e["event_id"])

    def test_every_event_has_a_source_and_an_excerpt(self):
        for e in self.ev:
            self.assertTrue(e["primary_source_url"] or e["supporting_source_urls"], e["event_id"])
            self.assertTrue(e["supporting_evidence_excerpt"], e["event_id"])

    def test_verified_means_official_text_was_read(self):
        read = {a["event_id"] for a in self.ar if a["verification_status"] == "Verified" and a["raw_text_excerpt"]
                and a["source_tier"] in ("E1", "E2")}
        self.assertEqual({e["event_id"] for e in self.ev if e["verification_status"] == "Verified"}, read)

    def test_dates_are_inside_the_window(self):
        for e in self.ev:
            self.assertTrue("2026-01-01" <= e["first_reported_date"] <= "2026-12-31", e["event_id"])

    def test_no_near_identical_summaries(self):
        self.assertEqual(len({e["event_summary"].lower() for e in self.ev}), len(self.ev))


if __name__ == "__main__":
    unittest.main()
