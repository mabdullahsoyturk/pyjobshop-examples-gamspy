"""Either tasks A and B or the single task C are processed (optional_tasks.ipynb)."""

from _optional_tasks import minimize_makespan


def solve():
    return minimize_makespan(
        {"A": 1, "B": 1, "C": 3},
        exactly_one=[(None, ["A", "C"])],
        all_or_none=[["A", "B"]],
        precedences=[("A", "B")],
    )


if __name__ == "__main__":
    print(solve())
