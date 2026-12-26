"""Makespan on one machine with optional tasks and selection constraints, as a MIP with big-M terms."""

import gamspy as gp


def minimize_makespan(durations, required=(), exactly_one=(), all_or_none=(), precedences=()):
    """Select and schedule tasks.

    `exactly_one` lists (condition, group): if the condition task is selected (or is None), exactly one task of
    the group is selected. Precedences hold if both tasks are selected.
    """
    horizon = sum(durations.values())
    c = gp.Container()
    i = gp.Set(c, "i", records=list(durations), description="tasks")
    j = gp.Alias(c, "j", alias_with=i)
    g = gp.Set(c, "g", records=[f"group{n}" for n in range(len(exactly_one))], description="selection groups")
    member = gp.Set(
        c,
        "member",
        domain=[g, i],
        records=[(f"group{n}", task) for n, (_, ts) in enumerate(exactly_one) for task in ts],
    )
    condition = gp.Set(
        c, "condition", domain=[g, i], records=[(f"group{n}", task) for n, (task, _) in enumerate(exactly_one) if task]
    )
    together = gp.Set(
        c, "together", domain=[i, i], records=[(a, b) for tasks in all_or_none for a, b in zip(tasks, tasks[1:])]
    )
    precedes = gp.Set(c, "precedes", domain=[i, i], records=list(precedences))
    pair = gp.Set(c, "pair", domain=[i, i])
    pair[i, j] = gp.Ord(i) < gp.Ord(j)
    duration = gp.Parameter(c, "duration", domain=i, records=list(durations.items()))

    selected = gp.Variable(c, "selected", type="binary", domain=i)
    for task in required:
        selected.fx[task] = 1
    start = gp.Variable(c, "start", type="positive", domain=i)
    start.up[i] = horizon - duration[i]
    before = gp.Variable(c, "before", type="binary", domain=[i, i])
    makespan = gp.Variable(c, "makespan", type="positive")

    active = gp.Sum(condition[g, i], selected[i]) + gp.Number(1).where[~gp.Sum(condition[g, i], 1)]
    chosen = gp.Sum(member[g, i], selected[i])
    at_least_one = gp.Equation(c, "at_least_one", domain=g)
    at_least_one[g] = chosen >= active
    at_most_one = gp.Equation(c, "at_most_one", domain=g)
    at_most_one[g] = chosen <= 1 + (gp.Sum(member[g, i], 1) - 1) * (1 - active)
    same = gp.Equation(c, "same", domain=[i, j])
    same[together[i, j]] = selected[i] == selected[j]
    precedence = gp.Equation(c, "precedence", domain=[i, j])
    precedence[precedes[i, j]] = start[j] >= start[i] + duration[i] - horizon * (2 - selected[i] - selected[j])
    i_first = gp.Equation(c, "i_first", domain=[i, j])
    i_first[pair[i, j]] = start[j] >= start[i] + duration[i] - horizon * (3 - before[i, j] - selected[i] - selected[j])
    j_first = gp.Equation(c, "j_first", domain=[i, j])
    j_first[pair[i, j]] = start[i] >= start[j] + duration[j] - horizon * (2 + before[i, j] - selected[i] - selected[j])
    finish = gp.Equation(c, "finish", domain=i)
    finish[i] = makespan >= start[i] + duration[i] - horizon * (1 - selected[i])

    equations = [at_least_one, at_most_one, precedence, i_first, j_first, finish] + ([same] if all_or_none else [])
    model = gp.Model(c, "optional", equations=equations, problem="MIP", sense="min", objective=makespan + 0)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    chosen, starts = selected.toDict(), start.toDict()
    return {
        "objective": model.objective_value,
        "start": {task: starts[task] for task in durations if chosen[task] > 0.5},
    }
