def create_board(n: int) -> list[list[str]]:
    if n < 1:
        raise ValueError("Board size N must be a positive integer.")
    return [["." for _ in range(n)] for _ in range(n)]

def is_safe(board: list[list[str]], row: int, col: int) -> bool:
    n = len(board)
    for r in range(row):
        if board[r][col] == "Q":
            return False
    for r, c in zip(range(row - 1, -1, -1), range(col - 1, -1, -1)):
        if board[r][c] == "Q":
            return False
    for r, c in zip(range(row - 1, -1, -1), range(col + 1, n)):
        if board[r][c] == "Q":
            return False
    return True

def solve_n_queens(n: int) -> list[list[list[str]]]:
    board = create_board(n)
    solutions: list[list[list[str]]] = []
    cols: set[int] = set()
    diag_left: set[int] = set()
    diag_right: set[int] = set()

    def backtrack(row: int) -> None:
        if row == n:
            solutions.append([line[:] for line in board])
            return
        for col in range(n):
            if col in cols or (row - col) in diag_left or (row + col) in diag_right:
                continue
            board[row][col] = "Q"
            cols.add(col)
            diag_left.add(row - col)
            diag_right.add(row + col)
            backtrack(row + 1)
            board[row][col] = "."
            cols.remove(col)
            diag_left.remove(row - col)
            diag_right.remove(row + col)

    backtrack(0)
    return solutions

def format_board(board: list[list[str]]) -> str:
    return "\n".join(" ".join(row) for row in board)
