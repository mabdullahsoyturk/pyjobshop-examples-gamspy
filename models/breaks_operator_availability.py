"""Processing that needs an operator only for its setup, within working hours (breaks.ipynb).

The setup must avoid the breaks of the operator; the machine starts at the same time and runs through them.
"""

import gamspy as gp

BREAKS = {"night": (0, 8), "evening": (17, 24)}
SETUP, PROCESSING = 1, 15
HORIZON = 48


def solve():
    m = gp.Container()
    b = gp.Set(m, "b", records=list(BREAKS), description="breaks of the operator")
    break_start = gp.Parameter(m, "break_start", domain=b, records=[(k, v[0]) for k, v in BREAKS.items()])
    break_end = gp.Parameter(m, "break_end", domain=b, records=[(k, v[1]) for k, v in BREAKS.items()])

    setup_start = gp.Variable(m, "setup_start", type="positive")
    processing_start = gp.Variable(m, "processing_start", type="positive")
    makespan = gp.Variable(m, "makespan", type="positive")
    before = gp.Variable(m, "before", type="binary", domain=b, description="setup ends before the break")
    ends_before = gp.Equation(m, "ends_before", domain=b)
    ends_before[b] = setup_start + SETUP <= break_start[b] + HORIZON * (1 - before[b])
    starts_after = gp.Equation(m, "starts_after", domain=b)
    starts_after[b] = setup_start >= break_end[b] * (1 - before[b])
    synchronize = gp.Equation(m, "synchronize")
    synchronize[...] = processing_start == setup_start
    finish_setup = gp.Equation(m, "finish_setup")
    finish_setup[...] = makespan >= setup_start + SETUP
    finish_processing = gp.Equation(m, "finish_processing")
    finish_processing[...] = makespan >= processing_start + PROCESSING

    model = gp.Model(m, "operator", equations=m.getEquations(), problem="MIP", sense="min", objective=makespan + 0)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "start": float(setup_start.toValue())}


if __name__ == "__main__":
    print(solve())
