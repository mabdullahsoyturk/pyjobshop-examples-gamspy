"""Resource-constrained project scheduling (resource_constrained_project_scheduling.ipynb).

The notebook runs CP-SAT for 5 seconds on the 92-task PSPLIB instance j9041_6, which is not enough to
prove optimality. Here, and in the reference run, only the first 26 tasks are kept; with 30 tasks the
MIP was not solved to optimality within 100 seconds.
"""

from _project_scheduling import minimize_makespan
from _psplib import read_project

TASKS, HORIZON = 26, 48


def solve():
    objective, schedule = minimize_makespan(read_project("j9041_6.sm", tasks=TASKS), HORIZON)
    return {"objective": objective, "start": {task: start for task, (_, start) in schedule.items()}}


if __name__ == "__main__":
    print(solve())
