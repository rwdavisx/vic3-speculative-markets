"""1.4.0 gallery cards built from data, in make_gallery.py's style (1920x1080 JPEG into workshop/gallery):
  perf     seconds per game month: unmodded, 1.4.0 before the speed work, 1.4.0 as released (build_scratch/perf runs)
  targets  the design targets the simulator checks, met per system (build_scratch/progress runs.jsonl, "release confirm")
    py -3 -B workshop/make_release_cards.py [perf] [targets]"""
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_gallery as mg  # noqa: E402  (its CSS, card frame and Chrome call)
from game_path import GAME  # noqa: E402

OUT = Path(__file__).parent / "gallery"
FONTS = Path(GAME) / "fonts"
CSS = mg.CSS.replace(mg.FONTS, FONTS.as_uri())
GOLD, INK, MUTED, GREEN, RED = "#c9a35a", "#f3ead3", "#b9ad90", "#7fb069", "#c8574d"


def backdrop(n, tmp):
    """The game's own loading screen n as a PNG the card can use."""
    out = tmp / f"load_{n}.png"
    Image.open(Path(GAME) / "gfx" / "loadingscreens" / f"victoria3_load_{n}.dds").convert("RGB").save(out)
    return out


def perf_data():
    """Seconds per game month from 1836_03 (the game's gametimer), per arm, over the three timing rounds."""
    res = {}
    for s in ("perf140", "perf140b", "perf140c"):
        st = json.loads((ROOT / f"build_scratch/perf/runs/sweep_{s}/status.json").read_text())
        for g, v in st["games"].items():
            m = []
            for f in sorted(Path(v["user"], "logs").glob("gametimer_*.tsv")):
                for line in f.read_text().splitlines()[1:]:
                    p = line.split("\t")
                    if len(p) == 3 and p[1].strip() == "Month" and p[0][:7] >= "1836_03":
                        m.append(float(p[2]))
            if m:
                res.setdefault(g.split("_")[0], []).append(sum(m) / len(m))
    return {k: statistics.mean(v) for k, v in res.items()}


def perf_panel():
    d = perf_data()
    rows = [("Unmodded Victoria 3", d["vanilla"], MUTED, ""),
            ("1.4.0, no speed work", d["today"], RED, f"+{100 * (d['today'] / d['vanilla'] - 1):.0f}%"),
            ("1.4.0 as released", d["fast"], GOLD, f"+{100 * (d['fast'] / d['vanilla'] - 1):.0f}%")]
    top = max(v for _, v, _, _ in rows) * 1.12
    bars = "".join(f"""<div class="row"><div class="lab">{n}</div><div class="track"><div class="bar" style="width:{100 * v / top:.1f}%;background:{c}"></div></div>
<div class="num2">{v:.1f} s</div><div class="pct">{p}</div></div>""" for n, v, c, p in rows)
    saved = 100 * (1 - (d["fast"] - d["vanilla"]) / (d["today"] - d["vanilla"]))
    return f"""<div class="chart"><div class="ct">Seconds per game month</div>{bars}
<div class="note">The mod's extra time per month fell by about {saved:.0f}%.<br>Headless games, 1836 to 1837, average of three runs.</div></div>""", saved


def targets_data():
    rows = [json.loads(l) for l in (ROOT / "build_scratch/progress/runs.jsonl").read_text(encoding="utf-8").splitlines() if '"stream": "release confirm"' in l][-2:]
    groups = {}
    for r in rows:
        for t in r["targets"]:
            if t["weight"] > 0 and t["value"] is not None:
                g = groups.setdefault(t["group"], [0, 0])
                g[0] += t["in"]; g[1] += 1
    return groups, rows


NAMES = {"World": ("The market", "panics, manias and confidence over a century"), "Careful": ("Playing it safe", "little borrowing, little risk"),
         "Ladder": ("The risk ladder", "each step up pays more and risks more"), "Risk": ("Running hot", "what heavy leverage does to your market"),
         "Reckless": ("Reckless lending", "always Loose is punished, not ruinous"), "AI": ("AI temperaments", "each persona plays its part of the ladder"),
         "High volatility": ("High volatility rule", "a wilder market, same shape"), "Checks": ("Sanity checks", "")}


def targets_panel():
    groups, rows = targets_data()
    met, of = sum(g[0] for g in groups.values()), sum(g[1] for g in groups.values())
    order = [k for k in NAMES if k in groups] + [k for k in groups if k not in NAMES]
    bars = "".join(f"""<div class="row"><div class="lab">{NAMES.get(k, (k, ''))[0]}<small>{NAMES.get(k, ('', ''))[1]}</small></div>
<div class="track"><div class="bar" style="width:{100 * groups[k][0] / groups[k][1]:.1f}%;background:{GREEN if groups[k][0] == groups[k][1] else GOLD}"></div></div>
<div class="num2">{groups[k][0] // len(rows)} of {groups[k][1] // len(rows)}</div></div>""" for k in order)
    return f"""<div class="chart"><div class="ct">Design targets met</div>{bars}
<div class="note">{met // len(rows)} of {of // len(rows)} targets, checked over 1,000 simulated worlds on two seeds;<br>the simulator is matched to logged games of the mod.</div></div>""", met / of


CHART_CSS = f"""
.chart {{ position: absolute; left: 760px; top: 150px; width: 1060px; padding: 44px 50px 38px; background: rgba(16,18,20,.92);
         border: 1px solid {GOLD}; box-shadow: 0 24px 60px rgba(0,0,0,.75), 0 0 0 5px rgba(10,10,12,.6), 0 0 0 6px rgba(201,163,90,.4); }}
.ct {{ font: 46px Victorian, serif; color: #f6efdc; margin-bottom: 30px; }}
.row {{ display: flex; align-items: center; gap: 24px; margin-bottom: 22px; }}
.lab {{ flex: 0 0 330px; font: 700 27px/1.15 Garamond; color: #f0d28a; }}
.lab small {{ display: block; font: italic 400 19px Garamond; color: {MUTED}; margin-top: 3px; }}
.track {{ position: relative; flex: 1; height: 44px; background: #0d0e10; border: 1px solid rgba(201,163,90,.35); }}
.bar {{ height: 100%; }}
.val {{ position: absolute; right: 12px; top: 50%; transform: translateY(-50%); font: 700 24px Garamond; color: {INK}; text-shadow: 0 1px 4px #000; }}
.num2 {{ flex: 0 0 90px; font: 700 25px Garamond; color: {INK}; text-align: right; }}
.pct {{ flex: 0 0 70px; font: 700 26px Garamond; color: {INK}; text-align: right; }}
.note {{ margin-top: 26px; font: italic 400 21px/1.4 Garamond; color: {MUTED}; }}
"""


def render(name, bg, eyebrow, title, lead, panel, tmp):
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{CHART_CSS}</style></head><body>
<div class="bg" style="background-image:url('{backdrop(bg, tmp).as_uri()}')"></div><div class="shade"></div>
<div class="col"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><div class="rule"><i></i><b></b><i></i></div><div class="lead">{lead}</div></div>
{panel}<div class="mark">Speculative Markets &nbsp;·&nbsp; Victoria 3</div></body></html>"""
    hp = tmp / f"{name}.html"
    hp.write_text(html, encoding="utf-8")
    png = tmp / f"{name}.png"
    subprocess.run([mg.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1920,1080", "--allow-file-access-from-files", "--virtual-time-budget=3000",
                    f"--screenshot={png}", hp.as_uri()], check=True, capture_output=True)
    OUT.mkdir(exist_ok=True)
    Image.open(png).convert("RGB").save(OUT / f"{name}.jpg", quality=92)
    print("wrote", OUT / f"{name}.jpg")


def main():
    want = sys.argv[1:] or ["perf", "targets"]
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        if "perf" in want:
            panel, saved = perf_panel()
            render("v14_performance", 2, "Performance", "Lighter on<br>Your Game",
                   "1.4.0 cuts most of the mod's monthly cost. Smaller AI markets run lighter; your own country always runs the full market.", panel, tmp)
        if "targets" in want:
            panel, share = targets_panel()
            render("v14_targets", 4, "Balance", "Tuned to<br>Its Design",
                   "Every system is checked against design targets in a simulator matched to real games.", panel, tmp)


if __name__ == "__main__":
    main()
