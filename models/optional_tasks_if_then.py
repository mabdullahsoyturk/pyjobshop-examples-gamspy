"""Alternative process plans with if-then selection constraints (optional_tasks.ipynb).

The random durations were drawn with the upstream seed and are stored in data/optional_tasks.json.
"""

import json
from pathlib import Path

from _optional_tasks import minimize_makespan

DURATIONS = json.loads((Path(__file__).resolve().parent.parent / "data" / "optional_tasks.json").read_text())
SELECTION = [
    ("source", ["C-A"]),
    ("source", ["C-B"]),
    ("C-A", ["I-A", "C-AB"]),
    ("C-B", ["C-AB", "I-B"]),
    ("C-AB", ["I-AB"]),
    ("I-A", ["target"]),
    ("I-B", ["target"]),
    ("I-AB", ["target"]),
]
PRECEDENCES = [
    ("source", "C-A"),
    ("source", "C-B"),
    ("C-A", "I-A"),
    ("C-A", "C-AB"),
    ("C-B", "C-AB"),
    ("C-B", "I-B"),
    ("C-AB", "I-AB"),
    ("I-A", "I-B"),
    ("I-A", "target"),
    ("I-B", "target"),
    ("I-AB", "target"),
]


def solve():
    durations = {"source": 0, **DURATIONS, "target": 0}
    return minimize_makespan(durations, required=["source", "target"], exactly_one=SELECTION, precedences=PRECEDENCES)


if __name__ == "__main__":
    print(solve())
