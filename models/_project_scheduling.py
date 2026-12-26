"""Time-indexed MIP for (multi-mode) resource-constrained project scheduling.

x[j,m,t] = 1 if task j starts in mode m at time t. Start times are limited to the windows given by the
critical path and the horizon, and precedence is stated in the disaggregated form, which has a tight
LP relaxation (Christofides, Alvarez-Valdes and Tamarit, 1987).
"""

import gamspy as gp
import pandas as pd


def time_windows(project, horizon):
    """Earliest and latest start of every task, from the precedences and the shortest durations."""
    shortest = {}
    for j, _, duration, _ in project.modes:
        shortest[j] = min(duration, shortest.get(j, duration))
    earliest = dict.fromkeys(shortest, 0)
    latest = {j: horizon - d for j, d in shortest.items()}
    for a, b in sorted(project.arcs):  # tasks are numbered in topological order
        earliest[b] = max(earliest[b], earliest[a] + shortest[a])
    for a, b in sorted(project.arcs, reverse=True):
        latest[a] = min(latest[a], latest[b] - shortest[a])
    return earliest, latest


def minimize_makespan(project, horizon):
    """Shortest makespan that is at most `horizon`, and the start time and mode of every task."""
    earliest, latest = time_windows(project, horizon)
    c = gp.Container()
    t = gp.Set(c, "t", records=[f"t{k}" for k in range(horizon + 1)], description="time points")
    tt = gp.Alias(c, "tt", alias_with=t)
    j = gp.Set(c, "j", records=[f"j{k}" for k in earliest], description="tasks")
    i = gp.Alias(c, "i", alias_with=j)
    m = gp.Set(c, "m", records=[f"m{k}" for k in sorted({row[1] for row in project.modes})], description="modes")
    r = gp.Set(c, "r", records=[f"r{k}" for k in range(len(project.capacities))], description="resources")
    renewable = gp.Set(c, "renewable", domain=r, records=[f"r{k}" for k, yes in enumerate(project.renewable) if yes])
    arc = gp.Set(c, "arc", domain=[j, j], records=[(f"j{a}", f"j{b}") for a, b in project.arcs])
    duration = gp.Parameter(
        c, "duration", domain=[j, m], records=[(f"j{a}", f"m{k}", d) for a, k, d, _ in project.modes]
    )
    demand = gp.Parameter(
        c,
        "demand",
        domain=[j, m, r],
        records=[(f"j{a}", f"m{k}", f"r{n}", q) for a, k, _, row in project.modes for n, q in enumerate(row) if q],
    )
    capacity = gp.Parameter(c, "capacity", domain=r, records=[(f"r{n}", q) for n, q in enumerate(project.capacities)])
    time = gp.Parameter(c, "time", domain=t)
    time[t] = gp.Ord(t) - 1
    start = gp.Set(
        c,
        "start",
        domain=[j, m, t],
        records=pd.DataFrame(
            [
                (f"j{a}", f"m{k}", f"t{s}")
                for a, k, d, _ in project.modes
                for s in range(earliest[a], latest[a] + 1)
                if s + d <= horizon
            ]
        ),
        description="allowed starts",
    )

    x = gp.Variable(c, "x", type="binary", domain=[j, m, t])
    makespan = gp.Variable(c, "makespan", type="positive")
    once = gp.Equation(c, "once", domain=j)
    once[j] = gp.Sum(start[j, m, t], x[j, m, t]) == 1
    finish = gp.Equation(c, "finish", domain=j)
    finish[j] = makespan >= gp.Sum(start[j, m, t], (time[t] + duration[j, m]) * x[j, m, t])
    precedence = gp.Equation(c, "precedence", domain=[j, j, t], description="i has not ended at t: j has not started")
    precedence[arc[i, j], t].where[gp.Sum(start[j, m, t], 1)] = (
        gp.Sum(start[i, m, tt].where[time[tt] + duration[i, m] > time[t]], x[i, m, tt])
        + gp.Sum(start[j, m, tt].where[time[tt] <= time[t]], x[j, m, tt])
        <= 1
    )
    use = gp.Equation(c, "use", domain=[r, t], description="renewable resources, in every period")
    use[renewable[r], t] = (
        gp.Sum(
            start[j, m, tt].where[(time[tt] <= time[t]) & (time[tt] + duration[j, m] > time[t])],
            demand[j, m, r] * x[j, m, tt],
        )
        <= capacity[r]
    )
    if not all(project.renewable):
        consume = gp.Equation(c, "consume", domain=r, description="nonrenewable resources, over the project")
        consume[r].where[~renewable[r]] = gp.Sum(start[j, m, t], demand[j, m, r] * x[j, m, t]) <= capacity[r]

    model = gp.Model(c, "project", equations=c.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    # all durations are integer, so a gap below one time unit proves optimality
    model.solve(options=gp.Options(absolute_optimality_gap=0.99, relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
    assert model.objective_value - model.objective_estimation < 1
    schedule = {a: (int(b[1:]), int(s[1:])) for (a, b, s), level in x.toDict().items() if level > 0.5}
    return round(model.objective_value), schedule
