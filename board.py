#initial commit
import copy

"""

Variables : the 81 cell (9x9)
Domain: values mn 1-9
Constraints: No duplicate in same row, column or box

B kol bsata, bnshuf eh kol cell mmkn tkono. Bdl ma n-guess 3al fady, neshuf el constraints. 
Zay fkrt el forward check kda. Lw fe value empty, yeb2a 8alat, BACKTRACK

Mbd2yn, ay cell b 0 yeb2a empty. [r][c] heya ashal tri2a ll access


Mhtagen copy ll board. Leh? 3shan el backtrack lama yboz BYMSAH KOLO, fa leh nel3b fel original? kol backtrack leh el original ytsrf feha

el getters wel setters el tohfa, 3ashan tb3n el 'encapsulation' (trauma)

KOL cell 3ndha kam neighbor? 20. 8 rows, 8 columns (8 3shan heya el 9), w 4 fadlen fel box. fa neighbors() hatrg3le SET feha 20 neighbor

lw is_full --> TRUE yeb2a hamdellah 3al salama, el game khalas! 

boxes calculations: row // 3*3 bn round el row ll nearest multiple of 3. rows 0 1 2 haykono row 0, rows 3 4 5 haykono 3
awel box --> mn row 0
tane box --> row 3
w nfs el fekra fel columns. 

"""

class Board:
    def __init__(self, grid):
        self.grid = copy.deepcopy(grid)

    def empty_cells(self):
        cells = []
        for row in range(9):
            for col in range(9):
                if self.grid[row][col] == 0:
                    cells.append((row, col))
        return cells #hena hanrg3 el cells zat nfshm el empty, ARRAY

    def neighbors(self, row, col):
        result = set()
        for i in range(9):
            result.add((row, i))   # nfs row
            result.add((i, col))   # nfs column
        box_row = row // 3 * 3      #bn3ml eh hena? simply, bn-round el row down to the nearest multiple of 3, check comment fo2 3ashan teshufu
        box_col = col // 3 * 3
        for r in range(box_row, box_row + 3):  #range hatdene mn start, lehad NOT INCLUDING el end. lw b3tlha 3,6 hatdene 3 4 5 (el box)
            for c in range(box_col, box_col + 3): #nfs fekrt el rows eli fo2 ^
                result.add((r, c)) # ehna f rows w columns el box, add! (nfs box)
        result.remove((row, col))  # cell mesh neighbor nfsha
        return result #bnrg3 SET ll neighbors

    def is_valid_move(self, row, col, number):
        for (r, c) in self.neighbors(row, col):
            if self.grid[r][c] == number:
                return False
        return True

    def get(self, row, col):
        return self.grid[row][col]

    def set(self, row, col, value):
        self.grid[row][col] = value

    def is_empty(self, row, col):
        return self.grid[row][col] == 0

    def empty_cells(self):
        cells = []
        for row in range(9):
            for col in range(9):
                if self.grid[row][col] == 0:
                    cells.append((row, col))
        return cells

    def is_full(self):
        return len(self.empty_cells()) == 0
