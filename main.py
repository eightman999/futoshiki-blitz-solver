#!/usr/bin/env python3
"""Futoshiki solver.

Scans ``$MAKEFUN_INPUT_DIR`` (default ``/input``) for ``*.in`` files, solves
every puzzle inside each of them, and writes the finished grids to matching
``*.out`` files under ``$MAKEFUN_OUTPUT_DIR`` (default ``/output``).

Input format -- a flat sequence of whitespace separated integers::

    T                    number of puzzles in the file
    per puzzle:
      N K                board size and number of inequalities
      N*N clues          initial grid, row-major, 0 means blank
      K*4 inequalities   r1 c1 r2 c2 meaning grid[r1][c1] < grid[r2][c2]

Each cell carries a bitmask domain where bit ``v`` stands for value ``v``.
Constraint propagation runs to a fixpoint: values already fixed in a row or
column are stripped from their peers, values that can live in only one cell
of a unit are placed (hidden singles), and every ``a < b`` arc tightens the
domains at both ends. Whatever remains undecided is resolved by depth-first
search branching on the cell with the fewest candidates.
"""

import os
import sys

sys.setrecursionlimit(10000)


def _single(mask):
    """True when ``mask`` holds exactly one bit."""
    return mask != 0 and mask & (mask - 1) == 0


def _min_value(mask):
    """Lowest value present in ``mask``."""
    return (mask & -mask).bit_length() - 1


def _max_value(mask):
    """Highest value present in ``mask``."""
    return mask.bit_length() - 1


class Puzzle:
    """One Futoshiki instance plus the machinery that solves it."""

    def __init__(self, n, clues, less_than):
        self.n = n
        size = n * n
        self.domains = [((1 << n) - 1) << 1] * size
        for cell, value in enumerate(clues):
            if value:
                self.domains[cell] = 1 << value
        self.rows = [[r * n + c for c in range(n)] for r in range(n)]
        self.cols = [[r * n + c for r in range(n)] for c in range(n)]
        # Each arc is (lo, hi): the value at lo must be below the value at hi.
        self.arcs = [(r1 * n + c1, r2 * n + c2)
                     for r1, c1, r2, c2 in less_than]

    # -- propagation ----------------------------------------------------

    def _propagate_unit(self, dom, unit):
        """Enforce the all-different rule on one row or column."""
        fixed = 0
        for cell in unit:
            mask = dom[cell]
            if mask == 0:
                return False
            if _single(mask):
                if fixed & mask:
                    return False  # duplicate value inside the unit
                fixed |= mask
        for cell in unit:
            mask = dom[cell]
            if not _single(mask):
                reduced = mask & ~fixed
                if reduced == 0:
                    return False
                if reduced != mask:
                    dom[cell] = reduced
                    self.changed = True
        for value in range(1, self.n + 1):
            bit = 1 << value
            if fixed & bit:
                continue
            host = -1
            for cell in unit:
                if dom[cell] & bit:
                    if host != -1:
                        host = -2
                        break
                    host = cell
            if host == -1:
                return False  # nowhere left to put this value
            if host != -2 and dom[host] != bit:
                dom[host] = bit  # hidden single
                self.changed = True
        return True

    def _propagate_arc(self, dom, lo, hi):
        """Push ``dom[lo] < dom[hi]`` through the two domains."""
        d_lo, d_hi = dom[lo], dom[hi]
        if d_lo == 0 or d_hi == 0:
            return False
        cap = _max_value(d_hi)
        new_lo = d_lo & ((1 << cap) - 1)
        if new_lo == 0:
            return False
        base = _min_value(new_lo)
        new_hi = d_hi & ~((1 << base + 1) - 1)
        if new_hi == 0:
            return False
        if new_lo != d_lo:
            dom[lo] = new_lo
            self.changed = True
        if new_hi != d_hi:
            dom[hi] = new_hi
            self.changed = True
        return True

    def _propagate(self, dom):
        """Run every rule until no domain moves; False on contradiction."""
        self.changed = True
        while self.changed:
            self.changed = False
            for unit in self.rows + self.cols:
                if not self._propagate_unit(dom, unit):
                    return False
            for lo, hi in self.arcs:
                if not self._propagate_arc(dom, lo, hi):
                    return False
        return True

    # -- search -----------------------------------------------------------

    def _pick_cell(self, dom):
        """Undecided cell with the smallest domain, or -1 when solved."""
        best, best_size = -1, self.n + 1
        for cell in range(self.n * self.n):
            size = dom[cell].bit_count()
            if 1 < size < best_size:
                best, best_size = cell, size
                if size == 2:
                    break
        return best

    def _search(self, dom):
        """Return a solved domain list, or None on failure."""
        if not self._propagate(dom):
            return None
        cell = self._pick_cell(dom)
        if cell < 0:
            return dom
        for value in range(1, self.n + 1):
            if dom[cell] >> value & 1:
                branch = dom[:]
                branch[cell] = 1 << value
                result = self._search(branch)
                if result is not None:
                    return result
        return None

    # -- driver ---------------------------------------------------------

    def solution(self):
        """Solve and return the grid as N space-separated strings."""
        solved = self._search(self.domains)
        if solved is None:
            raise ValueError("puzzle has no solution")
        n = self.n
        return [
            " ".join(str(_max_value(solved[r * n + c])) for c in range(n))
            for r in range(n)
        ]


def run_file(text):
    """Solve every puzzle in one file's raw text; return output lines."""
    data = map(int, text.split())
    out = []
    for _ in range(next(data)):
        n, k = next(data), next(data)
        clues = [next(data) for _ in range(n * n)]
        less_than = [(next(data), next(data), next(data), next(data))
                     for _ in range(k)]
        out.extend(Puzzle(n, clues, less_than).solution())
    return out


def main():
    src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(src, name)) as fh:
            lines = run_file(fh.read())
        with open(os.path.join(dst, name[:-3] + ".out"), "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
