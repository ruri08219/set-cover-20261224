#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input:  T test cases; each case is 'U M' followed by M subsets, each given
        as 'k' followed by k element indices in [0, U-1].
Output: one integer per line -- the size of a minimum subfamily covering
        {0..U-1}, or -1 when no cover exists.

Method: bitmask integers, dominated-set removal, a single greedy pass for
an upper bound, then iterative-deepening decision DFS from a lower bound
(ceil + packing) up to UB-1, branching on the uncovered element contained
in the fewest sets (MRV), with memoised failures.
"""

import os
import sys

sys.setrecursionlimit(10000)


def solve_case(u, masks):
    """Return the exact minimum cover size for universe size u, or -1."""
    if u == 0:
        return 0
    full = (1 << u) - 1

    union = 0
    uniq = set()
    for m in masks:
        m &= full
        if m:
            uniq.add(m)
            union |= m
    if union != full:
        return -1

    # Keep only maximal sets: a set contained in another can always be
    # swapped for its superset without hurting a cover.
    ordered = sorted(uniq, key=int.bit_count, reverse=True)
    kept = []
    for m in ordered:
        dominated = False
        for big in kept:
            if m & ~big == 0:
                dominated = True
                break
        if not dominated:
            kept.append(m)
    masks = kept
    max_size = masks[0].bit_count()

    # Sets containing each element, and each element's conflict set:
    # every element sharing some set with it.  A packing picks uncovered
    # elements pairwise outside each other's conflict sets, so no single
    # set covers two of them -- its size lower-bounds the sets still needed.
    elem_masks = [[] for _ in range(u)]
    conflict = [0] * u
    for m in masks:
        rest = m
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            elem_masks[e].append(m)
            conflict[e] |= m
            rest ^= lsb

    def packing_bound(uncovered, limit=None):
        cnt = 0
        rest = uncovered
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            cnt += 1
            if limit is not None and cnt > limit:
                return cnt
            rest &= ~conflict[e]
        return cnt

    # Single greedy pass (max gain first) for the upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best = 0
        best_gain = 0
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = m
        uncovered &= ~best
        ub += 1

    lb = max((u + max_size - 1) // max_size, packing_bound(full))
    if lb >= ub:
        return ub

    failed = {}  # uncovered mask -> largest remaining budget that failed

    def search(uncovered, rem, elem_masks=elem_masks, conflict=conflict,
               failed=failed, masks=masks, max_size=max_size):
        if not uncovered:
            return True
        if rem == 0:
            return False
        if rem == 1:
            for m in masks:
                if m & uncovered == uncovered:
                    return True
            if failed.get(uncovered, -1) < 1:
                failed[uncovered] = 1
            return False
        prev = failed.get(uncovered, -1)
        if rem <= prev:
            return False
        pop = uncovered.bit_count()
        if (pop + max_size - 1) // max_size > rem:
            if rem > prev:
                failed[uncovered] = rem
            return False
        # Packing bound, inlined: first uncovered bit, drop its conflict
        # set, repeat; stop as soon as the count exceeds the budget.
        cnt = 0
        rest = uncovered
        while rest:
            lsb = rest & -rest
            cnt += 1
            if cnt > rem:
                if rem > prev:
                    failed[uncovered] = rem
                return False
            rest &= ~conflict[lsb.bit_length() - 1]

        # Branch on the uncovered element in the fewest sets (MRV).
        best_elem = -1
        best_count = None
        rest = uncovered
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            c = len(elem_masks[e])
            if best_count is None or c < best_count:
                best_count = c
                best_elem = e
                if c <= 2:
                    break
            rest ^= lsb

        candidates = sorted(
            ((m & uncovered).bit_count(), m)
            for m in elem_masks[best_elem]
        )[::-1]
        # Each later set covers at most max_size new elements, so this
        # pick must cover at least `required` of them.
        required = pop - max_size * (rem - 1)
        tried_parts = []
        for gain, m in candidates:
            if gain < required:
                break
            part = m & uncovered
            # Skip a candidate whose newly covered part is contained in
            # an already-tried candidate's: its subtree cannot do better.
            skip = False
            for p in tried_parts:
                if part & ~p == 0:
                    skip = True
                    break
            if skip:
                continue
            tried_parts.append(part)
            if search(uncovered & ~m, rem - 1):
                return True
        if rem > failed.get(uncovered, -1):
            failed[uncovered] = rem
        return False

    for k in range(lb, ub):
        if search(full, k):
            return k
    return ub


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        u = nums[pos]
        m = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            if pos >= len(nums):
                break
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                if pos >= len(nums):
                    break
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        out_lines.append(str(solve_case(u, masks)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def main():
    in_dir = "/input"
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve_text(data.decode())
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as fh:
            fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_text(data.decode()))


if __name__ == "__main__":
    main()
