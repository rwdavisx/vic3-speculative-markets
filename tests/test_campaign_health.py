"""Check the campaign reader against dropped, repeated and truncated log records."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from campaign_health import samples


def fake_log(years):
    text = []
    for i in range(4 * years):
        text.extend([
            f"HOTFIX INFO health_sample={i + 1} markets=30 mapped_rates=30 nonmedium=7 "
            "outstanding_credit=18 trust_records=9 panics=1 bad_debts=2 invalid=0 "
            f"day={(1836 + i // 4) * 365 + [59, 151, 243, 334][i % 4]}",
            "HOTFIX PASS health_observed_live_markets",
            "HOTFIX PASS health_country_values_valid",
        ])
    if years == 100:
        text += ["HOTFIX PASS health_full_campaign_coverage", "HOTFIX SUITE COMPLETE"]
    return "\n".join(text)


class CampaignReaderTests(unittest.TestCase):
    def test_century_and_short_pilot_have_distinct_requirements(self):
        text = fake_log(100)
        observations, century = samples(text, 100)
        self.assertEqual((len(observations), century["assertions_passed"]), (400, 801))
        self.assertEqual(observations[0]["date"], "1836-03-01")
        self.assertEqual(observations[-1]["date"], "1935-12-01")
        self.assertEqual(century["totals"]["markets"], 12000)
        self.assertTrue(century["scheduled_dates_ok"] and century["assertion_gate"])
        self.assertFalse(samples(text.split("HOTFIX SUITE COMPLETE")[0], 100)[1]["assertion_gate"])
        pilot = fake_log(1)
        self.assertTrue(samples(pilot, 1)[1]["assertion_gate"])
        self.assertFalse(samples(pilot, 100)[1]["assertion_gate"])
        self.assertFalse(samples(pilot, 100)[1]["scheduled_dates_ok"])

    def test_duplicate_wrong_quarter_and_malformed_lines_cannot_hide_behind_pass_counts(self):
        text = fake_log(1)
        for broken in (text.replace("day=670291", "day=670199"), text.replace("sample=1", "sample=2"),
                       text.replace("day=670199", "day=670199.5"),
                       text.replace("panics=1", "panics=?"), text + "\nHOTFIX INFO health_sample="):
            self.assertFalse(samples(broken, 1)[1]["scheduled_dates_ok"])
        for broken in (text.replace("invalid=0", "invalid=1"), text.replace("mapped_rates=30", "mapped_rates=2"),
                       text + "\nHOTFIX FAIL unknown", text + "\nHOTFIX PASS health_observed_live_markets"):
            self.assertFalse(samples(broken, 1)[1]["assertion_gate"])


if __name__ == "__main__":
    unittest.main()
