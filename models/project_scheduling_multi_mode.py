"""Multi-mode project scheduling with nonrenewable resources (resource_constrained_project_scheduling.ipynb).

PSPLIB instance r54_9: 18 tasks with up to three modes, five renewable and two nonrenewable resources.
"""

from _project_scheduling import minimize_makespan
from _psplib import read_project

HORIZON = 60


def solve():
    objective, schedule = minimize_makespan(read_project("r54_9.mm"), HORIZON)
    return {"objective": objective, "mode_and_start": schedule}


if __name__ == "__main__":
    print(solve())
