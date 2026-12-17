#!/usr/bin/env python3
"""Futoshiki solver.

Reads every ``<id>.in`` file in ``$MAKEFUN_INPUT_DIR`` (default ``/input``),
solves each puzzle it contains, and writes the completed grids to
``<id>.out`` in ``$MAKEFUN_OUTPUT_DIR`` (default ``/output``).

Input files are a flat stream of whitespace-separated integers:

    T                       number of puzzles
    per puzzle:
      N K                   grid size and inequality count
      N*N values            grid clues, row-major (0 = empty cell)
      K quadruples          r1 c1 r2 c2 meaning cell(r1,c1) < cell(r2,c2)

Candidate values per cell are kept as bitmasks with bit v representing
value v. Propagation enforces the row/column all-different constraint,
places hidden singles, and carries inequality bounds between undecided
cells until fixpoint; depth-first search on the most constrained cell
finishes the grid. Puzzles have unique solutions, so the first solution
found is the answer.
"""

import os
import sys

sys.setrecursionlimit(10000)


def solve_puzzle(n, clues, inequalities):
    """Solve one N x N puzzle; return the grid as a list of N strings."""
    total = n * n
    universe = ((1 << n) - 1) << 1  # bits 1..N all set

    domains = [universe] * total
    for idx, clue in enumerate(clues):
        if clue:
            domains[idx] = 1 << clue

    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]
    arcs = list(inequalities)  # (low cell, high cell) with low < high

    def propagate(dom):
        """Narrow domains to fixpoint; return False on contradiction."""
        progress = True
        while progress:
            progress = False

            for unit in units:
                # Gather values already pinned to a single cell.
                pinned = 0
                for i in unit:
                    d = dom[i]
                    if not d:
                        return False
                    if d & (d - 1) == 0:
                        if pinned & d:
                            return False  # same value claimed twice
                        pinned |= d
                # Strip pinned values from undecided cells.
                for i in unit:
                    d = dom[i]
                    if d & (d - 1):
                        nd = d & ~pinned
                        if not nd:
                            return False
                        if nd != d:
                            dom[i] = nd
                            progress = True
                # Hidden single: value fits in exactly one free cell.
                for v in range(1, n + 1):
                    mask = 1 << v
                    if pinned & mask:
                        continue
                    holders = [i for i in unit if dom[i] & mask]
                    if not holders:
                        return False
                    if len(holders) == 1 and dom[holders[0]] != mask:
                        dom[holders[0]] = mask
                        progress = True

            for low, high in arcs:
                dlow, dhigh = dom[low], dom[high]
                if not dlow or not dhigh:
                    return False
                # low < high: low keeps only values below high's maximum,
                # high keeps only values above low's minimum.
                ceiling = dhigh.bit_length() - 1
                nd_low = dlow & ((1 << ceiling) - 1)
                if not nd_low:
                    return False
                floor = (nd_low & -nd_low).bit_length() - 1
                nd_high = dhigh & ~((1 << (floor + 1)) - 1)
                if not nd_high:
                    return False
                if nd_low != dlow:
                    dom[low] = nd_low
                    progress = True
                if nd_high != dhigh:
                    dom[high] = nd_high
                    progress = True

        return True

    def descend(dom):
        """DFS; returns a fully decided domain list or None."""
        if not propagate(dom):
            return None
        pivot, width = -1, n + 1
        for i in range(total):
            count = dom[i].bit_count()
            if 1 < count < width:
                pivot, width = i, count
                if count == 2:
                    break
        if pivot < 0:
            return dom
        options = dom[pivot]
        for v in range(1, n + 1):
            if options >> v & 1:
                trial = dom[:]
                trial[pivot] = 1 << v
                solved = descend(trial)
                if solved is not None:
                    return solved
        return None

    solution = descend(domains)
    if solution is None:
        raise ValueError("puzzle has no solution")
    return [
        " ".join(str(solution[r * n + c].bit_length() - 1) for c in range(n))
        for r in range(n)
    ]


def solve_stream(tokens):
    """Consume all puzzles from an int iterator; return output lines."""
    lines = []
    for _ in range(next(tokens)):
        n, k = next(tokens), next(tokens)
        clues = [next(tokens) for _ in range(n * n)]
        ineqs = []
        for _ in range(k):
            r1, c1 = next(tokens), next(tokens)
            r2, c2 = next(tokens), next(tokens)
            ineqs.append((r1 * n + c1, r2 * n + c2))
        lines.extend(solve_puzzle(n, clues, ineqs))
    return lines


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for entry in os.listdir(in_dir):
        if not entry.endswith(".in"):
            continue
        with open(os.path.join(in_dir, entry)) as fh:
            tokens = iter(map(int, fh.read().split()))
        lines = solve_stream(tokens)
        with open(os.path.join(out_dir, entry[:-3] + ".out"), "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
