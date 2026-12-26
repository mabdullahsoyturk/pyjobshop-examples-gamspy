"""Run the PyJobShop notebooks and record the optimal objectives in oracle/expected.json.

    python oracle/run_reference.py <checkout of PyJobShop/PyJobShop>

All code cells run unmodified with the PyJobShop sources of the checkout and CP-SAT. Plotting functions
are replaced by stubs. `Model.solve` is wrapped to record results, to use four threads and to drop the
5 second time limits. Random data of the notebooks is stored in data/.

The 92-task project of the RCPSP notebook cannot be solved to optimality in reasonable time. The code of
the notebook is therefore run on the first RCPSP_TASKS tasks of the instance.
"""

import dataclasses
import json
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(UPSTREAM))

import pyjobshop  # noqa: E402
import pyjobshop.plot  # noqa: E402

RCPSP_TASKS = 26

MODELS = {  # notebook: model files in the order of the solves (None: not used)
    "simple_example": ["simple_example"],
    "breaks": ["breaks_basic", "breaks_interrupted", "breaks_operator_availability"],
    "flexible_job_shop": ["flexible_job_shop"],
    "hybrid_flow_shop": ["hybrid_flow_shop", "hybrid_flow_shop_transportation"],
    "objectives": ["objectives_weighted_sum"] * 3 + ["objectives_job_weights"],
    "optional_tasks": ["optional_tasks_basic", "optional_tasks_if_then"],
    "permutation_flow_shop": [
        "permutation_flow_shop",
        "permutation_flow_shop_no_wait",
        "permutation_flow_shop_blocking",
    ],
    "resource_constrained_project_scheduling": ["project_scheduling", "project_scheduling_multi_mode"],
    "sequence_dependent_setup_times": ["sequence_dependent_setup_times"],
    "solver_tips": [None, "solver_tips"],
}
WEIGHTED_SUM_KEYS = iter(["makespan", "total_tardiness", "weighted_sum"])

results = []
original_solve = pyjobshop.Model.solve


def recording_solve(self, *args, **kwargs):
    kwargs.pop("time_limit", None)
    result = original_solve(self, *args, num_workers=4, **kwargs)
    results.append(result)
    return result


def run_notebook(name, replace=None):
    """Execute the code cells; `replace` maps source text to its replacement."""
    results.clear()
    namespace = {}
    for cell in json.loads((UPSTREAM / "examples" / f"{name}.ipynb").read_text())["cells"]:
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            for old, new in (replace or {}).items():
                source = source.replace(old, new)
            exec(source, namespace)
    return namespace, list(results)


def first_tasks(instance, number):
    """The project of the first tasks (they are in topological order) with the precedences among them."""
    return dataclasses.replace(
        instance,
        num_jobs=number,
        successors=[[s for s in row if s < number] for row in instance.successors[:number]],
        predecessors=instance.predecessors[:number],
        modes=[mode for mode in instance.modes if mode.job < number],
    )


def main():
    os.chdir(UPSTREAM / "examples")
    pyjobshop.Model.solve = recording_solve
    for name in dir(pyjobshop.plot):
        if name.startswith("plot_"):
            setattr(pyjobshop.plot, name, lambda *args, **kwargs: None)

    notes = json.loads((ROOT / "oracle" / "notes.json").read_text())
    cases = {}
    for notebook, models in MODELS.items():
        replace = None
        if notebook == "resource_constrained_project_scheduling":
            read = 'Instance.read_instance("data/j9041_6.sm")'
            replace = {
                read: f"first_tasks({read}, {RCPSP_TASKS})",
                "import re\n": "from __main__ import first_tasks\nimport re\n",
            }
        namespace, solves = run_notebook(notebook, replace)
        assert len(solves) == len(models)
        for model, result in zip(models, solves):
            if model is None:
                continue
            assert result.status.value == "Optimal", (model, result.status)
            entry = cases.setdefault(
                f"models/{model}.py",
                {"source": f"examples/{notebook}.ipynb", "kind": "executed", **notes.get(model, {}), "expected": {}},
            )
            if model == "objectives_weighted_sum":
                entry["expected"][next(WEIGHTED_SUM_KEYS)] = {"objective": result.objective}
            else:
                entry["expected"]["objective"] = result.objective
            print(model, result.objective, flush=True)

        if notebook == "hybrid_flow_shop":
            times = namespace["PROCESSING_TIMES"]
            data = [[times[j, k] for k in range(namespace["num_stages"])] for j in range(namespace["num_jobs"])]
            (ROOT / "data" / "hybrid_flow_shop.json").write_text(json.dumps(data) + "\n")
        if notebook == "optional_tasks":
            tasks = namespace["model"].data().tasks
            durations = {tasks[mode.task].name: mode.duration for mode in namespace["model"].data().modes}
            data = {name: durations[name] for name in namespace["names"]}
            (ROOT / "data" / "optional_tasks.json").write_text(json.dumps(data) + "\n")

    # Table of objective values in the last section of objectives.ipynb; the notebook has no code for it.
    cases["models/objectives_measures.py"] = {
        "source": "examples/objectives.ipynb",
        "kind": "published",
        **notes["objectives_measures"],
        "expected": {
            "makespan": 4,
            "tardy_jobs": 3,
            "total_flow_time": 11,
            "total_tardiness": 3,
            "total_earliness": 2,
            "max_tardiness": 3,
            "total_setup_time": 0,
        },
    }
    (ROOT / "oracle" / "expected.json").write_text(json.dumps(dict(sorted(cases.items())), indent=1) + "\n")


main()
