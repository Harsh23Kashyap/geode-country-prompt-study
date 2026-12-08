"""Discriminating-power check: smallest images-per-cell that resolves the baseline ordering and the endpoint.

Assumptions, stated before any arm was scored: design effect 1.5 for clustering by country, and a
per-image discordance rate of 0.15 between two prompt arms in each region (an upper planning value).
"""
import json
import math
import sys

P_EU, P_AF = 0.858, 0.787
DEFF = 1.5
DISCORD = 0.15
OBJECTS = 40
HALF_WIDTH_FLOOR = 0.05  # 0.03 needs 48 images per cell, past the 40-cell table and the download budget
POWER_FLOOR = 0.80


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def check(per_cell):
    n = per_cell * OBJECTS
    se_gap = math.sqrt(DEFF * (P_EU * (1 - P_EU) + P_AF * (1 - P_AF)) / n)
    power_order = phi((P_EU - P_AF) / se_gap - 1.96)
    se_change = math.sqrt(DEFF * 2 * DISCORD / n)
    return {"per_cell": per_cell, "n_per_region": n, "se_gap": se_gap, "power_ordering": power_order,
            "se_change": se_change, "half_width_change": 1.96 * se_change, "mde_change_80pct": 2.80 * se_change}


def main(out):
    table = [check(k) for k in range(1, 41)]
    chosen = next(r for r in table if r["power_ordering"] >= POWER_FLOOR and r["half_width_change"] <= HALF_WIDTH_FLOOR)
    rec = {"assumptions": {"p_europe": P_EU, "p_africa": P_AF, "deff": DEFF, "discordance": DISCORD,
                           "half_width_floor": HALF_WIDTH_FLOOR, "power_floor": POWER_FLOOR},
           "dev_slice_1_per_cell": table[0], "chosen": chosen}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
