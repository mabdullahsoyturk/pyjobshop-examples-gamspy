"""Makespan, total tardiness and a weighted sum of both for two jobs with a setup time (objectives.ipynb)."""

from _single_machine import schedule

JOBS = {"job0": {"duration": 1, "due_date": 12}, "job1": {"duration": 1, "due_date": 1}}
SETUPS = {("job1", "job0"): 10}


def solve():
    return {
        "makespan": schedule(JOBS, {"makespan": 1}, SETUPS),
        "total_tardiness": schedule(JOBS, {"total_tardiness": 1}, SETUPS),
        "weighted_sum": schedule(JOBS, {"makespan": 1, "total_tardiness": 2}, SETUPS),
    }


if __name__ == "__main__":
    print(solve())
