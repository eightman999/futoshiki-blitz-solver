# Futoshiki solver: each cell's domain is a bitmask of candidate values.
# Propagation removes singleton values from row/column peers, places hidden
# singles, and tightens inequality bounds between still-unset cells.
# Search branches on the most constrained cell (fewest remaining values).
# Every puzzle has a unique solution, so the first solution found is the answer.
import os, sys
sys.setrecursionlimit(10000)

def solve_one(n, grid, cons):
    # domains as bitmasks, bit v (1..n)
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom = [0] * (n * n)
    for i in range(n * n):
        v = grid[i]
        dom[i] = (1 << v) if v else full
    less = [[] for _ in range(n * n)]   # less[a] = cells that must be > a
    greater = [[] for _ in range(n * n)]
    for a, b in cons:
        less[a].append(b)
        greater[b].append(a)
    rows = [[r * n + c for c in range(n)] for r in range(n)]
    cols = [[r * n + c for r in range(n)] for c in range(n)]
    units = rows + cols

    def propagate(dom):
        changed = True
        while changed:
            changed = False
            # all-different: remove singleton values from peers
            for unit in units:
                used = 0
                for i in unit:
                    d = dom[i]
                    if d == 0:
                        return False
                    if d & (d - 1) == 0:
                        if used & d:
                            return False
                        used |= d
                for i in unit:
                    d = dom[i]
                    if d & (d - 1):
                        nd = d & ~used
                        if nd == 0:
                            return False
                        if nd != d:
                            dom[i] = nd; changed = True
                # hidden singles
                for v in range(1, n + 1):
                    bit = 1 << v
                    if used & bit:
                        continue
                    cnt = 0; last = -1
                    for i in unit:
                        if dom[i] & bit:
                            cnt += 1; last = i
                            if cnt > 1: break
                    if cnt == 0:
                        return False
                    if cnt == 1 and dom[last] != bit:
                        dom[last] = bit; changed = True
            # inequalities: a < b
            for a in range(n * n):
                if not less[a] and not greater[a]:
                    continue
                da = dom[a]
                if da == 0:
                    return False
                for b in less[a]:
                    db = dom[b]
                    mx = db.bit_length() - 1  # max value in db
                    nd = da & ((1 << mx) - 1)
                    if nd == 0:
                        return False
                    if nd != da:
                        dom[a] = nd; da = nd; changed = True
                    mn = (da & -da).bit_length() - 1  # min value in da
                    nd2 = db & ~((1 << (mn + 1)) - 1)
                    if nd2 == 0:
                        return False
                    if nd2 != db:
                        dom[b] = nd2; changed = True
        return True

    def search(dom):
        if not propagate(dom):
            return None
        # MRV
        best = -1; bestbits = 99
        for i in range(n * n):
            d = dom[i]
            bc = d.bit_count()
            if 1 < bc < bestbits:
                bestbits = bc; best = i
                if bc == 2: break
        if best == -1:
            return dom
        d = dom[best]
        for v in range(1, n + 1):
            if d >> v & 1:
                nd = dom[:]
                nd[best] = 1 << v
                r = search(nd)
                if r is not None:
                    return r
        return None

    sol = search(dom)
    out = []
    for r in range(n):
        out.append(" ".join(str(sol[r * n + c].bit_length() - 1) for c in range(n)))
    return out

def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outd, exist_ok=True)
    for name in os.listdir(ind):
        if not name.endswith(".in"):
            continue
        data = list(map(int, open(os.path.join(ind, name)).read().split()))
        it = iter(data)
        t = next(it)
        results = []
        for _ in range(t):
            n = next(it); k = next(it)
            grid = [next(it) for _ in range(n * n)]
            cons = []
            for _ in range(k):
                r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
                cons.append((r1 * n + c1, r2 * n + c2))
            results.extend(solve_one(n, grid, cons))
        open(os.path.join(outd, name[:-3] + ".out"), "w").write("\n".join(results) + "\n")

if __name__ == "__main__":
    main()
