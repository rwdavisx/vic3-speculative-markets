"""Offline contracts for the five exchange charters shipped in beta 1.5.2."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/tuner"))
import engine


class TunerCharterTests(unittest.TestCase):
    def economy(self, n=1, bot="passive", **orders):
        cfg = engine.defaults()
        cfg["inputs"].update(observed_research=0, world_replay=0)
        cfg.update(orders)
        e = engine.Economies(engine.current(), cfg, bot, n, 17)
        e.tech_at["banking"][:] = e.tech_at["stock_exchange"][:] = 0
        e.econ[:] = "interventionism"
        e.set_laws(range(n))
        return e

    def test_monthly_renown_uses_native_trust_band_boundaries(self):
        e = self.economy(7)
        e.stand[:] = 3
        e.trust[:] = [29.99, 30, 59.99, 60, 89.99, 90, 120]
        e.renown[:] = 1
        e.renown_ring[:] = 0
        e.accrue_renown()
        np.testing.assert_array_equal(e.renown_ring, [2, 3, 3, 4, 4, 5, 5])
        np.testing.assert_array_equal(e.renown, [1] * 7)

    def test_renown_banks_one_point_at_one_hundred_keeps_remainder(self):
        e = self.economy(5)
        e.stand[:] = [0, 1, 2, 3, 3]
        e.trust[:] = 90
        e.renown[:] = 9
        e.renown_ring[:] = [98.5, 97.5, 99.5, 96, 99]
        e.law_mult[-1] = 0
        e.accrue_renown()
        np.testing.assert_array_equal(e.renown, [9, 10, 10, 10, 9])
        np.testing.assert_array_equal(e.renown_ring, [99.75, 0, 3.25, 1, 99])

    def test_explicit_owner_orders_five_charters(self):
        for name, kind in (("commodity", 1), ("money", 2), ("share", 3),
                           ("curb", 4), ("free_port", 5)):
            with self.subTest(name=name):
                e = self.economy(player_charter=name)
                e.step()
                self.assertEqual(e.charter[0], kind)
                self.assertFalse(e.worlds.peers.charter.any())

    def test_first_grant_and_replacement_are_atomic_per_country(self):
        e = self.economy(4)
        e.trust[:] = 80
        e.renown[:] = [0, 1, 2, 3]
        np.testing.assert_array_equal(e.grant_charter("commodity"), [True] * 4)
        np.testing.assert_array_equal(e.renown, [0, 1, 2, 3])
        np.testing.assert_array_equal(e.trust, [80] * 4)
        e.m = 119
        self.assertFalse(e.grant_charter("money").any())
        e.m = 120
        self.assertFalse(e.grant_charter("commodity").any())
        np.testing.assert_array_equal(e.grant_charter("money"), [False, False, True, True])
        np.testing.assert_array_equal(e.charter, [1, 1, 2, 2])
        np.testing.assert_array_equal(e.renown, [0, 1, 0, 1])
        np.testing.assert_array_equal(e.trust, [80, 80, 60, 60])
        np.testing.assert_array_equal(e.charter_until, [120, 120, 240, 240])

    def test_all_require_banking_and_share_also_requires_stock_exchange(self):
        for name in ("commodity", "money", "share", "curb", "free_port"):
            with self.subTest(name=name):
                e = self.economy(3)
                e.tech_at["banking"][:] = [100, 0, 0]
                e.tech_at["stock_exchange"][:] = [0, 100, 0]
                np.testing.assert_array_equal(e.grant_charter(name), [False, name != "share", True])

    def month(self, charter, arrange=None):
        e = self.economy()
        e.step()
        e.charter[:] = charter
        e.trace, e.hist = True, []
        if arrange:
            arrange(e)
        e.step()
        return e, e.hist[-1]

    def test_merchants_bourse_increases_crash_scale_by_one_quarter(self):
        def bust(e):
            e.price_sd = lambda: np.zeros_like(e.share)
            e.fast[:] = e.slow[:] = e.ob[:] = e.price_recent[:] = e.price_level[:] = 0
            e.peak[:] = 1
            e.glut[:] = 0
            e.fast[0, 0], e.peak[0, 0], e.start[0, 0] = -0.2, 4, 0.5
            e.category_trend[:] = np.nan
            e.w[0, 0] = 0.1
        plain = self.month(0, bust)[1]
        merchants = self.month(1, bust)[1]
        self.assertEqual(plain["n_end"], 1)
        self.assertLess(plain["c_crash"], 0)
        for key in ("crash_scale", "c_crash"):
            self.assertAlmostEqual(merchants[key], 1.25 * plain[key], delta=0.00015)

    def test_bankers_raise_monthly_issue_ceiling_but_keep_stock_limit(self):
        def high_demand(e):
            e.conf[:] = 95
            e.debt[:] = e.crunch[:] = 0
            e.stance[:] = 3
            e.in_panic[:] = False
            e.K["CREDIT_CEILING"] = 0.05
        plain = self.month(0, high_demand)[1]
        bankers = self.month(2, high_demand)[1]
        self.assertEqual(plain["lent"], plain["ceiling"])
        self.assertEqual(bankers["lent"], bankers["ceiling"])
        self.assertGreater(plain["ceiling"], 0)
        self.assertAlmostEqual(bankers["ceiling"], 1.1 * plain["ceiling"], delta=0.00015)
        self.assertEqual(bankers["credit_limit"], plain["credit_limit"])

    def test_share_market_increases_projected_burst_before_its_cap(self):
        e = self.economy(2)
        e.risk[:] = 0
        e.has_heat[:] = True
        e.heat[:] = 8
        e.charter[:] = [0, 3]
        e.conf[:] = 65
        loss = 65 - e.after_risks()
        self.assertGreater(loss[0], 0)
        self.assertLess(1.25 * loss[0], e.K["BURST_BELOW"])
        self.assertAlmostEqual(loss[1], 1.25 * loss[0])

    def test_share_market_burst_hits_confidence_then_bad_debts(self):
        def shock(heat):
            def arrange(e):
                e.K["BURST_BELOW"] = 100
                e.K["HEAT_FROM"] = 101
                e.K["BURST_PER_HEAT"] = 0.2
                e.K["LEV_BURST_MAX"] = 100
                e.has_heat[:] = True
                e.heat[:] = heat
                e.conf[:] = 35
            return arrange
        for kind, loss in ((0, 2.0), (3, 2.5)):
            _, frame = self.month(kind, shock(10))
            self.assertTrue(frame["burst"])
            self.assertAlmostEqual(frame["c_burst"], -loss)
            self.assertEqual(frame["xs_bad"], 0)

        # With a larger shock, the entire remaining confidence is exhausted.
        # The excess becomes Bad Debts in their own point units.
        for kind, loss in ((0, 50.0), (3, 62.5)):
            e, frame = self.month(kind, shock(250))
            self.assertGreater(frame["xs_bad"], 0)
            self.assertAlmostEqual(frame["xs_bad"], (loss + frame["c_burst"]) * e.debt_point_scale, delta=0.001)

    def test_bankers_bad_debts_reduce_rest_by_one_more_point_per_debt(self):
        def arrange(e):
            e.crunch[:] = 5
            e.bite[:] = 0
        plain = self.month(0, arrange)[0]
        bankers = self.month(2, arrange)[0]
        self.assertEqual(bankers.crunch[0], 5)
        self.assertAlmostEqual(plain.trust_rest[0] - bankers.trust_rest[0], 5 * 1.2)

    def test_curb_leverage_reduces_rest_by_one_extra_point_beyond_seven(self):
        def arrange(e):
            e.lev = lambda pm: np.full(e.n, 9.0)
        plain = self.month(0, arrange)[0]
        curb = self.month(4, arrange)[0]
        self.assertAlmostEqual(plain.trust_rest[0] - curb.trust_rest[0], 2 * 1.2)

    def test_free_port_increases_safe_flight_receipts(self):
        def arrange(e):
            draw_inputs = e.inputs
            def inputs():
                draw_inputs()
                e.foreign[:] = e.war_left[:] = 0
                e.flight[:] = 4
            e.inputs = inputs
            e.conf[:] = 85
            e.in_panic[:] = False
        plain = self.month(0, arrange)[1]["c_foreign"]
        port = self.month(5, arrange)[1]["c_foreign"]
        self.assertGreater(plain, 0)
        self.assertAlmostEqual(port, 1.25 * plain, places=3)

    def test_free_port_extends_new_panic_before_rounding(self):
        def arrange(e):
            e.in_panic[:] = False
            e.panic_cd[:] = e.conf[:] = e.debt[:] = 0
            e.panic_mult[:] = 1
            e.legit[:] = 50
            e.K["PANIC_DAYS"] = 120
            e.K["CONF_RECOVER"] = 0
            e.panic_at = lambda lev: np.full(e.n, 30.0)
        for charter, length in ((0, 4), (5, 5)):
            with self.subTest(charter=charter):
                _, month = self.month(charter, arrange)
                self.assertTrue(month["panic_start"])
                self.assertEqual(month["panic_len"], length)
