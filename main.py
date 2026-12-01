from board import Board
from backtracking import is_solvable, solve
from generate import generate
from ac3 import solve_with_ac3
import time
from ac3 import  trace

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
    board = Board(data)
    if not is_solvable(board):
        return jsonify({"error": "Unsolvable board"}), 400
    steps = trace(board)
    return jsonify({"steps":steps,"full":board.is_full()})    

if __name__ == "__main__":
    app.run(port=5000, debug=True)