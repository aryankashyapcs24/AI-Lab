"""A* on the notebook graph, with an independent cost check."""
from heapq import heappop, heappush
from math import inf

# The notebook leaves b-e unlabeled. Weight 8 ties its recorded g(e)=12.
EDGES = (
    ("a", "b", 4), ("a", "c", 3), ("b", "f", 5), ("b", "e", 8),
    ("c", "d", 7), ("c", "e", 10), ("d", "e", 2),
    ("e", "z", 5), ("f", "z", 16),
)
H = {"a": 14, "b": 12, "c": 11, "d": 6, "e": 4, "f": 11, "z": 0}


def make_graph(edges):
    graph = {}
    for a, b, weight in edges:
        graph.setdefault(a, {})[b] = weight
        graph.setdefault(b, {})[a] = weight
    return graph


def a_star(graph, heuristic, start, goal, trace=print):
    frontier = [(heuristic[start], 0, start)]
    best, parent = {start: 0}, {start: None}
    consistent = heuristic[goal] == 0 and all(
        heuristic[node] <= weight + heuristic[neighbor]
        for node in graph for neighbor, weight in graph[node].items()
    )
    if not consistent:
        trace("Heuristic is inconsistent. Continuing after reaching the goal.")
    while frontier:
        estimate, negative_cost, node = heappop(frontier)
        cost = -negative_cost
        if cost != best[node]:
            continue
        trace(f"Expand {node}: g={cost}, h={heuristic[node]}, f={estimate}")
        if node == goal and consistent:
            break
        for neighbor, weight in graph.get(node, {}).items():
            updated = cost + weight
            if updated < best.get(neighbor, inf):
                best[neighbor], parent[neighbor] = updated, node
                score = updated + heuristic[neighbor]
                trace(f"  Queue {neighbor}: g={updated}, "
                      f"h={heuristic[neighbor]}, f={score}")
                heappush(frontier, (score, -updated, neighbor))
    if goal not in best:
        return [], inf
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1], best[goal]


def shortest_cost(graph, start, goal):
    # Exhaustively compare all simple paths on this small graph.
    def walk(node, active):
        if node == goal:
            return 0
        return min(
            (weight + walk(n, active | {n})
             for n, weight in graph.get(node, {}).items() if n not in active),
            default=inf,
        )

    return walk(start, {start})


if __name__ == "__main__":
    print("A* search from a to z (assumed weight b-e = 8)")
    graph = make_graph(EDGES)
    path, cost = a_star(graph, H, "a", "z")
    print("Path:", " -> ".join(path))
    print("Total cost:", cost)
    print("Exhaustive shortest-path check:", shortest_cost(graph, "a", "z"))
