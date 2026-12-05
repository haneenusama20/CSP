const board = Array.from({ length: 9 }, () => Array(9).fill(0));
const boardDiv = document.querySelector(".board");
const dboard = document.querySelector(".domainboard");
let lastPuzzle = null;
let steps = [];
let stepIndex = 0;
let stepsFull = false;
let play=null
let finalPlay = null;

const arcl = document.querySelector(".arc-log");
for(let i = 0; i < 81; i++) {
    const d = document.createElement("div");
    d.classList.add("dcell");
    dboard.appendChild(d);
}
for(let r = 0; r < 9; r++) {
    for(let c = 0; c < 9; c++) {
        const cell = document.createElement("input");
        cell.classList.add("cell");
        cell.maxLength = 1;
        cell.dataset.row = r;
        cell.dataset.col = c;
        cell.addEventListener("input", () => {
            const value = parseInt(cell.value);
            if(value >= 1 && value <= 9) {
                board[r][c] = value;
            } else {
                board[r][c] = 0;
                cell.value = "";
            }
            addst(conflict() == 1? "rule broken":"nothing broken")
        });
        boardDiv.appendChild(cell);
    }
}
function loadAboard(grid){
    document.querySelectorAll(".cell").forEach(cell => {
        const r = +cell.dataset.row, c = +cell.dataset.col;
        board[r][c] = grid[r][c];
        cell.value = grid[r][c] === 0 ? "" : grid[r][c];
        cell.readOnly = grid[r][c] !== 0;
        cell.classList.toggle("given", grid[r][c] !== 0);
        cell.classList.remove("ac3val", "btval");
    });
    conflict();
}

function addL(text){
    const l = document.createElement("p");
    l.innerText = text;
    arcl.appendChild(l);
    arcl.scrollTop = arcl.scrollHeight;
}
function addst(st){
document.querySelector(".status").textContent = `status: ${st}`;

}
function addtime(tm){
    document.querySelector(".time").textContent = `time: ${tm}`;
}
function backToBoard(){
    clearInterval(finalPlay);
    dboard.style.display = "none";
    boardDiv.style.display = "";
    document.getElementById("prevD").hidden = true;
    document.getElementById("nextD").hidden = true;
    document.getElementById("showD").textContent = "Show Domains";
    
    clearInterval(play);
    play = null;
    document.getElementById("playD").hidden=true;
}
function showStep(){
    const s = steps[stepIndex];
    const cells = dboard.children;
    for(let i = 0; i < 81; i++) {
        const dom = s.domains[i];
        const d = cells[i];
        d.innerHTML = "";
        d.classList.remove("newval", "chg", "src");
        d.classList.toggle("solved", dom.length === 1);
        if(dom.length === 1) {
            d.textContent = dom[0];
        } else {
            for(let v = 1; v <= 9; v++) {
                const span = document.createElement("span");
                span.textContent = dom.includes(v) ? v : "";
                d.appendChild(span);
            }
        }
    }
    s.assigned.forEach(a => {
        cells[a[0] * 9 + a[1]].classList.add("newval");
    });
    if(s.changed.length) {
        cells[s.changed[0] * 9 + s.changed[1]].classList.add("chg");
    }
    if(s.source.length) {
        cells[s.source[0] * 9 + s.source[1]].classList.add("src");
    }
    arcl.innerHTML = "";
    for(let k = Math.max(0, stepIndex - 40); k <= stepIndex; k++) {
        addL(steps[k].title);
    }
    let msg = "step " + stepIndex + " of " + (steps.length - 1);
    if(stepIndex === steps.length - 1) {
        msg += stepsFull ;
    }
    addst(msg);
}
document.getElementById("clear").addEventListener("click", () => {
    backToBoard();
    lastPuzzle = null;
    loadAboard(Array.from({ length: 9 }, () => Array(9).fill(0)));
    arcl.innerHTML = "";
    addst("");
    addtime("");
})

document.getElementById("generate").addEventListener("click", async () => {
    backToBoard();
    lastPuzzle = null;
    const level = document.getElementById("difficulty").value;
    const res = await fetch("/generate?difficulty=" + level);
    const data = await res.json();
    arcl.innerHTML = "";
    loadAboard(data.board);
    addst("puzzle generated");
    addtime(data.time.toFixed(4) + "s");
});

document.getElementById("solve").addEventListener("click", async () => {
    backToBoard();
    lastPuzzle = board.map(row => row.slice());
    const res = await fetch("/aiSolve", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({board: board})
    });
    const data = await res.json();
    if(data.error) {
        addst(data.error);
        return;
    }
    arcl.innerHTML = "";
    addst("solving...");
    let i = 0;
    const replay = setInterval(() => {
        if(i >= data.log.length || i >= 300) {
            clearInterval(replay);
            loadAboard(data.solution);
            addst(data.solved ? "solved" : "not solved");
            addtime("AC-3 " + data.ac3_time.toFixed(4) + "s, total " + data.total_time.toFixed(4) + "s");
            return;
        }
        addL(data.log[i]);
        i++;
    }, 20);
});

document.getElementById("showD").addEventListener("click", async () => {
    if(dboard.style.display === "grid") {
        backToBoard();
        return;
    }
    const res = await fetch("/showTheDomains", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({board: lastPuzzle || board})
    });
    const data = await res.json();
    if(data.error) {
        addst(data.error);
        return;
    }
    steps = data.steps;
    stepsFull = data.full;
    stepIndex = 0;
    boardDiv.style.display = "none";
    dboard.style.display = "grid";
    stepsBacktracked = data.backtracked;
    document.getElementById("prevD").hidden = false;
    document.getElementById("nextD").hidden = false;
    document.getElementById("playD").hidden = false;
    document.getElementById("showD").textContent = "Back to Board";
    showStep();
});
document.getElementById("nextD").addEventListener("click", () => {
    if(stepIndex < steps.length - 1) {
        stepIndex++;
        showStep();
    }
});
document.getElementById("prevD").addEventListener("click", () => {
    if(stepIndex > 0) {
        stepIndex--;
        showStep();
    }
});

document.getElementById("playD").addEventListener("click", () => {
    if(play) {
        clearInterval(play);
        play = null;
        replayturn;
    }
    play = setInterval(() => {
        if(stepIndex >= steps.length - 1) {
            clearInterval(play);
            play = null;
            return;
        }
        stepIndex++;
        showStep();
    }, 150);
});

function conflict(){
    let conflict = 0;
    document.querySelectorAll(".cell").forEach((cell) => {
        const r = +cell.dataset.row,c=+cell.dataset.col;
        const val = board[r][c];
        let f = false;
        if(val!=0){
            for(let i = 0 ; i <9;i++){
                        if(i!==c && board[r][i]===val){
                            f = true;
                        }
                        if(i!==r && board[i][c]===val){
                            f = true;
                        }
                    }
                const br = Math.floor(r/3)*3, bc = Math.floor(c/3)*3;
                for(let i = br; i < br+3;i++){
                    for(let j = bc; j < bc+3;j++){
                        if((i!==r || j!==c) && board[i][j]===val){
                            f = true;
                        }
                    }
                }
                }
            cell.classList.toggle("rulebroke",f);
            if(f) conflict = 1;

    });
    return conflict;
}

document.getElementById("finalD").addEventListener("click", async () => {
    backToBoard();
    const puzzle = (lastPuzzle || board).map(row => row.slice());
    lastPuzzle = puzzle;
    const res = await fetch("/finalChanges", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({board: puzzle})
    });
    const data = await res.json();
    if(data.error) {
        addst(data.error);
        return;
    }
    loadAboard(puzzle);         
    arcl.innerHTML = "";
    addst("solving...");
    let i = 0;
    finalPlay = setInterval(() => {
        if(i >= data.events.length) {
            clearInterval(finalPlay);
            loadAboard(data.solution);
            addst("solved");
            addtime(data.time.toFixed(4) + "s");
            return;
        }
        const e = data.events[i];
        const cell = boardDiv.children[e.row * 9 + e.col];
        if(e.type === "set") {
            cell.value = e.value;
            board[e.row][e.col] = e.value;
            cell.classList.add(e.by === "ac3" ? "ac3val" : "btval");
            addL((e.by === "ac3" ? "AC-3 final: " : "Try: ") + "(" + e.row + "," + e.col + ") = " + e.value);
        } else {
            cell.value = "";
            board[e.row][e.col] = 0;
            cell.classList.remove("ac3val", "btval");
            addL("Backtrack: remove " + e.value + " from (" + e.row + "," + e.col + ")");
        }
        i++;
    }, 60);
});