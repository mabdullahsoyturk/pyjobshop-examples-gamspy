"""Two tasks on a machine with a break that no task may overlap (breaks.ipynb)."""

import gamspy as gp

DURATION, BREAK_START, BREAK_END = 3, 4, 5
HORIZON = 2 * DURATION + BREAK_END


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["task0", "task1"], description="tasks")
    j = gp.Alias(m, "j", alias_with=i)
    pair = gp.Set(m, "pair", domain=[i, i])
    pair[i, j] = gp.Ord(i) < gp.Ord(j)

    start = gp.Variable(m, "start", type="positive", domain=i)
    before = gp.Variable(m, "before", type="binary", domain=[i, i])
    before_break = gp.Variable(m, "before_break", type="binary", domain=i)
    makespan = gp.Variable(m, "makespan", type="positive")
    i_first = gp.Equation(m, "i_first", domain=[i, j])
    i_first[pair[i, j]] = start[j] >= start[i] + DURATION - HORIZON * (1 - before[i, j])
    j_first = gp.Equation(m, "j_first", domain=[i, j])
    j_first[pair[i, j]] = start[i] >= start[j] + DURATION - HORIZON * before[i, j]
    ends_before = gp.Equation(m, "ends_before", domain=i)
    ends_before[i] = start[i] + DURATION <= BREAK_START + HORIZON * (1 - before_break[i])
    starts_after = gp.Equation(m, "starts_after", domain=i)
    starts_after[i] = start[i] >= BREAK_END * (1 - before_break[i])
    finish = gp.Equation(m, "finish", domain=i)
    finish[i] = makespan >= start[i] + DURATION

    model = gp.Model(m, "breaks", equations=m.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "start": start.toDict()}


if __name__ == "__main__":
    print(solve())
