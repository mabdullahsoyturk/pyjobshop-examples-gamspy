"""Flexible job shop with three jobs of three tasks on three machines (flexible_job_shop.ipynb)."""

from _machine_scheduling import minimize_makespan

TIMES = [  # job, task, processing time on every machine
    [[3, 1, 5], [2, 4, 6], [2, 3, 1]],
    [[2, 3, 4], [1, 5, 4], [2, 1, 4]],
    [[2, 1, 4], [2, 3, 4], [3, 1, 5]],
]


def solve():
    durations = {
        (f"({j},{k})", f"machine{m}"): time
        for j, job in enumerate(TIMES)
        for k, task in enumerate(job)
        for m, time in enumerate(task)
    }
    precedences = [(f"({j},{k})", f"({j},{k + 1})") for j, job in enumerate(TIMES) for k in range(len(job) - 1)]
    return minimize_makespan(durations, precedences)


if __name__ == "__main__":
    print(solve())
