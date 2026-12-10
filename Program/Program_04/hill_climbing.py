"""Solve N-Queens by steepest descent with random restarts."""
from random import Random


def conflicts(rows):
    return sum(
        rows[a] == rows[b] or abs(rows[a] - rows[b]) == b - a
        for a in range(len(rows)) for b in range(a + 1, len(rows))
    )


def neighbors(rows):
    for col, current_row in enumerate(rows):
        for row in range(len(rows)):
            if row != current_row:
                yield rows[:col] + [row] + rows[col + 1:]


def solve(n, attempts=100, seed=42):
    if n < 1 or attempts < 1:
        raise ValueError("Board size and attempt count must be positive.")
    rng = Random(seed)
    best = None
    for attempt in range(1, attempts + 1):
        rows = [rng.randrange(n) for _ in range(n)]
        cost = conflicts(rows)
        while cost:
            candidate = min(neighbors(rows), key=conflicts)
            candidate_cost = conflicts(candidate)
            if candidate_cost >= cost:
                break
            rows, cost = candidate, candidate_cost
        if cost == 0:
            return rows, cost, attempt
        if best is None or cost < best[1]:
            best = rows, cost, attempt
    return best[0], best[1], attempts


if __name__ == "__main__":
    n = 8
    rows, cost, attempts = solve(n)
    print("Number of queens:", n)
    print("Attempts:", attempts)
    print("Rows by column (1-based):", [r + 1 for r in rows])
    print("Final heuristic:", cost)
    print("Solution found." if cost == 0 else "Restart limit reached.")
    for r in range(n):
        print(" ".join("Q" if queen == r else "." for queen in rows))
