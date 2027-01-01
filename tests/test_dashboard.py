"""Runs each page in Streamlit's test harness and uses its filters."""
import unittest

from streamlit.testing.v1 import AppTest

from pipeline.config import DATA
from pipeline.parse import read_csv

PAGES = ["overview", "developments", "states", "domains", "timeline", "stakeholders", "data", "methodology"]
VIEWS = {"states": ("compare", "cm_view", "States"), "domains": ("compare", "cm_view", "Themes"), "timeline": ("compare", "cm_view", "Timeline"),
         "methodology": ("data", "dm_view", "Method and limits")}
EVENTS = read_csv(DATA / "events.csv")


def run(page):
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    if page == "overview":
        return at
    file, key, view = VIEWS.get(page, (page, None, None))
    at = at.switch_page(f"dashboard/pages/{file}.py").run()
    return at.segmented_control(key=key).set_value(view).run() if key else at


def body(at):
    return " ".join(h.proto.body for h in at.get("html"))


class Pages(unittest.TestCase):
    def test_every_page_runs(self):
        for p in PAGES:
            with self.subTest(p):
                self.assertFalse(run(p).exception)

    def test_headline_figure_follows_the_filter(self):
        at = run("overview")
        self.assertIn(f"<b>{len(EVENTS)}</b><span>developments tracked", body(at))
        at.multiselect(key="ov_place").set_value(["Odisha"]).run()
        n = sum(e["state"] == "Odisha" for e in EVENTS)
        self.assertIn(f"<b>{n}</b><span>developments tracked", body(at))
        self.assertFalse(at.exception)

    def test_empty_result_is_handled(self):
        for page, key in (("developments", "nd_q"), ("overview", "ov_q")):
            at = run(page)
            at.text_input(key=key).set_value("zzzz no such thing").run()
            self.assertFalse(at.exception)
            self.assertIn("No records match", body(at))

    def test_filters_to_nothing_keep_charts_alive(self):
        at = run("overview")
        at.multiselect(key="ov_place").set_value(["Odisha"])
        at.multiselect(key="ov_domain").set_value(["Psycho-social impacts"]).run()
        self.assertFalse(at.exception)
        at = run("timeline")
        at.multiselect(key="tl_place").set_value(["Odisha"])
        at.multiselect(key="tl_domain").set_value(["Psycho-social impacts"]).run()
        self.assertFalse(at.exception)

    def test_same_state_twice(self):
        at = run("states")
        at.selectbox(key="se_b").set_value("Telangana").run()
        self.assertFalse(at.exception)

    def test_each_domain_opens(self):
        at = run("domains")
        for option in at.selectbox(key="rd_domain").options:
            at.selectbox(key="rd_domain").set_value(option).run()
            self.assertFalse(at.exception, option)


class Downloads(unittest.TestCase):
    def test_filter_count_matches_the_dataset(self):
        at = run("data")
        at.multiselect(key="da_place").set_value(["Gujarat"])
        at.multiselect(key="da_sig").set_value(["Medium"]).run()
        n = sum(e["state"] == "Gujarat" and e["significance_category"] == "Medium" for e in EVENTS)
        self.assertIn(f"{n} of {len(EVENTS)} rows match", body(at))
        self.assertEqual(len(at.dataframe[0].value), n)

    def test_state_theme_and_month_filters_combine(self):
        at = run("data")
        at.multiselect(key="da_place").set_value(["Karnataka", "Kerala"])
        at.multiselect(key="da_domain").set_value(["AI policy and institutional capacity"])
        at.multiselect(key="da_month").set_value([5, 8]).run()
        want = {e["event_summary"] for e in EVENTS if e["state"] in ("Karnataka", "Kerala") and e["first_reported_date"][5:7] in ("05", "08")
                and e["primary_domain"] == "AI policy and institutional capacity"}
        self.assertTrue(want)
        self.assertEqual(set(at.dataframe[0].value["event_summary"]), want)

    def test_every_kind_of_row_opens_and_can_be_empty(self):
        for kind in ("Developments", "News articles", "Organisations"):
            at = run("data")
            at.segmented_control(key="da_kind").set_value(kind).run()
            self.assertFalse(at.exception, kind)
            at.text_input(key="da_q").set_value("zzzz none").run()
            self.assertFalse(at.exception, kind)
            self.assertIn("0 of", body(at))


class Review(unittest.TestCase):
    def test_confirm_needs_the_source_opened(self):
        before = (DATA / "annotations.csv").read_bytes()
        at = AppTest.from_file("../review.py", default_timeout=60).run()
        self.assertFalse(at.exception)
        next(b for b in at.button if b.label == "Confirm").click().run()
        self.assertIn("tick the box", at.warning[0].value)
        self.assertEqual(before, (DATA / "annotations.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
