"""Six tasks on a fast machine with long setups and a slow one with short setups (sequence_dependent_setup_times.ipynb).

Setup times apply between consecutive tasks. Since they are equal for all pairs on a machine, it is
enough to require them between every ordered pair of tasks on the same machine.
"""

from _machine_scheduling import minimize_makespan

DURATION = {"machine0": 1, "machine1": 3}
SETUP = {"machine0": 5, "machine1": 1}


def solve():
    durations = {(f"task{k}", machine): time for k in range(6) for machine, time in DURATION.items()}
    return minimize_makespan(durations, setups=SETUP)


if __name__ == "__main__":
    print(solve())
