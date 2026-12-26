"""Blocking permutation flow shop, waiting jobs occupy their machine (permutation_flow_shop.ipynb)."""

from _permutation_flow_shop import minimize_makespan


def solve():
    return minimize_makespan("blocking")


if __name__ == "__main__":
    print(solve())
