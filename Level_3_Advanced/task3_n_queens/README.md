# Task 3: N-Queens Problem (Backtracking)

Solves the classic $N$-Queens problem by placing $N$ queens on an $N \times N$ 2D chessboard (`Q` and `.`) so no two queens attack each other horizontally, vertically, or diagonally.

## How Backtracking Works Here

1. **Row-by-Row Placement:** Places one queen per row starting at row `0`, guaranteeing no horizontal conflicts.
2. **$O(1)$ Constraint Tracking:** Instead of rescanning the 2D board on every cell, three sets track occupied threats in constant time:
   - `cols` (`col`) — column conflicts
   - `diag_left` (`row - col`) — top-left to bottom-right diagonal conflicts
   - `diag_right` (`row + col`) — top-right to bottom-left diagonal conflicts
   *(A standalone `is_safe(board, row, col)` helper is also provided for explicit board scanning.)*
3. **Backtrack Step:** If a row has no safe column, the solver removes the previous queen (`board[row][col] = "."`), discards its set entries, and tries the next column.

## Complexity

- **Time Complexity:** $O(N!)$ worst-case search space (pruned heavily by diagonal/column constraints).
- **Space Complexity:** $O(N)$ recursion stack + tracking sets ($O(N^2)$ per saved board configuration).

## How to Run

### Interactive Chessboard GUI (Default)
```bash
python Level_3_Advanced/task3_n_queens/n_queens.py
```

### Command-Line Mode (`--cli`)
```bash
python Level_3_Advanced/task3_n_queens/n_queens.py --cli
python Level_3_Advanced/task3_n_queens/n_queens.py --cli --n 4
```
