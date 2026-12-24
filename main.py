import os
import sys

sys.setrecursionlimit(10000)


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    # Drop empty and duplicate subsets, then any subset contained in another:
    # a contained subset can always be swapped for the larger one.
    unique = sorted({m for m in masks if m}, key=lambda m: -m.bit_count())
    kept = []
    for mask in unique:
        if not any(mask & ~other == 0 for other in kept):
            kept.append(mask)
    masks = kept

    max_size = max(mask.bit_count() for mask in masks)
    elem_sets = [[] for _ in range(universe)]
    for index, mask in enumerate(masks):
        rest = mask
        while rest:
            bit = rest & -rest
            elem_sets[bit.bit_length() - 1].append(index)
            rest ^= bit

    # conflict[e] = every element sharing some subset with e. A greedy set of
    # uncovered elements pairwise sharing no subset needs one subset each,
    # which gives a packing lower bound.
    conflict = []
    for e in range(universe):
        covered = 0
        for index in elem_sets[e]:
            covered |= masks[index]
        conflict.append(covered)

    def packing(uncovered):
        count = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            count += 1
            rest &= ~conflict[bit.bit_length() - 1]
        return count

    # Greedy cover as the upper bound.
    uncovered = full
    upper = 0
    while uncovered:
        best = 0
        best_gain = -1
        ceiling = min(max_size, uncovered.bit_count())
        for mask in masks:
            gain = (mask & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = mask
                if gain == ceiling:
                    break
        uncovered &= ~best
        upper += 1

    lower = max((universe + max_size - 1) // max_size, packing(full))
    if lower >= upper:
        return upper

    failed = {}
    failed_get = failed.get

    def search(uncovered, remaining):
        if not uncovered:
            return True
        if (uncovered.bit_count() + max_size - 1) // max_size > remaining:
            return False
        if packing(uncovered) > remaining:
            return False
        seen = failed_get(uncovered)
        if seen is not None and seen >= remaining:
            return False
        # Branch on the uncovered element contained in the fewest subsets.
        branch_elem = -1
        branch_count = 999
        rest = uncovered
        while rest:
            bit = rest & -rest
            elem = bit.bit_length() - 1
            rest ^= bit
            count = len(elem_sets[elem])
            if count < branch_count:
                branch_count = count
                branch_elem = elem
                if count <= 2:
                    break
        candidates = elem_sets[branch_elem]
        if len(candidates) > 1:
            # Gain of each candidate computed once, largest first: a cover
            # found early prunes the rest of this node.
            scored = [(-(masks[i] & uncovered).bit_count(), i) for i in candidates]
            scored.sort()
            candidates = [i for _, i in scored]
        for index in candidates:
            if search(uncovered & ~masks[index], remaining - 1):
                return True
        if seen is None or remaining > seen:
            failed[uncovered] = remaining
        return False

    for limit in range(lower, upper):
        if search(full, limit):
            return limit
    return upper


def solve_batch(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    pos = 0
    total = numbers[pos]
    pos += 1
    answers = []
    for _ in range(total):
        universe = numbers[pos]
        subset_count = numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for elem in numbers[pos:pos + size]:
                mask |= 1 << elem
            pos += size
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = "/input"
    names = []
    if os.path.isdir(input_dir):
        names = [n for n in os.listdir(input_dir) if n.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        result = solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as handle:
            handle.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
