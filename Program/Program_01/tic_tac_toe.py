"""Play Tic-Tac-Toe against a rule-based computer."""

LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)
CORNERS = (0, 2, 6, 8)


def wins(board, mark):
    return any(all(board[i] == mark for i in line) for line in LINES)


def winning_move(board, mark):
    for line in LINES:
        values = [board[i] for i in line]
        if values.count(mark) == 2 and "." in values:
            return line[values.index(".")]
    return None


def computer_move(board):
    for mark in ("O", "X"):
        move = winning_move(board, mark)
        if move is not None:
            return move

    if board.count(".") == 9:
        return 0
    if board[4] == ".":
        return 4

    # Opposite human corners can create a fork against the center.
    if board[4] == "O" and (
        board[0] == board[8] == "X" or board[2] == board[6] == "X"
    ):
        for edge in (1, 3, 5, 7):
            if board[edge] == ".":
                return edge

    for i in CORNERS:
        if board[i] == "X" and board[8 - i] == ".":
            return 8 - i
    for i in CORNERS:
        if board[i] == ".":
            return i
    return board.index(".")


def show(board):
    for start in (0, 3, 6):
        print(" | ".join(board[start:start + 3]))
    print()


def main():
    board = ["."] * 9
    first = ""
    while first not in ("human", "computer"):
        first = input("Who plays first (human/computer)? ").strip().lower()
        if first not in ("human", "computer"):
            print("Enter human or computer.")
    turn = "X" if first == "human" else "O"
    show(list("123456789"))
    for _ in range(9):
        if turn == "X":
            while True:
                raw = input("Choose a position (1-9): ").strip()
                if raw in "123456789" and len(raw) == 1:
                    move = int(raw) - 1
                    if board[move] == ".":
                        break
                print("Invalid move. Choose an unoccupied position from 1 to 9.")
        else:
            move = computer_move(board)
        board[move] = turn
        player = "Human" if turn == "X" else "Computer"
        print(f"{player} places {turn} at position {move + 1}.")
        show(board)
        if wins(board, turn):
            print(f"{player} wins.")
            return
        turn = "O" if turn == "X" else "X"
    print("Draw.")


if __name__ == "__main__":
    main()
