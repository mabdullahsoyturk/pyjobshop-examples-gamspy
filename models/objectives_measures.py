"""Values of all seven PyJobShop objectives for a given schedule of two jobs (objectives.ipynb).

The notebook tabulates the values without code. Here the start times are fixed and each measure is
minimized on its own, which gives its value for the schedule.
"""

from _single_machine import MEASURES, schedule

JOBS = {
    "job1": {"duration": 2, "weight": 3, "release_date": 1, "due_date": 3},
    "job2": {"duration": 2, "weight": 1, "release_date": 0, "due_date": 4},
}
STARTS = {"job1": 2, "job2": 0}


def solve():
    return {measure: schedule(JOBS, {measure: 1}, starts=STARTS)["objective"] for measure in MEASURES}


if __name__ == "__main__":
    print(solve())
