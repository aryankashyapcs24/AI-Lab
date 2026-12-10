"""Separate visit order from the solution path in IDDFS."""

GRAPH = {
    "A": ("B", "C"), "B": ("D", "E"), "C": ("F", "G"),
    "D": ("H",), "E": ("I",), "G": ("J",),
    "F": (), "H": (), "I": (), "J": (),
}


def depth_limited(graph, node, goal, limit, path, visited):
    path.append(node)
    visited.append(node)
    if node == goal:
        return path.copy()
    if limit:
        for neighbor in graph.get(node, ()):
            if neighbor not in path:
                result = depth_limited(
                    graph, neighbor, goal, limit - 1, path, visited
                )
                if result is not None:
                    return result
    path.pop()
    return None


def search(graph, start, goal, max_depth):
    for limit in range(max_depth + 1):
        visited = []
        path = depth_limited(graph, start, goal, limit, [], visited)
        yield limit, visited, path
        if path is not None:
            break


def main():
    print("Iterative deepening DFS from A to G")
    for limit, visited, path in search(GRAPH, "A", "G", len(GRAPH) - 1):
        print(f"Depth limit {limit}: {' -> '.join(visited)}")
        print("Goal found." if path else "Goal not found at this limit.")
        if path:
            print("Goal depth:", len(path) - 1)
            print("Solution path:", " -> ".join(path))
            return
    print("No path found.")


if __name__ == "__main__":
    main()
