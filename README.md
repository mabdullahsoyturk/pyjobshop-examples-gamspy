# PyJobShop examples in GAMSPy

GAMSPy translations of the example notebooks of
[PyJobShop](https://github.com/PyJobShop/PyJobShop), a Python library for
scheduling with constraint programming: flexible job shop, hybrid and permutation
flow shops, project scheduling, breaks, optional tasks, sequence-dependent setup
times and the different objective functions.

Translated from the `examples` folder of `PyJobShop/PyJobShop` at commit
`20d51abc40c11d32880898f038c4addc1e6e77c5`.
This is an independent adaptation, not affiliated with the PyJobShop authors.

The notebooks are solved with CP-SAT. The translations are mixed-integer
programs, so interval variables, no-overlap and cumulative constraints are
reformulated:

| Helper module | Formulation | Used for |
|---|---|---|
| [`_machine_scheduling`](models/_machine_scheduling.py) | assignment and pairwise ordering with big-M | simple example, flexible job shop, setup times, solver tips |
| [`_permutation_flow_shop`](models/_permutation_flow_shop.py) | jobs assigned to positions | permutation flow shop, no-wait, blocking |
| [`_hybrid_flow_shop`](models/_hybrid_flow_shop.py) | time-indexed | hybrid flow shop |
| [`_project_scheduling`](models/_project_scheduling.py) | time-indexed | single and multi-mode project scheduling |
| [`_single_machine`](models/_single_machine.py) | immediate successor | objectives |
| [`_optional_tasks`](models/_optional_tasks.py) | selection and pairwise ordering with big-M | optional tasks |

CP models scale much better than these MIPs on larger scheduling instances; the
point here is to show the formulations in GAMSPy.

## Usage

```sh
uv sync
uv run python models/flexible_job_shop.py   # run one model
uv run pytest -n auto                       # compare every model with its reference value
```

All models run with CPLEX, which is bundled with GAMSPy, and are small enough for
the demo limits of 2000 variables and 2000 equations.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`, which was recorded by running the notebooks
with the PyJobShop version of the commit above:

```sh
uv run --group oracle python oracle/run_reference.py <checkout of PyJobShop/PyJobShop>
```

All reference values are proven optima. Optimal schedules are not unique, so only
the objective is compared. `objectives_measures` is checked against the table
printed in the notebook.

One instance was reduced: the notebook runs the 92-task project `j9041_6` for five
seconds without proving optimality. Here both sides solve the project made of its
first 26 tasks.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [breaks_basic](models/breaks_basic.py) | Two tasks on a machine with a break that no task may overlap (breaks.ipynb). | `examples/breaks.ipynb` | executed |
| [breaks_interrupted](models/breaks_interrupted.py) | Two tasks on a machine whose break may interrupt a task (breaks.ipynb). | `examples/breaks.ipynb` | executed |
| [breaks_operator_availability](models/breaks_operator_availability.py) | Processing that needs an operator only for its setup, within working hours (breaks.ipynb). | `examples/breaks.ipynb` | executed |
| [flexible_job_shop](models/flexible_job_shop.py) | Flexible job shop with three jobs of three tasks on three machines (flexible_job_shop.ipynb). | `examples/flexible_job_shop.ipynb` | executed |
| [hybrid_flow_shop](models/hybrid_flow_shop.py) | Hybrid flow shop, eight jobs in three stages with 3, 2 and 2 parallel machines (hybrid_flow_shop.ipynb). | `examples/hybrid_flow_shop.ipynb` | executed |
| [hybrid_flow_shop_transportation](models/hybrid_flow_shop_transportation.py) | Hybrid flow shop in which only some machines are connected (hybrid_flow_shop.ipynb). | `examples/hybrid_flow_shop.ipynb` | executed |
| [objectives_job_weights](models/objectives_job_weights.py) | Total weighted tardiness of two jobs, one of which is three times as important (objectives.ipynb). | `examples/objectives.ipynb` | executed |
| [objectives_measures](models/objectives_measures.py) | Values of all seven PyJobShop objectives for a given schedule of two jobs (objectives.ipynb). | `examples/objectives.ipynb` | published |
| [objectives_weighted_sum](models/objectives_weighted_sum.py) | Makespan, total tardiness and a weighted sum of both for two jobs with a setup time (objectives.ipynb). | `examples/objectives.ipynb` | executed |
| [optional_tasks_basic](models/optional_tasks_basic.py) | Either tasks A and B or the single task C are processed (optional_tasks.ipynb). | `examples/optional_tasks.ipynb` | executed |
| [optional_tasks_if_then](models/optional_tasks_if_then.py) | Alternative process plans with if-then selection constraints (optional_tasks.ipynb). | `examples/optional_tasks.ipynb` | executed |
| [permutation_flow_shop](models/permutation_flow_shop.py) | Permutation flow shop with ten jobs on five machines (permutation_flow_shop.ipynb). | `examples/permutation_flow_shop.ipynb` | executed |
| [permutation_flow_shop_blocking](models/permutation_flow_shop_blocking.py) | Blocking permutation flow shop, waiting jobs occupy their machine (permutation_flow_shop.ipynb). | `examples/permutation_flow_shop.ipynb` | executed |
| [permutation_flow_shop_no_wait](models/permutation_flow_shop_no_wait.py) | No-wait permutation flow shop, jobs never wait between machines (permutation_flow_shop.ipynb). | `examples/permutation_flow_shop.ipynb` | executed |
| [project_scheduling](models/project_scheduling.py) | Resource-constrained project scheduling (resource_constrained_project_scheduling.ipynb). | `examples/resource_constrained_project_scheduling.ipynb` | executed |
| [project_scheduling_multi_mode](models/project_scheduling_multi_mode.py) | Multi-mode project scheduling with nonrenewable resources (resource_constrained_project_scheduling.ipynb). | `examples/resource_constrained_project_scheduling.ipynb` | executed |
| [sequence_dependent_setup_times](models/sequence_dependent_setup_times.py) | Six tasks on a fast machine with long setups and a slow one with short setups (sequence_dependent_setup_times.ipynb). | `examples/sequence_dependent_setup_times.ipynb` | executed |
| [simple_example](models/simple_example.py) | Four jobs with two tasks each on two identical machines (simple_example.ipynb). | `examples/simple_example.ipynb` | executed |
| [solver_tips](models/solver_tips.py) | Six tasks on two machines, first feasible and optimal schedule (solver_tips.ipynb). | `examples/solver_tips.ipynb` | executed |

## Not translated

- Plots and the printed model summaries.
- The parts of `solver_tips` that only describe solver parameters.

## License

MIT, as the original; see [LICENSE](LICENSE). The models were rewritten for GAMSPy.
The two project scheduling instances are not part of this repository. The models download
them from the PyJobShop repository to `data/cache` on first use. They come from [PSPLIB](https://www.om-db.wi.tum.de/psplib/main.html)
(R. Kolisch and A. Sprecher, 1996, European Journal of Operational Research 96, 205-216).
