from board import Board #ll test bas, remove fel akher

def solve(board): #hena hanb3t el copy, mesh el original
    empty = board.empty_cells()
    if len(empty) == 0:
        return True             #solved, BYE!

    row, col = empty[0]                  #nakhod awel empty cell, yala bina


    #nrkz, hena lw false, hathot el value b 0 (el value kda fashlt fa nerg3ha empty), w hatgr3 l loop el cell el akhera eli nadt el solve
    for number in range(1, 10):          #as said, range btkhod mn start lehad end-1 y3ne mn 1 le 9
        if board.is_valid_move(row, col, number):
            board.set(row, col, number)  
            if solve(board):             #hatenaha, ngrb n solve el ba2y?
                return True
            board.set(row, col, 0)       #nope, undo, hotaha tane b zero

    return False                         #kolo fashal, false


def is_solvable(board):
    
    for row in range(9): #check el arkam eli ALREADY 3al board
        for col in range(9):
            number = board.get(row, col)
            if number != 0:
                board.set(row, col, 0)              
                valid = board.is_valid_move(row, col, number)
                board.set(row, col, number)        #bakhodha, b check lw valid, w ahotaha tane mknha
                if not valid:
                    return False

    #ngrb n-solve copy, hanseb el original f 7alha
    copy_of_board = Board(board.grid)
    return solve(copy_of_board)


