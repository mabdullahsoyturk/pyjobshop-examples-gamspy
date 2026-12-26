"""Total weighted tardiness of two jobs, one of which is three times as important (objectives.ipynb)."""

from _single_machine import schedule

JOBS = {
    "job0": {"duration": 2, "weight": 3, "due_date": 2},
    "job1": {"duration": 1, "weight": 1, "due_date": 1},
}


def solve():
    return schedule(JOBS, {"total_tardiness": 1})


if __name__ == "__main__":
    print(solve())
