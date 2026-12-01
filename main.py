from ac3 import solve_with_ac3
from backtracking import solve,is_solvable
from board import Board
from generate import generate
import time


from flask import Flask, request, render_template,jsonify
app = Flask(__name__)

@app.route('/')
def index():