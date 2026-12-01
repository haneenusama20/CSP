const board = Array.from({ length: 9 }, () => Array(9).fill(0));
const boardDiv = document.querySelector(".board");

const arcl = document.querySelector(".arc-log");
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
    });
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
document.getElementById("clear").addEventListener("click", () => {
    loadAboard(Array.from({ length: 9 }, () => Array(9).fill(0)));
    arcl.innerHTML = "";
    addst("");
    addtime("");
})

document.getElementById("generate").addEventListener("click", async () => {
    const level = document.getElementById("difficulty").value;
    const res = await fetch("http://localhost:5000/generate?difficulty=" + level);
    const data = await res.json();
    arcl.innerHTML = "";
    loadAboard(data.board);
    addst("puzzle generated");
    addtime(data.time.toFixed(4) + "s");
});

document.getElementById("solve").addEventListener("click", async () => {
    const res = await fetch("http://localhost:5000/aiSolve", {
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