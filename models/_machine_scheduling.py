"""Disjunctive MIP for the makespan on machines that process one task at a time.

Replaces the optional intervals and no-overlap constraints of the CP model: a binary variable assigns
each task to an eligible machine, another one orders each pair of tasks, and big-M constraints keep two
tasks on the same machine apart, including setup times.
"""

import gamspy as gp


def minimize_makespan(durations, precedences=(), setups=None, first_solution=False):
    """Solve for durations {(task, machine): time}, precedences [(task, task)] and setup times {machine: time}.

    With `first_solution`, CPLEX stops at the first feasible schedule.
    """
    tasks = list(dict.fromkeys(task for task, _ in durations))
    machines = list(dict.fromkeys(machine for _, machine in durations))
    setups = setups or {}
    big_m = sum(max(d for (i, _), d in durations.items() if i == task) for task in tasks)
    big_m += len(tasks) * max(setups.values(), default=0)

    c = gp.Container()
    i = gp.Set(c, "i", records=tasks, description="tasks")
    j = gp.Alias(c, "j", alias_with=i)
    m = gp.Set(c, "m", records=machines, description="machines")
    eligible = gp.Set(c, "eligible", domain=[i, m], records=list(durations))
    precedes = gp.Set(c, "precedes", domain=[i, i], records=list(precedences))
    pair = gp.Set(c, "pair", domain=[i, j, m], description="pairs of tasks that may share a machine")
    pair[i, j, m] = (gp.Ord(i) < gp.Ord(j)) & eligible[i, m] & eligible[j, m]
    duration = gp.Parameter(c, "duration", domain=[i, m], records=[(*key, d) for key, d in durations.items()])
    setup = gp.Parameter(c, "setup", domain=m, records=list(setups.items()), description="between two tasks")

    assign = gp.Variable(c, "assign", type="binary", domain=[i, m])
    before = gp.Variable(c, "before", type="binary", domain=[i, j], description="i is processed before j")
    start = gp.Variable(c, "start", type="positive", domain=i)
    makespan = gp.Variable(c, "makespan", type="positive")
    end = start[i] + gp.Sum(eligible[i, m], duration[i, m] * assign[i, m])
    end_j = start[j] + gp.Sum(eligible[j, m], duration[j, m] * assign[j, m])

    one_machine = gp.Equation(c, "one_machine", domain=i)
    one_machine[i] = gp.Sum(eligible[i, m], assign[i, m]) == 1
    finish = gp.Equation(c, "finish", domain=i)
    finish[i] = makespan >= end
    i_first = gp.Equation(c, "i_first", domain=[i, j, m])
    i_first[pair[i, j, m]] = start[j] >= end + setup[m] - big_m * (3 - before[i, j] - assign[i, m] - assign[j, m])
    j_first = gp.Equation(c, "j_first", domain=[i, j, m])
    j_first[pair[i, j, m]] = start[i] >= end_j + setup[m] - big_m * (2 + before[i, j] - assign[i, m] - assign[j, m])
    workload = gp.Equation(c, "workload", domain=m, description="valid inequality, strengthens the relaxation")
    workload[m] = makespan >= gp.Sum(eligible[i, m], (duration[i, m] + setup[m]) * assign[i, m]) - setup[m]
    equations = [one_machine, finish, i_first, j_first, workload]
    if precedences:
        precedence = gp.Equation(c, "precedence", domain=[i, j])
        precedence[precedes[i, j]] = start[j] >= end
        equations.append(precedence)

    model = gp.Model(c, "scheduling", equations=equations, problem="MIP", sense="min", objective=makespan + 0)
    if first_solution:
        model.solve(solver="CPLEX", solver_options={"intsollim": 1})
        assert model.status in (gp.ModelStatus.Integer, gp.ModelStatus.OptimalGlobal)
    else:
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
    starts = start.toDict()
    schedule = {
        task: {"machine": machine, "start": starts[task], "end": starts[task] + durations[task, machine]}
        for (task, machine), level in assign.toDict().items()
        if level > 0.5
    }
    return {"objective": model.objective_value, "schedule": schedule}
