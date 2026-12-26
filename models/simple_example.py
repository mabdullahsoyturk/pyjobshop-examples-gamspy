"""Four jobs with two tasks each on two identical machines (simple_example.ipynb)."""

from _machine_scheduling import minimize_makespan


def solve():
    durations = {
        (f"job{job}_task{task}", f"machine{machine}"): job + 1
        for job in range(4)
        for task in range(2)
        for machine in range(2)
    }
    return minimize_makespan(durations)


if __name__ == "__main__":
    print(solve())
