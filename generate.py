import random
from board import Board
from backtracking import solve


"""

B bsata, hanmla awel row, w neb3t el board l solve tkml 7al

B3dha, hanfdl n-empty random cells lehad ma 3add el cells_to_remove nwslo. Voila!

"""


def generate(cells_to_remove):
   
    grid = []
    for i in range(9):
        grid.append([0, 0, 0, 0, 0, 0, 0, 0, 0]) #hanbd2 b empty board
    board = Board(grid)

    numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9] #hanhot b shakl random, mn 1-9 fe awel row
    random.shuffle(numbers)
    for col in range(9):
        board.set(0, col, numbers[col])

    
    solve(board) #solve hatzbt el ba2y

    # han-empty random cells, lehad ma nwsl ll cells_to_remove
    removed = 0
    while removed < cells_to_remove:
        row = random.randint(0, 8)
        col = random.randint(0, 8)
        if board.get(row, col) != 0:
            board.set(row, col, 0)
            removed += 1

    return board