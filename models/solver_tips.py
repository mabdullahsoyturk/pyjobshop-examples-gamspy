"""Six tasks on two machines, first feasible and optimal schedule (solver_tips.ipynb).

The notebook stops CP-SAT after its first solution. The CPLEX counterpart is the option `intsollim`.
"""

from _machine_scheduling import minimize_makespan

DURATION = {"machine0": 1, "machine1": 3}


def solve():
    durations = {(f"task{k}", machine): time for k in range(6) for machine, time in DURATION.items()}
    first = minimize_makespan(durations, first_solution=True)
    result = minimize_makespan(durations)
    assert first["objective"] >= result["objective"] - 1e-6
    return {**result, "first_solution": first["objective"]}


if __name__ == "__main__":
    print(solve())
