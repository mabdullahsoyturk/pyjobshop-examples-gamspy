"""Single machine MIP with all objectives of PyJobShop: a weighted sum of seven schedule measures.

A binary variable selects the successor of every job, which replaces the circuit constraint of the CP
model and gives the total setup time.
"""

import gamspy as gp

MEASURES = [
    "makespan",
    "tardy_jobs",
    "total_flow_time",
    "total_tardiness",
    "total_earliness",
    "max_tardiness",
    "total_setup_time",
]


def schedule(jobs, objective, setups=None, starts=None):
    """Minimize the weighted measures in `objective`.

    `jobs` maps names to dicts with duration, due_date and optionally weight and release_date, `setups` maps
    (job, next job) to times, and `starts` fixes the schedule. Returns the objective and the start times.
    """
    setups = setups or {}
    names = list(jobs)
    big_m = max(job.get("release_date", 0) for job in jobs.values()) + sum(job["duration"] for job in jobs.values())
    big_m += sum(setups.values())

    c = gp.Container()
    i = gp.Set(c, "i", records=["depot", *names], description="jobs and a dummy job that starts and ends the sequence")
    k = gp.Alias(c, "k", alias_with=i)
    j = gp.Set(c, "j", domain=i, records=names, description="jobs")
    jj = gp.Alias(c, "jj", alias_with=j)

    def data(name, default=0):
        return gp.Parameter(c, name, domain=i, records=[(n, job.get(name, default)) for n, job in jobs.items()])

    duration, due_date, release_date = data("duration"), data("due_date"), data("release_date")
    weight = data("weight", default=1)
    setup = gp.Parameter(c, "setup", domain=[i, k], records=[(*key, time) for key, time in setups.items()])

    follows = gp.Variable(c, "follows", type="binary", domain=[i, k], description="k comes directly after i")
    follows.fx[i, i] = 0
    start = gp.Variable(c, "start", type="positive", domain=i)
    start.lo[j] = release_date[j]
    if starts is not None:
        start.fx[j] = gp.Parameter(c, "starts", domain=i, records=list(starts.items()))[j]
    tardiness = gp.Variable(c, "tardiness", type="positive", domain=i)
    earliness = gp.Variable(c, "earliness", type="positive", domain=i)
    is_tardy = gp.Variable(c, "is_tardy", type="binary", domain=i)
    makespan = gp.Variable(c, "makespan", type="positive")
    max_tardiness = gp.Variable(c, "max_tardiness", type="positive")
    end = start[j] + duration[j]

    one_next = gp.Equation(c, "one_next", domain=i)
    one_next[i] = gp.Sum(k, follows[i, k]) == 1
    one_previous = gp.Equation(c, "one_previous", domain=i)
    one_previous[k] = gp.Sum(i, follows[i, k]) == 1
    sequence = gp.Equation(c, "sequence", domain=[i, k])
    sequence[j, jj] = start[jj] >= end + setup[j, jj] - big_m * (1 - follows[j, jj])
    finish = gp.Equation(c, "finish", domain=i)
    finish[j] = makespan >= end
    late = gp.Equation(c, "late", domain=i)
    late[j] = tardiness[j] >= end - due_date[j]
    early = gp.Equation(c, "early", domain=i)
    early[j] = earliness[j] >= due_date[j] - end
    late_flag = gp.Equation(c, "late_flag", domain=i)
    late_flag[j] = end <= due_date[j] + big_m * is_tardy[j]
    latest = gp.Equation(c, "latest", domain=i)
    latest[j] = max_tardiness >= weight[j] * tardiness[j]

    measures = {
        "makespan": makespan,
        "tardy_jobs": gp.Sum(j, weight[j] * is_tardy[j]),
        "total_flow_time": gp.Sum(j, weight[j] * (end - release_date[j])),
        "total_tardiness": gp.Sum(j, weight[j] * tardiness[j]),
        "total_earliness": gp.Sum(j, weight[j] * earliness[j]),
        "max_tardiness": max_tardiness,
        "total_setup_time": gp.Sum([j, jj], setup[j, jj] * follows[j, jj]),
    }
    model = gp.Model(
        c,
        "single_machine",
        equations=c.getEquations(),
        problem="MIP",
        sense="min",
        objective=sum(factor * measures[name] for name, factor in objective.items()),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    levels = start.toDict()
    return {
        "objective": model.objective_value,
        "start": {name: levels[name] for name in names},
    }
