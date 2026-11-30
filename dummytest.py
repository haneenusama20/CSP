from board import Board
from backtracking import is_solvable
from generate import generate
from ac3 import solve_full

grid = [
    [7,9,0,0,1,3,6,0,0],
    [4,0,0,0,7,0,3,0,0],
    [1,0,0,2,4,0,9,7,5],
    [5,0,0,6,0,0,2,0,7],
    [0,7,0,0,0,1,8,0,0],
    [8,0,6,9,2,0,5,0,0],
    [6,0,1,0,0,2,0,5,3],
    [3,0,0,0,0,0,4,0,9],
    [0,2,4,0,3,5,0,0,0],
]

# test 1: the PDF puzzle is solvable (expect True)
print("test 1:", is_solvable(Board(grid)))

# test 2: put a second 7 in the first row (expect False)
bad_grid = [row[:] for row in grid]
bad_grid[0][2] = 7
print("test 2:", is_solvable(Board(bad_grid)))

# test 3: a generated puzzle is solvable (expect True)
puzzle = generate(45)
print("test 3:", is_solvable(puzzle))

# test 4: solve_full solves the PDF puzzle (expect True, no zeros)
board = Board(grid)
log = []
print("test 4:", solve_full(board, log))
print("empty cells left:", len(board.empty_cells()))   # expect 0
print("log lines:", len(log))

# test 5: the original grid was not changed (expect 0 at row 0, col 2)
print("test 5:", grid[0][2])