"""The simulator reads these values on paths no sweep of games reaches (tools/inventory.py deep): each test sets up the case
by hand and shows the result moves with the value. tools/values/scope.json names them as "tested"."""
from datetime import date
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "tools"), str(Path(__file__).resolve().parents[1] / "tools/tuner")]
import engine  # noqa: E402
import centres  # noqa: E402
import economy  # noqa: E402
import levers  # noqa: E402

g, D = engine.g, engine.depression


def economy_(bot="ai", n=4, **K):
    cfg = engine.defaults()
    cfg["inputs"]["fiscal_profiles"] = 0
    e = engine.Economies(engine.current() | K, cfg, bot, n, 7)
    e.step()
    return e


def swap(mod, name, value):
    """Set mod.name for a with block, and back."""
    class S:
        def __enter__(self):
            self.was = getattr(mod, name)
            setattr(mod, name, value)

        def __exit__(self, *a):
            setattr(mod, name, self.was)
    return S()


class Reach(unittest.TestCase):
    def pledge(self, **K):
        e = economy_(**({"AI_PLEDGE_CHANCE": 100} | K))
        e.pledge[:] = False
        e.pledge_leave[:] = 0
        e.in_panic[:] = e.in_default[:] = False
        e.stand[:] = 1
        e.tech_line, e.tech_at["banking"] = None, np.zeros(e.n, int)
        e.reserves[:] = 1.0
        e.sdebt[:] = [0.1, 0.32, 0.45, 0.6]
        e.pledge_month()
        return e.pledge.copy()

    def test_ai_pledge_debt(self):  # AI_PLEDGE_DEBT: the AI pledges below it
        self.assertFalse(np.array_equal(self.pledge(AI_PLEDGE_DEBT=0.3), self.pledge(AI_PLEDGE_DEBT=0.4)))

    def test_exch_pledge_debt(self):  # centres.PLEDGE_DEBT: no pledge above it
        with swap(centres, "PLEDGE_DEBT", 0.3):
            low = self.pledge(AI_PLEDGE_DEBT=1)
        self.assertFalse(np.array_equal(low, self.pledge(AI_PLEDGE_DEBT=1)))

    def test_ai_pledge_leave(self):  # AI_PLEDGE_LEAVE: notice above it
        def leave(x):
            e = economy_(AI_PLEDGE_LEAVE=x)
            e.pledge[:], e.pledge_leave[:], e.in_default[:] = True, 0, False
            e.sdebt[:], e.reserves[:] = 0.45, 1.0
            e.pledge_month()
            return e.pledge_leave.copy()
        self.assertFalse(np.array_equal(leave(0.4), leave(0.5)))

    def test_exch_pledge_break(self):  # centres.PLEDGE_BREAK: a default breaks it, taking this much confidence
        def broke(c):
            with swap(centres, "PLEDGE_BREAK", {"conf": c, "legit": 10}):
                e = economy_()
                e.pledge[:], e.in_default[:], e.conf[:] = True, True, 50
                e.pledge_month()
                return e.conf.copy()
        self.assertFalse(np.array_equal(broke(15), broke(25)))

    def worlds(self, months, **inputs):
        cfg = engine.defaults()
        cfg["inputs"].update(inputs | {"ld_months": [months, months]})
        K = engine.current()
        K["LADDER"] = (K["LEV_SAFE"], *engine.lv.LADDER[1:])
        return engine.DepressionWorlds(K, cfg, 64, 7, 1)

    def test_depression_max(self):  # DEPRESSION_MAX: a phase's months at most
        with swap(D, "DEPRESSION_MAX", 50):
            a = self.worlds(80).duration.max()
        self.assertNotEqual(a, self.worlds(80).duration.max())

    def test_second_chance(self):  # SECOND_CHANCE: share of worlds that can have a second
        with swap(D, "SECOND_CHANCE", 10):
            a = self.worlds(20).can_repeat.copy()
        self.assertFalse(np.array_equal(a, self.worlds(20).can_repeat))

    def test_max_per_game(self):  # MAX_PER_GAME: phase lengths drawn for this many
        with swap(D, "MAX_PER_GAME", 3):
            a = self.worlds(20).duration.shape
        self.assertNotEqual(a, self.worlds(20).duration.shape)

    def test_charter_cost_and_lock(self):  # centres.CHARTER_COST, CHARTER_LOCK: the second charter
        for cost, lock in ((0.25, 10), (0.5, 10), (0.25, 3)):
            with self.subTest(cost=cost, lock=lock), swap(centres, "CHARTER_COST", cost), swap(centres, "CHARTER_LOCK", lock):
                e = economy_("careful")
                e.tech_line = None
                e.tech_at["banking"][:] = 0
                e.law_mult[:], e.trust[:], e.renown[:] = 1, 100, 2
                self.assertTrue(e.grant_charter("commodity").all())
                e.m += 12 * lock - 1
                self.assertFalse(e.grant_charter("money").any())
                np.testing.assert_array_equal(e.charter, 1)
                np.testing.assert_array_equal(e.trust, 100)
                np.testing.assert_array_equal(e.renown, 2)
                e.m += 1
                self.assertTrue(e.grant_charter("money").all())
                np.testing.assert_array_equal(e.charter, 2)
                np.testing.assert_array_equal(e.trust, 100 * (1 - cost))
                np.testing.assert_array_equal(e.renown, 0)

    def test_broke_weeks(self):  # economy.BROKE_WEEKS: nearly bankrupt this many weeks out
        def near(w):
            with swap(economy, "BROKE_WEEKS", w):
                e = economy_()
                e.observed_near[:] = False
                e.base_debt[:], e.base_cash[:], e.cash_draw[:] = 0.5, 0, 0
                e.credit_capacity[:] = 1
                e.net_income[:] = [-0.01, -0.02, -0.03, -0.05]
                e.base_net = e.net_income.copy()
                e.finances()
                return e.nearly_broke.copy()
        self.assertFalse(np.array_equal(near(20), near(15)))

    def test_rescue_months_private(self):  # RESCUE_MONTHS_PRIVATE: without Central Banking, a long panic's rescue
        def months(x):
            e = economy_(RESCUE_MONTHS_PRIVATE=x)
            e.tech_line, e.tech_at["central_banking"] = None, np.full(e.n, 10 ** 6)
            e.in_panic[:], e.panic[:] = True, 20
            return e.rescue_months()
        self.assertFalse(np.array_equal(months(6), months(7)))

    def test_ai_loose(self):  # AI_LOOSE: the AI encourages a Calm good below it
        def lev(x):
            e = economy_(AI_LOOSE=x, n=1)
            e.share[:] = 0
            e.share[0, :2] = 0.2
            e.word[:] = levers.CALM_WORD
            e.lever[:] = 0
            # between the two loose points, whatever this seed's lean (1.4.0: the persona's temperament sets it)
            e.conf[:], e.net_income[:], e.auth[:] = 30 + e.lean, 10.0, 100.0
            e.in_panic[:] = e.in_default[:] = False
            e.ai_levers(np.zeros(1))
            return e.lever.copy()
        self.assertFalse(np.array_equal(lev(25), lev(35)))

    def test_caught_days_and_from(self):  # CAUGHT_DAYS, CAUGHT_FROM: which foreign hits open the window, and for how long
        def window(days, frm):
            with swap(g, "CAUGHT_DAYS", days), swap(g, "CAUGHT_FROM", frm):
                e = economy_()
                e.caught_m[:] = 0
                e.caught_window(np.array([-1.0, -2.0, -3.0, -6.0]))
                return e.caught_m.copy()
        self.assertFalse(np.array_equal(window(90, 3), window(150, 3)))
        self.assertFalse(np.array_equal(window(90, 3), window(90, 2)))

    def test_hype_min(self):  # HYPE_MIN: interest's floor
        def floor(x):
            with swap(g, "HYPE_MIN", x):
                return economy_().hype_clip(np.array([[0.01, 0.06, 1.0]]))
        self.assertFalse(np.array_equal(floor(0.05), floor(0.08)))

    def test_subsidy_share(self):  # levers.SUBSIDY_SHARE: Encourage's weekly cost, which the AI needs a surplus for
        def subsidy(x):
            with swap(levers, "SUBSIDY_SHARE", x):
                e = economy_()
                e.finances()
                return e.subsidy.copy()
        self.assertFalse(np.array_equal(subsidy(0.2), subsidy(0.3)))

    def toggle(self, wait, grace):
        with swap(levers, "WAIT_MONTHS", wait), swap(levers, "GRACE_DAYS", grace):
            cfg = engine.defaults()
            cfg["player_lever_orders"] = ("1836-02-01 grain restrain",)
            e = engine.Economies(engine.current(), cfg, "hold6", 1, 7)
            e.step()
            e.share[0, 0], e.goods_ids[0, 0], e.word[0, 0], e.law_mult[:], e.lever[:] = 0.2, g.GOODS.index("grain"), 6, 1, 0
            e.auth[:] = 100.0
            e.player_toggle(date(1836, 2, 1), g.GOODS.index("grain"), "restrain", 0)
            return e.lever_wait.copy(), e.grace_until.copy()

    def test_wait_months_and_grace_days(self):  # levers.WAIT_MONTHS, GRACE_DAYS: a player's switch
        self.assertFalse(np.array_equal(self.toggle(3, 7)[0], self.toggle(4, 7)[0]))
        self.assertFalse(np.array_equal(self.toggle(3, 7)[1], self.toggle(3, 9)[1]))


if __name__ == "__main__":
    unittest.main()
