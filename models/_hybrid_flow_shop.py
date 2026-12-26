"""Time-indexed MIP for hybrid flow shops with groups of identical machines.

Instead of assigning tasks to single machines, the number of running tasks per group is limited by the
number of machines in the group. A schedule that satisfies this can always be split over the machines,
because its tasks are intervals; `assign_machines` does so after the solve.
"""

import json
from pathlib import Path

import gamspy as gp

TIMES = json.loads((Path(__file__).resolve().parent.parent / "data" / "hybrid_flow_shop.json").read_text())
STAGES = 3


def assign_machines(tasks, groups):
    """Distribute (group, start, end, job) tasks over the machines of their group, in order of their starts."""
    free_at = {machine: 0 for machines in groups.values() for machine in machines[1]}
    plan = []
    for group, start, end, job in sorted(tasks, key=lambda task: task[1]):
        machine = next(k for k in groups[group][1] if free_at[k] <= start)
        free_at[machine] = end
        plan.append((job, machine, start, end))
    return sorted(plan)


def minimize_makespan(groups, connections, horizon=60):
    """Solve for groups {name: (stage, machines)} and allowed moves [(group, group)] between stages."""
    c = gp.Container()
    t = gp.Set(c, "t", records=[f"t{k}" for k in range(horizon)], description="periods")
    tt = gp.Alias(c, "tt", alias_with=t)
    j = gp.Set(c, "j", records=[f"job{k}" for k in range(len(TIMES))], description="jobs")
    k = gp.Set(c, "k", records=[f"stage{n}" for n in range(STAGES)], description="stages")
    g = gp.Set(c, "g", records=list(groups), description="groups of identical machines")
    h = gp.Alias(c, "h", alias_with=g)
    at = gp.Set(c, "at", domain=[g, k], records=[(name, f"stage{stage}") for name, (stage, _) in groups.items()])
    move = gp.Set(c, "move", domain=[g, g], records=connections)
    machines = gp.Parameter(c, "machines", domain=g, records=[(name, len(ms)) for name, (_, ms) in groups.items()])
    duration = gp.Parameter(
        c,
        "duration",
        domain=[j, k],
        records=[(f"job{a}", f"stage{n}", d) for a, row in enumerate(TIMES) for n, d in enumerate(row)],
    )
    allowed = gp.Set(c, "allowed", domain=[j, k, t], description="start periods that leave time for the other stages")
    kk = gp.Alias(c, "kk", alias_with=k)
    allowed[j, k, t] = (gp.Ord(t) > gp.Sum(kk.where[gp.Ord(kk) < gp.Ord(k)], duration[j, kk])) & (
        gp.Ord(t) - 1 + gp.Sum(kk.where[gp.Ord(kk) >= gp.Ord(k)], duration[j, kk]) <= horizon
    )

    x = gp.Variable(c, "x", type="binary", domain=[j, g, t], description="job starts on the group in period t")
    makespan = gp.Variable(c, "makespan", type="positive")
    once = gp.Equation(c, "once", domain=[j, k])
    once[j, k] = gp.Sum(gp.Domain(g, t).where[at[g, k] & allowed[j, k, t]], x[j, g, t]) == 1
    running = gp.Equation(c, "running", domain=[g, t], description="busy machines")
    running[g, t] = (
        gp.Sum(
            gp.Domain(j, k, tt).where[
                at[g, k] & allowed[j, k, tt] & (gp.Ord(tt) <= gp.Ord(t)) & (gp.Ord(tt) + duration[j, k] > gp.Ord(t))
            ],
            x[j, g, tt],
        )
        <= machines[g]
    )
    precedence = gp.Equation(
        c, "precedence", domain=[j, k, t], description="stage k is not over: the next has not begun"
    )
    precedence[j, k, t].where[~k.last & allowed[j, k.lead(1), t]] = (
        gp.Sum(
            gp.Domain(g, tt).where[at[g, k] & allowed[j, k, tt] & (gp.Ord(tt) + duration[j, k] > gp.Ord(t))],
            x[j, g, tt],
        )
        + gp.Sum(
            gp.Domain(g, tt).where[at[g, k.lead(1)] & allowed[j, k.lead(1), tt] & (gp.Ord(tt) <= gp.Ord(t))],
            x[j, g, tt],
        )
        <= 1
    )
    route = gp.Equation(c, "route", domain=[j, g], description="only connected groups can follow each other")
    route[j, g].where[gp.Sum(move[g, h], 1)] = gp.Sum(
        gp.Domain(k, t).where[at[g, k] & allowed[j, k, t]], x[j, g, t]
    ) <= gp.Sum(gp.Domain(h, k, t).where[move[g, h] & at[h, k] & allowed[j, k, t]], x[j, h, t])
    finish = gp.Equation(c, "finish", domain=j)
    finish[j] = makespan >= gp.Sum(
        gp.Domain(g, k, t).where[k.last & at[g, k] & allowed[j, k, t]],
        (gp.Ord(t) - 1 + duration[j, k]) * x[j, g, t],
    )

    model = gp.Model(c, "hybrid", equations=c.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    # all durations are integer, so a gap below one time unit proves optimality
    model.solve(options=gp.Options(absolute_optimality_gap=0.99, relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    assert model.objective_value - model.objective_estimation < 1
    tasks = []
    for (job, group, period), level in x.toDict().items():
        if level > 0.5:
            start = int(period[1:])
            tasks.append((group, start, start + TIMES[int(job[3:])][groups[group][0]], job))
    return {"objective": round(model.objective_value), "schedule": assign_machines(tasks, groups)}
