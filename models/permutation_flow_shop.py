"""Permutation flow shop with ten jobs on five machines (permutation_flow_shop.ipynb)."""

from _permutation_flow_shop import minimize_makespan


def solve():
    return minimize_makespan("classic")


if __name__ == "__main__":
    print(solve())
