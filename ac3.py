from backtracking import solve


"""

Fel revise, hayfr2 m3aya law length 1 bs. Leh? fekrt el sudoku en no duplicates f r,c,b 
Fa bel tale lw fe cell feha value WAHDA bas, lazm at2kd en eli osadha fe value tanya leha
Y3ne, lw y 3ndha value wahda x maynf3sh takhodha. lw y 3ndha aktr mn value, 3ady x takhod el value eli heya 3yzah w y leha options tanya

"""



def make_domains(board):
    domains = {}
    for row in range(9):
        for col in range(9):
            number = board.get(row, col)
            if number == 0:
                domains[(row, col)] = {1, 2, 3, 4, 5, 6, 7, 8, 9}
            else:
                domains[(row, col)] = {number}
    return domains



def fill_empty_spaces(board, domains):
    changed = False
    for row in range(9):
        for col in range(9):
            if board.get(row, col) == 0 and len(domains[(row, col)]) == 1:
                for value in domains[(row, col)]:
                    board.set(row, col, value)
                changed = True
    return changed



def revise(domains, x, y):   #revise bt2ol hal hsl change wala la
    if len(domains[y]) == 1:  
        for value in domains[y]: #hangeb el rkm el wahed eli f y
            if value in domains[x]: #hal hwa f domain el x?
                domains[x].remove(value) #lw f domain el x, nshelo w neb3t True : hsl change
                return True
    return False


def ac3(board, domains, log, snaps=None):
    
    queue = [] #el queue el 3azem
    for row in range(9):    #el for loop hattsrf en A --> B w B ---> A
        for col in range(9):
            for neighbor in board.neighbors(row, col):
                queue.append(((row, col), neighbor))

    while len(queue) > 0:
        x, y = queue.pop(0)
        old=set(domains[x])
        if revise(domains, x, y):
            rem = old-domains[x]
            text = "Revise " + str(x) + " <- " + str(y) + ": removed " + str(sorted(rem)) + ", domain " + str(x) + " = " + str(sorted(domains[x]))
            log.append(text)

            if len(domains[x]) == 0:  #lw empty, no solution
                return False
            if snaps is not None:
                snaps.append({
                    "title": text,
                    "domains": [sorted(domains[(r, c)]) for r in range(9) for c in range(9)],
                    "changed": [x[0], x[1]],
                    "source": [y[0], y[1]],
                    "assigned": []
                })
            #hena fekrt en lw A --> B w A etghyrt fa lazm n check B-->A w C --> A
            row, col = x
            for neighbor in board.neighbors(row, col):
                queue.append((neighbor, x))

    return True

def solve_with_ac3(board, log):
    while True:
        domains = make_domains(board)      #domains gdida
        if not ac3(board, domains, log):
            return False                   #no solution
        if not fill_empty_spaces(board, domains):
            break                          #nothing new, stop
    return board.is_full()


def solve_full(board, log):
    solve_with_ac3(board, log)   #AC3 hatmla
    return solve(board)          #backtrack hatkml 

def trace(board):
    steps = []
    first = make_domains(board)
    steps.append({
        "title": "Initial domains",
        "domains": [sorted(first[(row, col)]) for row in range(9) for col in range(9)],
        "changed": [],
        "source": [],
        "assigned": []
    })
    count = 0
    while True:
        domains = make_domains(board)
        log = []
        snaps = []
        if not ac3(board, domains, log, snaps):
            break
        count += 1
        empBFR = board.empty_cells()
        changed = fill_empty_spaces(board, domains)
        if not changed and count > 1:
            break
        assignd = [[row, col, board.get(row, col)] for row, col in empBFR if board.get(row, col) != 0]
        for s in snaps:
            s["title"] = "Round " + str(count) + ": " + s["title"]
        steps.extend(snaps)
        steps.append({
            "title": "Round " + str(count) + ": assigned " + str(len(assignd)) + " cells",
            "domains": [sorted(domains[(row, col)]) for row in range(9) for col in range(9)],
            "changed": [],
            "source": [],
            "assigned": assignd
        })
        if not changed or board.is_full():
            break
    return steps