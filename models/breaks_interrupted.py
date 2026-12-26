"""Two tasks on a machine whose break may interrupt a task (breaks.ipynb).

A task lies before the break, after it, or is interrupted and then takes longer by the length of the break.
Start times are integer, as in the CP model.
"""

import gamspy as gp

DURATION, BREAK_START, BREAK_END = 3, 4, 5
HORIZON = 2 * DURATION + BREAK_END


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["task0", "task1"], description="tasks")
    j = gp.Alias(m, "j", alias_with=i)
    c = gp.Set(m, "c", records=["before", "interrupted", "after"], description="position relative to the break")
    pair = gp.Set(m, "pair", domain=[i, i])
    pair[i, j] = gp.Ord(i) < gp.Ord(j)
    earliest = gp.Parameter(
        m,
        "earliest",
        domain=c,
        records=[("before", 0), ("interrupted", BREAK_START - DURATION + 1), ("after", BREAK_END)],
    )
    latest = gp.Parameter(
        m,
        "latest",
        domain=c,
        records=[("before", BREAK_START - DURATION), ("interrupted", BREAK_START - 1), ("after", HORIZON)],
    )

    start = gp.Variable(m, "start", type="integer", domain=i)
    case = gp.Variable(m, "case", type="binary", domain=[i, c])
    before = gp.Variable(m, "before", type="binary", domain=[i, i])
    end = gp.Variable(m, "end", type="positive", domain=i)
    makespan = gp.Variable(m, "makespan", type="positive")
    one_case = gp.Equation(m, "one_case", domain=i)
    one_case[i] = gp.Sum(c, case[i, c]) == 1
    window_start = gp.Equation(m, "window_start", domain=i)
    window_start[i] = start[i] >= gp.Sum(c, earliest[c] * case[i, c])
    window_end = gp.Equation(m, "window_end", domain=i)
    window_end[i] = start[i] <= gp.Sum(c, latest[c] * case[i, c])
    length = gp.Equation(m, "length", domain=i)
    length[i] = end[i] == start[i] + DURATION + (BREAK_END - BREAK_START) * case[i, "interrupted"]
    i_first = gp.Equation(m, "i_first", domain=[i, j])
    i_first[pair[i, j]] = start[j] >= end[i] - 2 * HORIZON * (1 - before[i, j])
    j_first = gp.Equation(m, "j_first", domain=[i, j])
    j_first[pair[i, j]] = start[i] >= end[j] - 2 * HORIZON * before[i, j]
    finish = gp.Equation(m, "finish", domain=i)
    finish[i] = makespan >= end[i]

    model = gp.Model(m, "breaks", equations=m.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "start": start.toDict(), "end": end.toDict()}


if __name__ == "__main__":
    print(solve())
