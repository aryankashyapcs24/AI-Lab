"""Find an 8-puzzle path with bounded depth-first search."""

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
START = (1, 2, 3, 4, 0, 6, 7, 5, 8)


def parity(board):
    tiles = [tile for tile in board if tile]
    return sum(a > b for i, a in enumerate(tiles) for b in tiles[i + 1:]) % 2


def moves(board):
    blank = board.index(0)
    row, col = divmod(blank, 3)
    for name, dr, dc in (
        ("Down", 1, 0), ("Right", 0, 1), ("Up", -1, 0), ("Left", 0, -1)
    ):
        r, c = row + dr, col + dc
        if 0 <= r < 3 and 0 <= c < 3:
            target = 3 * r + c
            next_board = list(board)
            next_board[blank], next_board[target] = next_board[target], 0
            yield name, tuple(next_board)


def solve(start, goal, max_depth):
    if sorted(start) != list(range(9)) or sorted(goal) != list(range(9)):
        raise ValueError("Each state must contain the tiles 0 through 8.")
    if max_depth < 0:
        raise ValueError("The depth bound must be nonnegative.")
    if parity(start) != parity(goal):
        return None, "Unsolvable: initial and goal inversion parity differ."

    path = [("Start", start)]
    active = {start}

    def visit(board, remaining):
        if board == goal:
            return True
        if remaining:
            for action, neighbor in moves(board):
                if neighbor not in active:
                    path.append((action, neighbor))
                    active.add(neighbor)
                    if visit(neighbor, remaining - 1):
                        return True
                    active.remove(neighbor)
                    path.pop()
        return False

    if visit(start, max_depth):
        return path, "Goal reached."
    return None, "No solution found within the depth limit."


def main():
    depth = 8
    path, result = solve(START, GOAL, depth)
    print(f"8-puzzle DFS (depth bound {depth}, 0 = blank)")
    print(result)
    if path:
        for i, (action, board) in enumerate(path):
            print(f"Step {i}: {action}")
            for j in (0, 3, 6):
                print(*board[j:j + 3])
        print("Moves:", len(path) - 1)


if __name__ == "__main__":
    main()
