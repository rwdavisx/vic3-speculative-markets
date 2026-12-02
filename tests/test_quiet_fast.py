"""QUIET_FAST (generate.py): a good's short path gives exactly what the full path gives, wherever its condition holds.

The full path's steps after a good's interest is set (peak, boom lift, boom start, severity, Encourage, the endings,
the supply mark, the interest word, the risk) are modelled here from generate's formulas in the game's fixed point
(five decimals), and swept over every combination of the inputs they read; wherever generate.quiet_test holds, the
short path (the peak's update and the word) must leave every output as the full path does. A second test checks that
the script's short path is that: the condition, the peak's update and the word block, and nothing else."""
import itertools
import sys
import unittest
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import generate as g  # noqa: E402

Q = Decimal("0.00001")


def fx(x):
    return Decimal(str(x)).quantize(Q, rounding=ROUND_HALF_EVEN)


def peak_next(peak, hype, restrain):
    v = fx(peak * fx(0.97) + fx(0.03)) if not restrain else fx(peak * fx(g.RESTRAIN_DEFLATE) + fx(1 - g.RESTRAIN_DEFLATE))
    return hype if hype > peak else v


def sev_next(peak, start, dev):
    s = 0
    for sev, at, *_ in g.UNWINDS:  # the highest tier the peak reaches
        if peak >= fx(at):
            s = sev
            break
    if start is not None and dev >= start:
        s = min(s, 1)
    elif start is not None and dev > fx(start - fx(g.LAND_DEEP)):
        s = min(s, 2)
    return s


def word(hype, old, lmv):
    """generate.word_block: the buffered interest word."""
    cuts = [g.CRASH_BELOW, g.COOLING_HYPE, g.RISING_HYPE, g.EAGER_HYPE, g.PEAK_FOR_CRASH]
    up = [c * (1 + g.WORD_BUFFER) if c >= 1 else c / (1 - g.WORD_BUFFER) for c in cuts]
    down = [c * (1 - g.WORD_BUFFER) if c >= 1 else c / (1 + g.WORD_BUFFER) for c in cuts]
    if lmv <= 0:
        return 0
    if old is not None and old > 0:
        for w, c in zip(range(6, 1, -1), reversed(up)):
            if old < w and hype >= fx(float(f"{c:.4g}")):
                return w
        for w, c in zip(range(1, 6), down):
            if old > w and hype < fx(float(f"{c:.4g}")):
                return w
        return old
    for w, c in zip(range(6, 1, -1), reversed(cuts)):
        if hype >= fx(float(f"{c:.4g}")):
            return w
    return 1


def full(st):
    st = dict(st)
    st["peak"] = peak_next(st["peak"], st["hype"], st["restrain"])
    if st["hype"] >= fx(g.HOT_HYPE):
        st["boom"] = 1
    if st["peak"] >= fx(g.RISING_HYPE) and st["start"] is None:
        st["start"] = st["slow"]
    elif st["peak"] < fx(g.RISING_HYPE) and st["start"] is not None:
        st["start"] = None
    st["sev"] = sev_next(st["peak"], st["start"], st["dev"])
    if st["encourage"] and st["sev"] >= 2:
        st["encourage"] = False
    for sev, _, below, *_ in g.UNWINDS:
        if st["sev"] == sev and st["hype"] < fx(below):
            st.update(ended=sev, glut=sev, peak=fx(1), exp=fx(st["exp"] * fx(0.5)), sev=0)
            break
    if st["sev"] >= 1 and st["sup"] is None:
        st["sup"] = "mark"
    elif st["sev"] == 0 and st["sup"] is not None:
        st["sup"] = None
    wold = st["word"] or 0
    st["word"] = word(st["hype"], st["word"], st["lmv"])
    if st["lmv"] > 0 and st["word"] >= 5 and 0 < wold < 5:
        st["toast"] = "ig boom"  # the interest groups' boom reaction (ig_stances), Eager and up
    if st["lmv"] > 0 and st["word"] == 6 and 0 < wold < 6:
        st["toast"] = "feverish"  # the player's feverish toast
    st["rraw"] = "risk" if st["sev"] > 0 else 0  # added to the month's sum of risks (spec_rsum): 0 or nothing alike
    st["risk"] = "risk" if st["sev"] > 0 else 0
    return st


def quiet(st):
    st = dict(st)
    st["peak"] = peak_next(st["peak"], st["hype"], st["restrain"])
    st["word"] = word(st["hype"], st["word"], st["lmv"])
    st["rraw"] = 0  # left unset: spec_rsum adds nothing, as it adds 0 for the full path's
    return st


def quiet_holds(st):
    line = fx(g.QUIET_LINE)
    return (st["sev"] is not None and st["sev"] == 0 and st["peak"] < line and st["hype"] < line and st["start"] is None
            and st["sup"] is None)


class QuietFast(unittest.TestCase):
    def test_short_path_matches_full_path(self):
        peaks = [fx(x) for x in (1, 1.00001, 1.0005, 1.3, 1.9, 1.99999, 2, 2.1, 2.99999, 3, 5.9, 6, 8)]
        hypes = [fx(x) for x in (0.05, 0.1, 0.16699, 0.167, 0.3, 0.49999, 0.5, 0.9, 1, 1.5, 1.92, 1.99999, 2, 2.08, 2.5, 2.7, 3, 6, 20)]
        n = quiet_n = 0
        for peak, hype, sev, start, sup, restrain, encourage, word_in, lmv, dev in itertools.product(
                peaks, hypes, (None, 0, 1, 2, 3), (None, fx(-0.2), fx(0.3)), (None, "mark"), (False, True), (False, True),
                (None, 0, 1, 3, 4, 5, 6), (fx(0), fx(10)), (fx(-0.5), fx(0.2))):
            st = dict(peak=peak, hype=hype, sev=sev if sev is not None else 0, start=start, sup=sup, restrain=restrain,
                      encourage=encourage, word=word_in, lmv=lmv, dev=dev, slow=fx(0.1), exp=fx(0.4), boom=0, ended=0, glut=0,
                      rraw=0, risk=0, toast=None)
            n += 1
            if not quiet_holds(dict(st, sev=sev)):
                continue
            quiet_n += 1
            # the risk this month starts from last month's risk_refresh: the same peak, under every tier, so 0
            self.assertEqual(sev_next(peak, start, dev), 0)
            self.assertEqual(full(st), quiet(st), st)
        self.assertGreater(quiet_n, 5000)  # the condition holds over a real part of the inputs

    def test_word_model_is_the_scripts(self):
        """The model's word cuts are word_block's (both paths run that block; the model needs it for the toasts)."""
        import re
        cuts = [g.CRASH_BELOW, g.COOLING_HYPE, g.RISING_HYPE, g.EAGER_HYPE, g.PEAK_FOR_CRASH]
        found = {float(x) for x in re.findall(r"spec_hype_\w+ [<>]=? ([\d.]+)", g.word_block("grain", cuts))}
        up = [c * (1 + g.WORD_BUFFER) if c >= 1 else c / (1 - g.WORD_BUFFER) for c in cuts]
        down = [c * (1 - g.WORD_BUFFER) if c >= 1 else c / (1 + g.WORD_BUFFER) for c in cuts]
        self.assertEqual(found, {float(f"{c:.4g}") for c in cuts + up + down})

    def test_script_short_path_is_peak_and_word(self):
        good = g.GOODS[0]
        g.QUIET_FAST = True
        try:
            text = g.monthly(False)
        finally:
            g.QUIET_FAST = bool(g.tuning.get("QUIET_FAST", 0))
        start = text.index(f"limit = {{ {g.quiet_test(good)} }}")
        depth, i = 1, text.index("\n", start) + 1  # the branch's body: to the brace closing its if
        end = i
        while depth:
            depth += {"{": 1, "}": -1}.get(text[end], 0)
            end += 1
        body = [l.strip() for l in text[i:end - 1].splitlines() if l.strip()]
        cuts = [g.CRASH_BELOW, g.COOLING_HYPE, g.RISING_HYPE, g.EAGER_HYPE, g.PEAK_FOR_CRASH]
        want = [f"set_variable = {{ name = spec_peak_{good} value = spec_peak_next_{good} }}"]
        want += [l.strip() for l in g.word_block(good, cuts).splitlines() if l.strip()]
        self.assertEqual(body, want)
        self.assertTrue(text[end:].lstrip().startswith("else = {"))  # the full path, else
        self.assertEqual(text.count("{"), text.count("}"))
        self.assertEqual(g.QUIET_LINE, min(g.RISING_HYPE, g.HOT_HYPE, *(p for _, p, *_ in g.UNWINDS)))


if __name__ == "__main__":
    unittest.main()
