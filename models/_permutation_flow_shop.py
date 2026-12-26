"""Positional MIP for permutation flow shops.

The same-sequence constraints of the CP model hold by construction: one assignment of jobs to positions
is used on all machines. The no-wait and blocking variants imply a common sequence as well.
"""

import gamspy as gp

DURATIONS = [
    [54, 79, 16, 66, 58],
    [83, 10, 89, 58, 56],
    [15, 11, 49, 31, 20],
    [71, 99, 15, 68, 85],
    [77, 56, 89, 78, 53],
    [36, 70, 45, 91, 35],
    [53, 99, 60, 13, 53],
    [38, 60, 23, 59, 41],
    [27, 15, 57, 49, 69],
    [87, 56, 64, 85, 13],
]


def minimize_makespan(variant):
    """Solve the "classic", "no_wait" or "blocking" problem."""
    c = gp.Container()
    j = gp.Set(c, "j", records=[f"job{k}" for k in range(len(DURATIONS))], description="jobs")
    p = gp.Set(c, "p", records=[f"position{k}" for k in range(len(DURATIONS))], description="positions")
    m = gp.Set(c, "m", records=[f"machine{k}" for k in range(len(DURATIONS[0]))], description="machines")
    duration = gp.Parameter(
        c,
        "duration",
        domain=[j, m],
        records=[(f"job{a}", f"machine{b}", d) for a, row in enumerate(DURATIONS) for b, d in enumerate(row)],
    )

    x = gp.Variable(c, "x", type="binary", domain=[j, p], description="job takes the position")
    start = gp.Variable(c, "start", type="positive", domain=[p, m])
    end = gp.Variable(c, "end", type="positive", domain=[p, m], description="time at which the job leaves the machine")
    makespan = gp.Variable(c, "makespan", type="positive")

    job_once = gp.Equation(c, "job_once", domain=j)
    job_once[j] = gp.Sum(p, x[j, p]) == 1
    position_once = gp.Equation(c, "position_once", domain=p)
    position_once[p] = gp.Sum(j, x[j, p]) == 1
    processing = gp.Equation(c, "processing", domain=[p, m])
    busy = gp.Sum(j, duration[j, m] * x[j, p])
    if variant == "blocking":  # a finished job stays on its machine until the next machine is free
        processing[p, m] = end[p, m] >= start[p, m] + busy
    else:
        processing[p, m] = end[p, m] == start[p, m] + busy
    route = gp.Equation(c, "route", domain=[p, m])
    if variant == "classic":
        route[p, m].where[~m.last] = start[p, m.lead(1)] >= end[p, m]
    else:
        route[p, m].where[~m.last] = start[p, m.lead(1)] == end[p, m]
    sequence = gp.Equation(c, "sequence", domain=[p, m])
    sequence[p, m].where[~p.last] = start[p.lead(1), m] >= end[p, m]
    finish = gp.Equation(c, "finish", domain=[p, m])
    finish[p, m].where[p.last & m.last] = makespan >= end[p, m]

    model = gp.Model(c, "flow_shop", equations=c.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    # all durations are integer, so a gap below one time unit proves optimality
    model.solve(options=gp.Options(absolute_optimality_gap=0.99, relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    assert model.objective_value - model.objective_estimation < 1
    order = {position: job for (job, position), level in x.toDict().items() if level > 0.5}
    return {"objective": round(model.objective_value), "sequence": [int(order[k][3:]) for k in p.toList()]}
