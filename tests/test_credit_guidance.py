"""Exercise the player-facing Finance advice embedded in generated localization."""
import os
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import generate
import i18n
import market_tab as mt


def localization():
    if "SPEC_MOD_OUT" in os.environ:
        path = Path(os.environ["SPEC_MOD_OUT"]) / "localization/english/spec_markets_l_english.yml"
        data = path.read_text(encoding="utf-8-sig")
    else:
        constants = {k: v for k, v in vars(generate).items()
                     if k.isupper() and isinstance(v, (int, float, dict))}
        constants.update(CATEGORY=generate.categories(), UNWINDS=generate.UNWINDS)
        data = mt.loc(constants)
    return dict(m.groups() for line in data.splitlines() if (m := i18n.ENTRY.match(line)))


def selected(expression, state):
    state = dict(state)
    raw = state.get("spec_stance", 0)
    state.setdefault("spec_stance_value", raw if "spec_rate_levels" in state else 3 * raw)
    scope = r"(?:GetMetaPlayer\.GetPlayedOrObservedCountry|Country)\.MakeScope"
    expression = re.sub(scope + r"\.ScriptValue\('([^']+)'\)", lambda m: str(state[m[1]]), expression)
    expression = re.sub(scope + r"\.Var\('([^']+)'\)\.IsSet", lambda m: str(m[1] in state), expression)
    expression = re.sub(scope + r"\.Var\('([^']+)'\)\.GetValueWithDefault\('\(CFixedPoint\)([^']+)'\)",
                        lambda m: str(state.get(m[1], float(m[2]))), expression)
    expression = re.sub(r"GetScriptedGui\('spec_sgui_(\w+)'\)\.IsValid\(GuiScope.SetRoot\(" + scope + r"\).End\)",
                        lambda m: str(bool(state.get(m[1]))), expression)
    expression = re.sub(r"'\(CFixedPoint\)([^']+)'", r"\1", expression)
    functions = dict(SelectLocalization=lambda c, a, b: a if c else b, And=lambda *v: all(v),
                     And3=lambda *v: all(v), Not=lambda x: not x, Or=lambda *v: any(v),
                     LessThan_CFixedPoint=lambda a, b: a < b, GreaterThan_CFixedPoint=lambda a, b: a > b,
                     GreaterThanOrEqualTo_CFixedPoint=lambda a, b: a >= b, EqualTo_CFixedPoint=lambda a, b: a == b)
    return eval(expression[1:-1], {"__builtins__": {}}, functions)


class CreditGuidance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = localization()

    def check_state(self, expected, **changes):
        state = dict(spec_after_risks=60, spec_panic_at=50, spec_burst_now=0, spec_has_central_banking=1,
                     spec_lev=4, spec_stance=1, spec_rate_levels=True)
        state.update(changes)
        for suffix in ("", "_TT"):
            with self.subTest(state=state, suffix=suffix):
                key = selected(self.loc["SPEC_NEEDS" + suffix], state)
                self.assertEqual(key, "SPEC_NEEDS_" + expected + suffix)
                self.assertTrue(self.loc[key].strip())

    def test_four_months_at_all_three_cheap_rates(self):
        for stance in (1, 2, 3):
            self.check_state("CHEAP", spec_stance=stance)
        self.check_state("CHEAP", spec_lev=8)
        self.check_state("NOTHING", spec_lev=3.999)
        self.check_state("NOTHING", spec_has_central_banking=0)
        for stance in (0, -1, -2, -3):
            self.check_state("NOTHING", spec_stance=stance)

    def test_urgent_rows_win(self):
        for key, state in (("RESCUE", dict(rescue=True, spec_panic=3)),
                           ("PANIC", dict(spec_panic=3)), ("BAILOUT", dict(bailout=True)),
                           ("CLOSE", dict(spec_after_risks=49)), ("BUBBLE", dict(spec_burst_now=10)),
                           ("LEVERAGE", dict(spec_lev=8.001))):
            self.check_state(key, **state)

    def test_banking_identifies_the_selected_level_in_old_and_new_saves(self):
        expression = self.loc["SPEC_POLICY_TT"].split("]", 1)[0] + "]"
        for raw, converted, rate in ((-1, False, "TIGHT"), (1, False, "LOOSE"),
                                     (-1, True, "DEAR"), (1, True, "EASY")):
            state = {"spec_stance": raw}
            if converted:
                state["spec_rate_levels"] = True
            with self.subTest(raw=raw, converted=converted):
                self.assertEqual(selected(expression, state), f"SPEC_STANCE_{rate}_TT")
                for candidate in ("TIGHT", "STEEP", "DEAR", "NORMAL", "EASY", "CHEAP", "LOOSE"):
                    tooltip = self.loc[f"SPEC_STANCE_{candidate}_TT"]
                    marker = re.search(r"\[SelectLocalization\([^\]]*'SPEC_STANCE_CURRENT_MARK'[^\]]*\]", tooltip)[0]
                    self.assertEqual(selected(marker, state) == "SPEC_STANCE_CURRENT_MARK", candidate == rate)

    def test_rate_buttons_warn_unconditionally_on_cheap_side(self):
        for rate in ("loose", "cheap", "easy", "normal", "dear", "steep", "tight"):
            with self.subTest(rate=rate):
                tip = self.loc[f"SPEC_STANCE_{rate.upper()}_TT"]
                self.assertEqual("$SPEC_RATE_DEBT$" in tip, rate in ("loose", "cheap", "easy"))
        risk = self.loc["SPEC_RATE_DEBT"].lower()
        self.assertRegex(risk, "debt|borrow|leverage")
        self.assertIn("panic", risk)


if __name__ == "__main__":
    unittest.main()
