"""Read a project scheduling instance in PSPLIB format (after the parser in the upstream notebook)."""

from typing import NamedTuple

from _psplib_file import fetch


class Project(NamedTuple):
    arcs: list  # (task, successor)
    modes: list  # (task, mode, duration, demands)
    capacities: list
    renewable: list


def read_project(name, tasks=None):
    """Read an instance; with `tasks`, keep only that many first tasks and the precedences among them."""
    lines = fetch(name).read_text().splitlines()

    def rows(title, skip):
        first = lines.index(title) + skip
        last = next(k for k in range(first, len(lines)) if lines[k].startswith("*"))
        return [line.split() for line in lines[first:last]]

    arcs = [(int(row[0]), int(s)) for row in rows("PRECEDENCE RELATIONS:", 2) for s in row[3:]]
    modes, task = [], None
    width = max(len(row) for row in rows("REQUESTS/DURATIONS:", 3))
    for row in rows("REQUESTS/DURATIONS:", 3):
        if len(row) == width:  # further modes of a task do not repeat its number
            task = int(row.pop(0))
        mode, duration, *demands = map(int, row)
        modes.append((task, mode, duration, demands))
    kinds, capacities = rows("RESOURCEAVAILABILITIES:", 1)
    if tasks is not None:
        arcs = [(a, b) for a, b in arcs if a <= tasks and b <= tasks]
        modes = [mode for mode in modes if mode[0] <= tasks]
    return Project(arcs, modes, [int(c) for c in capacities], [k == "R" for k in kinds if k in "RN"])
