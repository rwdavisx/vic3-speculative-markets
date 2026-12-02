"""1.4.0 gallery cards from in-game shots (workshop/raw_1.4, 2560x1600 F11 captures, UI scale 1), in make_gallery.py's style.
    py -3 -B workshop/make_release_shots.py"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_gallery as mg  # noqa: E402
import make_release_cards as rc  # noqa: E402

CARDS = {
    "v14_credit_network": dict(
        bg=8, eyebrow="New in 1.4", title="The Credit<br>Network",
        lead="Borrow through calm years and the banks, contractors and railways around your credit build faster.",
        shots=[("banking", (40, 330, 760, 1130)), ("tt_network", (725, 405, 1395, 690), 0.95)],
        points=[("Construction from credit", "The net effect of your network and your debt service, and whether it is growing or fading.", 0, 0.57, 0.045),
                ("Resting point", "The gold mark shows where the network settles at your leverage. The red is what a panic would take.", 0, 0.46, 0.2),
                ("Debt service", "Borrow past what Normal credit lends and carrying the debt ties construction up again.", 0, 0.362, 0.285)]),
    "v14_temperament": dict(
        bg=6, eyebrow="New in 1.4", title="Financial<br>Temperaments",
        lead="Rulers, heirs and interest group leaders have an appetite for risk, from Prudent Financier to Speculator.",
        shots=[("trait", (70, 440, 1000, 1320))],
        points=[("Shaped by who they are", "Cautious, traditional characters lean prudent; ambitious, liberal and industrialist ones lean bold.", 0, 0.62, 0.68),
                ("Rulers set the course", "An AI government borrows the way its ruler likes. A new ruler can change it overnight.", 0, 0.4, 0.4)]),
}


def main():
    mg.CSS = rc.CSS
    shots = ROOT / "workshop/raw_1.4"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for c in CARDS.values():
            rc.backdrop(c["bg"], tmp)
        for name, c in CARDS.items():
            mg.card(name, dict(c, bg=f"load_{c['bg']}"), shots, tmp, tmp)


if __name__ == "__main__":
    main()
