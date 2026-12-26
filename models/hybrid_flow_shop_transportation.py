"""Hybrid flow shop in which only some machines are connected (hybrid_flow_shop.ipynb).

The mode dependencies of the notebook become routing constraints. M01 and M02 have the same connections,
so they stay a group of two identical machines.
"""

from _hybrid_flow_shop import minimize_makespan

GROUPS = {
    "M00": (0, ["M00"]),
    "M01_M02": (0, ["M01", "M02"]),
    "M10": (1, ["M10"]),
    "M11": (1, ["M11"]),
    "M20": (2, ["M20"]),
    "M21": (2, ["M21"]),
}
CONNECTIONS = [("M00", "M10"), ("M01_M02", "M11"), ("M10", "M20"), ("M11", "M21")]


def solve():
    return minimize_makespan(GROUPS, CONNECTIONS)


if __name__ == "__main__":
    print(solve())
