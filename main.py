from board import Board
from backtracking import is_solvable, solve
from generate import generate
from ac3 import solve_with_ac3
import time
from ac3 import trace, make_domains, fill_empty_spaces, ac3

from flask import Flask, request, render_template,jsonify
from flask_cors import CORS

DIFFICULTY = {"easy": 30, "medium": 40, "hard": 50}
app = Flask(__name__)
CORS(app)
@app.route("/")
def home():
    return render_template("index.html")
def readg(data):
    if data:
        grid = data.get("board") 
    else: grid =None
    if not isinstance(grid, list) or len(grid) != 9 or not all(len(row) == 9 for row in grid):
        return None
    return grid

@app.route("/generate")
def gen_puzzle():
    level = request.args.get("difficulty")
    if level not in DIFFICULTY:
        return jsonify({"error": "Invalid difficulty level"}), 400
    start = time.perf_counter()
    board = generate(DIFFICULTY[level])
    return jsonify({"board": board.grid, "time": time.perf_counter() - start})
@app.route("/solving",methods=["POST"])
def checkIFcorrect():
    data = readg(request.get_json())
    if data is None:
        return jsonify({"error": "Invalid board format"}), 400
    board = Board(data)
    return jsonify({"solvable": is_solvable(board)})

@app.route("/aiSolve",methods=["POST"])
def aiSolve():
    data = readg(request.get_json())
    if data is None:
        return jsonify({"error": "Invalid board format"}), 400
    board = Board(data)
    if not is_solvable(board):
        return jsonify({"error": "Unsolvable board"}), 400
    log =[]
    timest = time.perf_counter()
    solve_with_ac3(board, log)
    after_ac3 = [row[:] for row in board.grid]
    ac3_time = time.perf_counter() - timest
    solve(board)
    total_time = time.perf_counter() - timest


    return jsonify({
        "solved": board.is_full(),
        "after_ac3": after_ac3,
        "solution": board.grid,
        "log": log,
        "ac3_time": ac3_time,
        "total_time": total_time
    })
@app.route("/showTheDomains",methods=["POST"])
def showd():
    data = readg(request.get_json())
    if data is None:
        return jsonify({"error": "Invalid board format"}), 400
    orig = [row[:] for row in data]
    board = Board(data)
    if not is_solvable(board):
        return jsonify({"error": "Unsolvable board"}), 400
    steps = trace(board)
    full = board.is_full()
    backtracked = False
    if not full:
        bt_steps, backtracked = trace_backtrack(board.grid, orig)
        steps.extend(bt_steps)
    else:
        steps.append({
            "title": "solved",
            "domains": [[board.grid[i][j]] for i in range(9) for j in range(9)],
            "assigned": [[i, j] for i in range(9) for j in range(9) if not orig[i][j]],
            "changed": [],
            "source": []
        })
    return jsonify({"steps": steps, "full": full, "backtracked": backtracked})
def trace_backtrack(board, orig, cap=500):
    g = [row[:] for row in board]
    steps = []
    def filled():
        return [[i, j] for i in range(9) for j in range(9) if g[i][j] and not orig[i][j]]
    def valid(r,c,n):
        for i in range(9):
            if g[r][i] == n or g[i][c] == n:
                return False
        r0,c0 = 3*(r//3),3*(c//3)
        for i in range(3):
            for j in range(3):
                if g[r0+i][c0+j] == n:
                    return False
        return True
    def snap(title,r,c):
        if len(steps)>=cap:
            return
        arr=[]
        for i in range(9):
            for j in range(9):
                if g[i][j]:
                    arr.append([g[i][j]])
                else:
                    arr.append([n for n in range(1 , 10) if valid(i,j,n)])
        steps.append({
            "title":title,
            "domains":arr,
            "assigned":filled(),
            "changed":[r,c],
            "source":[]
        })
    def search():
        p = None
        for i in range(9):
            for j in range(9):
                if g[i][j]==0:
                    p = (i,j)
                    break
            if p:
                break
        if p is None:
            return True
        r,c = p
        for n in range(1,10):
            if valid(r,c,n):
                g[r][c] = n
                snap("assign",r,c)
                if search():
                    return True
                g[r][c] = 0
                snap("unassign",r,c)
        return False
    ok = search()
    if ok:
        steps.append({
           "title": "backtracking finished",
            "domains": [[g[i][j]] for i in range(9) for j in range(9)],
            "assigned": filled(),
            "changed": [],
            "source": [] 
        })
    return steps,ok


def final_events(board, cap=3000):
    events = []
    while True:
        domains = make_domains(board)
        if not ac3(board, domains, []):
            break
        before = board.empty_cells()
        changed = fill_empty_spaces(board, domains)
        for r, c in before:
            if board.get(r, c) != 0:
                events.append({"type": "set", "row": r, "col": c,
                               "value": board.get(r, c), "by": "ac3"})
        if not changed:
            break

    def add(kind, r, c, n):
        if len(events) < cap:
            events.append({"type": kind, "row": r, "col": c, "value": n, "by": "bt"})

    def search():
        empty = board.empty_cells()
        if len(empty) == 0:
            return True
        r, c = empty[0]
        for n in range(1, 10):
            if board.is_valid_move(r, c, n):
                board.set(r, c, n)
                add("set", r, c, n)
                if search():
                    return True
                board.set(r, c, 0)
                add("unset", r, c, n)
        return False

    search()
    return events

@app.route("/finalChanges", methods=["POST"])
def finalChanges():
    data = readg(request.get_json())
    if data is None:
        return jsonify({"error": "Invalid board format"}), 400
    board = Board(data)
    if not is_solvable(board):
        return jsonify({"error": "Unsolvable board"}), 400
    start = time.perf_counter()
    events = final_events(board)
    return jsonify({"events": events, "solution": board.grid,
                    "time": time.perf_counter() - start})


if __name__ == "__main__":
    app.run(port=5000, debug=True)