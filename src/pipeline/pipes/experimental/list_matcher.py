from collections import defaultdict


def match(l1: list[str], l2: list[str]):
    val_to_idx_2 = defaultdict(list)
    for i, v2 in enumerate(l2):
        val_to_idx_2[v2].append(i)

    matching = dict()
    for i, v1 in enumerate(l1):
        if v1 not in val_to_idx_2:
            return None
        ids = val_to_idx_2[v1]
        if len(ids) == 0:
            return None
        matching[i] = val_to_idx_2[v1].pop()
    assert len(matching) == len(l1)
    return matching


# pred, gold
# SELECT a, b FROM test
# SELECT a, b, c FROM test
# backtrack(5)


def match_lists_of_lists_full(L1: list[list[str]], L2: list[list[str]]):
    n1, n2 = len(L1), len(L2)
    candidates = [[j for j, l2 in enumerate(L2) if match(l1, l2) is not None] for l1 in L1]
    assignment = [-1] * n1
    used = [False] * n2

    def backtrack(i):
        if i == n1:
            return True
        for j in candidates[i]:
            if not used[j]:
                used[j] = True
                assignment[i] = j
                if backtrack(i + 1):
                    return True
                used[j] = False
                assignment[i] = -1
        return False

    if backtrack(0):
        assert all(x >= 0 for x in assignment)
        return {i: assignment[i] for i in range(n1)}
    return None
