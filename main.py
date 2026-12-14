import os


def alpha_of(adj, mask, memo):
    """Size of a maximum independent set of the subgraph induced by mask."""
    orig = mask
    get = memo.get
    got = get(mask)
    if got is not None:
        return got
    taken = 0
    while True:
        if not mask:
            memo[orig] = taken
            return taken
        got = get(mask)
        if got is not None:
            memo[orig] = taken + got
            return taken + got
        # Scan degrees once: find a vertex of degree <= 1 (always safe to
        # take into some maximum independent set) and the maximum degree.
        m = mask
        best_v = -1
        best_bit = 0
        best_d = -1
        min_d = 99
        leaf_bit = 0
        leaf_nb = 0
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[v] & mask
            d = nb.bit_count()
            if d <= 1:
                leaf_bit = lsb
                leaf_nb = nb
                break
            if d > best_d:
                best_d = d
                best_v = v
                best_bit = lsb
            if d < min_d:
                min_d = d
        if leaf_bit:
            taken += 1
            mask &= ~(leaf_bit | leaf_nb)
            continue
        size = mask.bit_count()
        if min_d == size - 1:  # a clique
            memo[orig] = taken + 1
            return taken + 1
        if best_d == 2:
            # Minimum degree >= 2 and maximum degree 2: disjoint cycles.
            total = taken
            rest = mask
            while rest:
                # Flood one cycle.
                comp = rest & -rest
                frontier = comp
                while frontier:
                    nxt = 0
                    f = frontier
                    while f:
                        lsb = f & -f
                        nxt |= adj[lsb.bit_length() - 1]
                        f ^= lsb
                    frontier = nxt & rest & ~comp
                    comp |= frontier
                total += comp.bit_count() // 2
                rest &= ~comp
            memo[orig] = total
            return total
        break
    with_v = 1 + alpha_of(adj, mask & ~(best_bit | adj[best_v]), memo)
    without_v = alpha_of(adj, mask & ~best_bit, memo)
    ans = taken + (with_v if with_v >= without_v else without_v)
    memo[orig] = ans
    memo[mask] = ans - taken
    return ans


def cover_size(n, adj):
    active = 0
    for v in range(n):
        if adj[v]:
            active |= 1 << v
    if not active:
        return 0
    memo = {}
    alpha = 0
    rest = active
    while rest:
        # One connected component at a time.
        comp = rest & -rest
        frontier = comp
        while frontier:
            nxt = 0
            f = frontier
            while f:
                lsb = f & -f
                nxt |= adj[lsb.bit_length() - 1]
                f ^= lsb
            frontier = nxt & rest & ~comp
            comp |= frontier
        alpha += alpha_of(adj, comp, memo)
        rest &= ~comp
    return active.bit_count() - alpha


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    out = []
    pos = 1
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        end = pos + 2 * m
        while pos < end:
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover_size(n, adj)))
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
