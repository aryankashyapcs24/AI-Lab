"""Use simulated annealing to solve the observation's 8-Queens board."""
from itertools import combinations
from math import exp
from random import Random

INITIAL = tuple(range(1, 9))
TEMPERATURE = 4.0
COOLING = 0.996


def conflicts(rows):
    return sum(
        row1 == row2 or abs(row1 - row2) == col2 - col1
        for (col1, row1), (col2, row2) in combinations(enumerate(rows), 2)
    )


def anneal(initial, attempts=20, seed=23):
    rng = Random(seed)
    best, best_cost = initial, conflicts(initial)
    for attempt in range(1, attempts + 1):
        rows, cost = initial, conflicts(initial)
        temperature = TEMPERATURE
        while cost and temperature > 0.002:
            col = rng.randrange(len(rows))
            row = rng.randrange(1, len(rows))
            if row >= rows[col]:
                row += 1
            candidate = rows[:col] + (row,) + rows[col + 1:]
            new_cost = conflicts(candidate)
            delta = new_cost - cost
            if delta <= 0 or rng.random() < exp(-delta / temperature):
                rows, cost = candidate, new_cost
                if cost < best_cost:
                    best, best_cost = rows, cost
            temperature *= COOLING
        if cost == 0:
            return rows, attempt
    return best, attempts


if __name__ == "__main__":
    print("Initial state:", list(INITIAL))
    print("Initial cost:", conflicts(INITIAL))
    print(f"Temperature: {TEMPERATURE}, cooling rate: {COOLING}")
    rows, attempts = anneal(INITIAL)
    cost = conflicts(rows)
    print("Attempts:", attempts)
    print("Final state:", list(rows))
    print("Final cost:", cost)
    print("Solution found." if cost == 0 else "Annealing limit reached.")
    for row in range(1, 9):
        print(" ".join("Q" if queen == row else "." for queen in rows))
