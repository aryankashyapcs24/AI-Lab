"""Evaluate the notebook game tree and identify skipped leaves."""
from math import inf

TREE = ("A", (("B", (3, 5)), ("C", (2, 9))))


def leaves(node):
    if isinstance(node, int):
        return [node]
    return [leaf for child in node[1] for leaf in leaves(child)]


def alpha_beta(node, alpha, beta, maximizing, evaluated, pruned, trace=print):
    if isinstance(node, int):
        evaluated.append(node)
        trace(f"Visit leaf {node}")
        return node

    name, children = node
    best = -inf if maximizing else inf
    for i, child in enumerate(children):
        value = alpha_beta(
            child, alpha, beta, not maximizing, evaluated, pruned, trace
        )
        if maximizing:
            best = max(best, value)
            if best > alpha:
                alpha = best
                trace(f"{name}: alpha updated to {alpha}")
        else:
            best = min(best, value)
            if best < beta:
                beta = best
                trace(f"{name}: beta updated to {beta}")
        if alpha >= beta and i + 1 < len(children):
            skipped = [leaf for rest in children[i + 1:] for leaf in leaves(rest)]
            pruned.extend(skipped)
            trace(f"{name}: alpha >= beta, prune leaves {skipped}")
            break

    trace(f"{name} ({'MAX' if maximizing else 'MIN'}) returns {best}")
    return best


def minimax(node, maximizing):
    if isinstance(node, int):
        return node
    choose = max if maximizing else min
    return choose(minimax(child, not maximizing) for child in node[1])


if __name__ == "__main__":
    print("Alpha-Beta Pruning")
    print("Leaf values:", leaves(TREE))
    evaluated, pruned = [], []
    value = alpha_beta(TREE, -inf, inf, True, evaluated, pruned)
    print("Optimal minimax value:", value)
    print("Ordinary minimax check:", minimax(TREE, True))
    print("Leaves evaluated:", len(evaluated))
    print("Leaves pruned:", len(pruned))
