from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/tuner"))
import engine
import lab


class TunerParityTests(unittest.TestCase):
    def test_sentiment_staggered_starts_full_terms_and_fresh_evidence(self):
        e = self.economy("passive")
        e.law_mult[:] = 1
        e.share[:] = 0
        e.share[0, :3] = [0.001, 0.04, 0]
        e.sentiment_case[:] = e.sentiment_term[:] = 0
        prices = np.zeros_like(e.share)
        prices[0, :3] = [0.10, 0, 0.75]
        roll = np.array([[0.999, 0.999]])
        for month in range(1, 19):
            if month == 4:
                prices[0, 1] = -0.10
            if month == 7:
                prices[0, 0] = -0.30
            e.advance_sentiment(prices, roll)
            self.assertEqual(e.sentiment_term[0, 0], 18 - month if 6 <= month <= 17 else 0)
            self.assertEqual(e.sentiment_term[0, 1], month - 21 if month >= 9 else 0)
            self.assertEqual(e.sentiment_term[0, 2], 0)
        self.assertEqual(e.sentiment_case[0, 0], -1)

    def test_sentiment_quiet_roll_uncapped_awards_and_law_exit(self):
        e = self.economy("passive")
        e.law_mult[:] = 1
        e.share[:] = 0.02
        prices = np.full_like(e.share, 0.20)
        prices[:, 4:] *= -1
        e.sentiment_case[:] = e.sentiment_term[:] = 0
        for _ in range(10):
            e.advance_sentiment(prices, np.zeros((1, 2)))
        self.assertFalse(e.sentiment_term.any())
        for _ in range(6):
            e.advance_sentiment(prices, np.full((1, 2), 0.999))
        self.assertEqual((e.sentiment_term > 0).sum(), 4)
        self.assertEqual((e.sentiment_term < 0).sum(), 6)
        e.law_mult[:] = 0
        e.advance_sentiment(prices, np.full((1, 2), 0.999))
        self.assertFalse(e.sentiment_term.any())
        self.assertFalse(e.sentiment_case.any())

    def test_established_goods_have_two_tickets_to_a_small_goods_one(self):
        e = self.economy("passive", n=7)
        e.law_mult[:] = 1
        e.share[:] = 0
        e.share[:, :2] = [0.001, 0.01]
        e.sentiment_case[:] = e.sentiment_term[:] = 0
        e.sentiment_case[:, :2] = 5
        rolls = np.zeros((7, 2))
        rolls[:, 0] = (np.arange(7) + 0.5) / 7
        e.advance_sentiment(np.full_like(e.share, 0.10), rolls)
        self.assertEqual((e.sentiment_term[:, 0] > 0).sum(), 1)
        self.assertEqual((e.sentiment_term[:, 1] > 0).sum(), 2)
        self.assertEqual((e.sentiment_term.sum(1) == 0).sum(), 4)

    def test_requested_bank_rates_wait_for_research_and_move_monthly(self):
        for name, target in (("loose", 3), ("cheap", 2), ("easy", 1), ("normal", 0),
                             ("dear", -1), ("steep", -2), ("tight", -3)):
            with self.subTest(rate=name):
                e = self.economy("passive", configure=lambda cfg: cfg.update(player_credit=name))
                e.stance[:] = 0
                e.tech_at["central_banking"][:] = 1000
                e.decide()
                self.assertEqual(e.stance[0], 0)
                e.tech_at["central_banking"][:] = 0
                for month in (1, 2, 3, 4):
                    e.step()
                    self.assertEqual(e.stance[0], np.sign(target) * min(month, abs(target)))

    def test_charter_prerequisites_first_grant_lock_and_trust_cost(self):
        e = self.economy("passive")
        e.law_mult[:] = 1
        e.charter[:] = e.charter_until[:] = 0
        e.tech_at["banking"][:] = e.tech_at["stock_exchange"][:] = 1000
        self.assertFalse(e.grant_charter("money")[0])
        e.tech_at["banking"][:] = 0
        e.law_mult[:] = 0
        self.assertFalse(e.grant_charter("money")[0])
        e.law_mult[:] = 1
        before = e.trust[0]
        self.assertTrue(e.grant_charter("money")[0])
        self.assertEqual(e.trust[0], before)
        self.assertFalse(e.grant_charter("commodity")[0])
        e.m += engine.centres.CHARTER_LOCK * 12
        self.assertFalse(e.grant_charter("share")[0])
        e.tech_at["stock_exchange"][:] = 0
        e.renown[:] = 2
        self.assertTrue(e.grant_charter("share")[0])
        self.assertEqual(e.trust[0], before * (1 - engine.centres.CHARTER_COST))

    def test_reckless_trust_converges_without_overshooting(self):
        for start in (0.0, engine.centres.CALM):
            e = self.economy("passive")
            e.lax[:], e.trust[:] = 0.99, start
            e.rival_trust[:] = 0
            e.step()
            step = e.K["TRUST_REST_STEP"] * engine.centres.TRUST_MONTH
            self.assertAlmostEqual(e.trust[0], start + np.clip(e.trust_rest[0] - start, -step, step))

    def price_fixture(self, gap):
        e = self.economy("passive")
        e.price_sd = lambda: np.zeros_like(e.share)
        e.law_mult[:] = 1
        e.fast[:] = e.slow[:] = e.price_level[:] = e.price_recent[:] = e.ob[:] = e.glut[:] = 0
        e.peak[:] = 1
        e.fast[0, 0] = gap
        return e

    def test_price_response_preserves_direction_and_confirmation(self):
        def rising(peer):
            e = self.price_fixture(0.02)
            e.category_trend[:] = peer
            e.step()
            return e.h_raw[0, :2]
        neutral, isolated, broad = rising(np.nan), rising(-1000), rising(1000)
        self.assertAlmostEqual((isolated[0] - 1) * 2, broad[0] - 1)
        self.assertGreater(isolated[0], 1)
        self.assertAlmostEqual(broad[0], neutral[0])
        self.assertEqual(broad[1], 1)

    def test_cheap_rate_only_amplifies_rising_prices(self):
        def market_response(stance, gap):
            e = self.price_fixture(gap)
            e.category_trend[:] = 0
            e.stance[:] = stance
            e.step()
            return e.h_raw[0, 0], e.category_trend.copy()
        normal, before = market_response(0, -0.02)
        cheap, after = market_response(3, -0.02)
        np.testing.assert_allclose(after, before, equal_nan=True)
        self.assertAlmostEqual(normal, cheap)
        self.assertLess(cheap, 1)
        normal, before = market_response(0, 0.02)
        cheap, after = market_response(3, 0.02)
        np.testing.assert_allclose(after, before, equal_nan=True)
        self.assertGreater(cheap, normal)

    def test_result_flags_a_ceiling_that_clips_the_final_technology_tier(self):
        e = self.economy()
        for tech in engine.LADDER_TECHS:
            e.tech_at[tech][:] = 0
        top = engine.lv.LADDER[-1]
        for ceiling in (top - 2, top, top + 2):
            e.K["LEV_RUIN"] = ceiling
            self.assertEqual(e.credit_limit()[0], min(ceiling, top))
            self.assertEqual(bool(lab.credit_tier_note(e.K)), ceiling < top)

    def test_restrained_good_gets_half_the_normal_lending_pull(self):
        e = self.price_fixture(0.5)
        e.trace, e.hist = True, []
        e.category_trend[:] = np.nan
        e.lever[0, 0], e.share[0, 0] = -1, 0.05
        e.lax[:] = 0.5
        e.step()
        heat = np.clip((e.h[0, 0] - 1) / 5, 0, 1)
        expected = 0.05 * heat * e.K["EXP_PULL"] * engine.exposure.RESTRAINED
        self.assertGreater(expected, 0)
        self.assertAlmostEqual(e.hist[-1]["boom_share"], expected, places=4)

    def economy(self, bot="ai", n=1, configure=None, replay=False):
        cfg = engine.defaults()
        cfg["inputs"]["observed_research"] = int(replay)
        if configure:
            configure(cfg)
        e = engine.Economies(engine.current(), cfg, bot, n, 7)
        e.step()
        return e

    def test_research_requires_prerequisites(self):
        def scenario(cfg):
            cfg["inputs"]["observed_research"] = 0
            cfg["tech_years"].update(investment_banks=[1, 1], mutual_funds=[3, 3], central_banking=[9, 9])
        e = self.economy(configure=scenario)
        self.assertGreaterEqual(e.tech_at["investment_banks"][0], 9 * 12)
        self.assertGreaterEqual(e.tech_at["mutual_funds"][0], 9 * 12)

    def test_modeled_goods_cannot_exceed_entire_market(self):
        def scenario(cfg):
            cfg["inputs"].update(goods=[24, 24], good_share=[0.2, 0.2])
        e = self.economy(configure=scenario)
        self.assertLessEqual(e.share.sum(), 1 + 1e-12)

    def test_explicit_rate_overrides_the_player_style(self):
        e = self.economy("hold6", configure=lambda cfg: cfg.update(player_credit="tight"))
        e.tech_at["central_banking"][:] = 0
        e.stance[:] = 0
        e.in_panic[:] = False
        for target in (-1, -2, -3):
            e.step()
            self.assertEqual(e.stance[0], target)

    def test_panic_allows_immediate_bank_rate_change(self):
        e = self.economy("passive", configure=lambda cfg: cfg.update(player_credit="tight"))
        e.tech_at["central_banking"][:] = 0
        e.stance[:] = 3
        e.in_panic[:] = True
        e.decide()
        self.assertEqual(e.stance[0], -3)

    def test_ai_raises_rate_one_level_per_pulse_with_bad_debts(self):
        e = self.economy(configure=lambda cfg: cfg.update(player_credit="loose"))
        e.tech_at["central_banking"][:] = 0
        e.stance[:] = 0
        for expected in (-1, -2, -3):
            e.crunch[:] = 8
            e.temper[:] = 0
            e.in_panic[:] = e.fever[:] = False
            e.step()
            self.assertEqual(e.stance[0], expected)

    def test_ai_borrows_shortfall_after_spending_gold_on_rescue(self):
        e = self.economy()
        e.tech_at["banking"][:] = 0
        e.in_panic[:] = True
        e.panic[:] = 24
        e.econ[:] = "interventionism"
        e.in_default[:] = e.nearly_broke[:] = e.rescued[:] = e.bailed[:] = False
        e.crunch[:] = 10
        e.sdebt[:] = 0
        e.reserves[:] = e.rescue_cost()
        e.ai_u[:] = 0
        e.decide()
        self.assertTrue(e.did_rescue[0])
        self.assertTrue(e.did_bailout[0])
        self.assertGreater(e.sdebt[0], 0)
        self.assertAlmostEqual(e.reserves[0], 0)

    def test_buyup_cannot_be_used_in_default_by_player(self):
        e = self.economy("reckless")
        e.in_default = np.ones(e.n, bool)
        e.tech_at["banking"][:] = 0
        e.crunch[:] = 10
        e.decide()
        self.assertFalse(e.did_bailout[0])

    def test_ai_cannot_rescue_when_nearly_bankrupt(self):
        e = self.economy()
        e.nearly_broke = np.ones(e.n, bool)
        e.tech_at["banking"][:] = 0
        e.in_panic[:] = True
        e.panic[:] = 4
        e.reserves[:] = 1
        e.sdebt[:] = 0
        e.ai_u[:] = 0
        e.decide()
        self.assertFalse(e.did_rescue[0])

    def test_long_depression_requires_a_new_eligible_origin(self):
        e = self.economy()
        w = e.worlds
        w.opens[:] = 10
        w.can_repeat[:] = True
        panic = np.zeros((1, w.powers), bool)
        panic[0, 0] = True
        self.assertFalse(w.advance(9, panic)[1].any())
        self.assertFalse(w.advance(10, np.zeros_like(panic))[1].any())
        self.assertTrue(w.advance(11, panic)[1][0])
        reopen = int(w.opens[0])
        panic[0, 1] = True
        self.assertFalse(w.advance(reopen - 1, panic)[1][0])
        panic[0, 1] = False
        self.assertFalse(w.advance(reopen, panic)[1][0])
        panic[0, 1] = True
        self.assertTrue(w.advance(reopen + 1, panic)[1][0])
        self.assertFalse(w.advance(int(w.opens[0]), np.ones_like(panic))[1][0])

    def test_ai_selects_affordable_good_and_requires_surplus(self):
        e = self.economy()
        e.auth[:] = 100
        e.lever[:] = 0
        e.lever_cost[:] = 40
        e.lever_cost[0, 0] = 60
        e.risk[:] = 0
        e.risk[0, :2] = [20, 10]
        e.conf[:] = 100
        e.ai_levers(np.zeros(e.n))
        self.assertEqual(e.lever[0, :2].tolist(), [0, -1])
        e.lever[:] = 0
        e.conf[:] = 0
        e.word[:] = engine.levers.CALM_WORD
        e.subsidy[:] = 0.001
        e.net_income[:] = 0.001 * engine.levers.AI_FUNDS
        e.ai_levers(np.zeros(e.n))
        self.assertFalse((e.lever > 0).any())
        e.net_income[:] += 0.0001
        e.ai_levers(np.zeros(e.n))
        self.assertEqual((e.lever > 0).sum(), 1)
        e.net_income[:] = -0.001
        e.ai_levers(np.zeros(e.n))
        self.assertFalse((e.lever > 0).any())

    def test_act_suspension_shortens_panic_at_full_strength(self):
        e = self.economy()
        e.enacted["currency"][:] = True
        e.in_panic[:] = True
        e.panic[:] = 5
        e.sdebt[:] = 0.7  # the AI will not lend to the banks this deep in debt (journal.MONTHLY_AI), so it suspends
        e.ai_journal(np.ones((e.n, 3)))
        self.assertTrue(e.rescued[0])
        self.assertEqual(e.panic[0], engine.journal.SUSPEND_MONTHS)
        e.feedback()
        self.assertEqual(e.panic_tp[0], e.K["PANIC_THROUGHPUT"])

    def test_equal_calm_goods_follow_generated_good_order(self):
        e = self.economy()
        e.auth[:] = 1000
        e.lever[:] = 0
        e.conf[:] = 0
        e.net_income[:] = 0.1
        e.word[:] = 0
        e.word[0, :2] = engine.levers.CALM_WORD
        e.goods_ids[0, :2] = [15, 5]
        e.h[0, :2] = 1
        e.ai_levers(np.zeros(e.n))
        self.assertEqual(e.lever[0, :2].tolist(), [0, 1])

    def test_custom_fiscal_ranges_and_minimum_treasury_cost(self):
        def scenario(cfg):
            cfg["inputs"].update(fiscal_profiles=0, reserves=[0.02, 0.02], weekly_balance=[0, 0])
        e = self.economy(configure=scenario)
        self.assertAlmostEqual(e.reserves[0], 0.02)
        e.gdp[:] = 100000
        self.assertAlmostEqual(e.treasury_price(np.array([0.0001]))[0], 0.01)

    def test_peers_only_draw_great_power_finances_in_each_era(self):
        e = self.economy(n=9)
        _, p = engine.fiscal.profiles()
        self.assertEqual(e.worlds.peers.fiscal_ranks.shape[0], len(p["gp"]))
        peers = e.worlds.peers
        for era, ranks in enumerate(peers.fiscal_ranks):
            selected = ranks[:e.worlds.powers][peers.fiscal_gp[era, :e.worlds.powers]]
            self.assertTrue(p["gp"][era, selected].all())
            self.assertEqual(len(np.unique(selected)), int(p["gp"][era].sum()))

    def test_observed_country_research_follows_monthly_country_record(self):
        peers = self.economy(n=4, replay=True).worlds.peers
        history = engine.history()
        tags = np.tile(engine.fiscal.power_tags(), peers.n // len(engine.fiscal.power_tags()))
        rows = [list(history["tags"]).index(tag) for tag in tags]
        for month in (0, 17, 120):
            peers.m = month
            for bit, tech in enumerate(engine.g.LOG_TECHS):
                expected = (history["techs"][rows, month] >> bit) & 1
                np.testing.assert_array_equal(peers.has(tech), expected)

    def test_a_calm_good_keeps_its_label_inside_the_buffer(self):
        e = self.economy()
        h = np.full_like(e.h, engine.g.RISING_HYPE)
        e.word[:] = engine.levers.CALM_WORD
        self.assertEqual(e.goods_words(h)[0, 0], engine.levers.CALM_WORD)
        e.word[:] = 0
        self.assertEqual(e.goods_words(h)[0, 0], engine.levers.CALM_WORD + 1)

    def test_encouragement_lifts_when_a_boom_can_bust(self):
        e = self.economy("passive")
        e.peak[0, 0] = max(p for _, p, *_ in engine.g.UNWINDS) * 2
        e.lever[0, 0] = 1
        e.step()
        self.assertEqual(e.lever[0, 0], 0)

    def test_goods_order_belongs_only_to_the_player(self):
        cfg = engine.defaults()
        cfg["inputs"].update(fiscal_profiles=0, goods=[24, 24], ai_authority=[50, 50])
        cfg["player_lever_orders"] = ["1836-01-28 grain encourage"]
        for bot in ("ai", "ai_prudent", "ai_steady", "ai_balanced", "ai_bold", "ai_speculator"):
            with self.subTest(bot=bot):
                ai = engine.Economies(engine.current(), cfg, bot, 1, 7)
                self.assertFalse(ai.player_orders)
        owner = engine.Economies(engine.current(), cfg, "hold6t", 1, 7)
        owner.step()
        self.assertTrue(owner.player_orders)
        self.assertFalse(owner.worlds.peers.player_orders)
        peer = engine.Economies(engine.current(), cfg, "hold6t", 1, 7, peer=True)
        self.assertFalse(peer.player_orders)

    def test_player_goods_orders_observe_grace_and_restart_the_three_pulse_wait(self):
        cfg = engine.defaults()
        cfg["inputs"].update(fiscal_profiles=0, goods=[24, 24], ai_authority=[50, 50], boom_rate=[0, 0])
        e = engine.Economies(engine.current(), cfg, "passive", 1, 7)
        good = engine.g.GOODS[e.goods_ids[0, 0]]
        cfg["player_lever_orders"] = [f"{day} {good} encourage" for day in (
            "1836-01-28", "1836-02-03", "1836-02-05", "1836-03-02", "1836-04-02", "1836-05-02", "1836-05-09")]
        e = engine.Economies(engine.current(), cfg, "passive", 1, 7)
        for expected, wait in [(1, 3), (0, 3), (0, 2), (0, 1), (1, 3)]:
            e.step()
            self.assertEqual((e.lever[0, 0], e.lever_wait[0, 0]), (expected, wait))

    def test_batch_matches_individual_candidate_worlds(self):
        cfg = engine.defaults()
        cfg["inputs"]["years"] = 2
        values = [{"LEV_SAFE": 2}, {"LEV_SAFE": 4}]
        for seed in (7, 23):
            self.check_candidate_batch(cfg, values, seed)

    def check_candidate_batch(self, cfg, values, seed):
        packed = engine.batch(([0, 1], "ai", values, cfg, 4, seed))
        for i, candidate in enumerate(values):
            single = engine.job((i, "ai", candidate, cfg, 4, seed))
            for expected, actual in zip(single[2:], packed[i][2:]):
                self.assertEqual(expected.keys(), actual.keys())
                for metric in expected:
                    np.testing.assert_equal(actual[metric], expected[metric], err_msg=metric)
