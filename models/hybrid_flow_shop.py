"""Hybrid flow shop, eight jobs in three stages with 3, 2 and 2 parallel machines (hybrid_flow_shop.ipynb).

The random processing times were drawn with the upstream seed and are stored in data/hybrid_flow_shop.json.
"""

from _hybrid_flow_shop import minimize_makespan

GROUPS = {"M0": (0, ["M00", "M01", "M02"]), "M1": (1, ["M10", "M11"]), "M2": (2, ["M20", "M21"])}


def solve():
    return minimize_makespan(GROUPS, connections=[("M0", "M1"), ("M1", "M2")])


if __name__ == "__main__":
    print(solve())
