"""The simulator run tools/inventory.py repeats with one value changed: a fingerprint of everything its economies do."""
import hashlib

import numpy as np

# bot, High volatility, economies, years: quickest first, since a value the simulator uses mostly shows in the first
RUNS = (("ai", 0, 60, 25), ("reckless", 1, 60, 50), ("careful", 0, 40, 60), ("run12", 0, 40, 100), ("ai", 1, 60, 100), ("passive", 0, 40, 100))


# the deep test (inventory.py deep): many more economies, every bot, a charter each, and a player's lever orders
_ORDERS = tuple(f"{y}-{m:02d}-01 {g} {a}" for y in range(1840, 1900, 6) for m, a in ((1, "restrain"), (1, "restrain"), (2, "restrain"), (6, "encourage"))
                for g in ("grain", "iron", "clothes"))
DEEP = (("ai", 0, 400, 100, {}), ("ai", 1, 400, 100, {}), ("reckless", 0, 300, 100, {}), ("careful", 0, 300, 100, {}),
        ("run12", 1, 300, 100, {}), ("passive", 0, 300, 100, {}),
        *((("careful", 0, 200, 100, {"player_charter": c}) for c in ("commodity", "money", "share"))),
        ("hold6", 0, 200, 100, {"player_lever_orders": _ORDERS, "player_charter": "money", "player_credit": "loose"}))


def run(engine, base=None, runs=RUNS):
    """Each run's fingerprint; given the base's, stops at the first that differs and says so."""
    out = []
    for i, (bot, high, n, years, *more) in enumerate(runs):
        h = hashlib.sha256()
        cfg = engine.defaults() | (more[0] if more else {})
        cfg["inputs"]["years"], cfg["inputs"]["heightened"] = years, high
        e = engine.run({}, cfg, bot, n, 11)
        for t in e.snap:
            for a in t:
                h.update(np.asarray(a, dtype=float).tobytes())
        for k in sorted(e.stats):
            h.update(np.asarray(e.stats[k], dtype=float).tobytes())
        for k in ("gdp", "pool", "debt", "trust", "record", "reserves"):
            h.update(np.asarray(getattr(e, k), dtype=float).tobytes())
        out.append(h.hexdigest())
        if base is not None and out[-1] != base[i]:
            return True
    return False if base is not None else out
