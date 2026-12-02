"""The best-policy check: is running leverage high the best way to play, or only better than our hand-written styles?

py -3 -B tools/tuner/best_policy.py out.json [values.json] [--n 500] [--seed 31]

Every threshold policy on a grid (engine.Economies.plan): the leverage it lets run to (cap), where it comes back to, and how
close to the Panic Threshold it turns Tight. Each rescues every panic and buys up large Bad Debts, as the styles do. The
check passes when the best policy of all runs to 10 months or more. ponytail: one technique's grid, not every strategy."""
import json
import multiprocessing as mp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPS = (4, 5, 6, 7, 8, 9, 10, 11, 11.8)
MARGINS = (6, 10, 14)  # confidence over the Panic Threshold at which it turns Tight; back at 4 more, Loose from 3 more


def grid():
    out = []
    for cap in CAPS:
        for lo in sorted({cap - 1, 4} if cap > 5 else {cap - 1}):
            for m in MARGINS:
                out.append({"cap": cap, "back_to": lo, "margin": m,
                            "bot": dict(plan=dict(hi=cap, lo=lo, m_in=m, m_out=m + 4, loose_lev=cap - 0.5, loose_m=m + 3),
                                        rescue=1, bailout=1, bailout_from=10, mania=(1, 0, 0), afford=False)})
    return out


def one(a):
    import engine
    i, pol, values, n, seed = a
    engine.BOTS[f"grid{i}"] = pol["bot"]
    s = engine.job((0, f"grid{i}", values, engine.defaults(), n, seed))[2]
    return i, {"growth": s["growth_core"]["mean"], "p10": s["growth_core"]["p10"], "panics": s["panics_per_century"]["mean"]}


def check(values=None, n=500, seed=31, procs=13):
    pols = grid()
    with mp.get_context("spawn").Pool(procs) as p:
        got = dict(p.imap_unordered(one, [(i, pol, values or {}, n, seed) for i, pol in enumerate(pols)]))
    rows = [{k: v for k, v in pol.items() if k != "bot"} | got[i] for i, pol in enumerate(pols)]
    best = {}
    for r in rows:
        if r["cap"] not in best or r["growth"] > best[r["cap"]]["growth"]:
            best[r["cap"]] = r
    top = max(rows, key=lambda r: r["growth"])
    low = max((r for r in rows if r["cap"] <= 6), key=lambda r: r["growth"])
    high = max((r for r in rows if r["cap"] >= 10), key=lambda r: r["growth"])
    return {"n": n, "seed": seed, "rows": rows, "by_cap": [best[c] for c in CAPS], "best": top, "passes": top["cap"] >= 10,
            "high_over_low": high["growth"] - low["growth"]}


if __name__ == "__main__":
    sys.path[:0] = [str(HERE.parent), str(HERE)]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    r = check(json.loads(Path(args[1]).read_text()) if len(args) > 1 else None, opt("--n", 500), opt("--seed", 31))
    Path(args[0]).write_text(json.dumps(r, indent=1), encoding="utf-8")
    for b in r["by_cap"]:
        print(f"cap {b['cap']:>4}: best growth {b['growth']:.3f} (back to {b['back_to']}, Tight within {b['margin']}), {b['panics']:.1f} panics a century")
    print(f"best of all: cap {r['best']['cap']}. {'Passes' if r['passes'] else 'Fails'}: best at 10+ less best at 6 or under {r['high_over_low']:+.3f}")
