"""No-wait permutation flow shop, jobs never wait between machines (permutation_flow_shop.ipynb)."""

from _permutation_flow_shop import minimize_makespan


def solve():
    return minimize_makespan("no_wait")


if __name__ == "__main__":
    print(solve())
