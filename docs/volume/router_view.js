const board = document.querySelector("#tree");
const pen = Pyro.kit(board.getContext("2d"));
const modelChoice = document.querySelector("#router-model");
const startAddress = document.querySelector("#start");
const targetAddress = document.querySelector("#target");
const advance = document.querySelector("#advance");
const status = document.querySelector("#status");
let tickIndex = 0;

const addressName = address => address.toString(2).padStart(3, "0");
for (let address = 0; address < 8; address++) {
  startAddress.add(new Option(addressName(address), address));
  targetAddress.add(new Option(addressName(address), address));
}

function drawTree(replay, offset, title) {
  const {points, parents, traces} = replay;
  const horizontal = Math.max(...points.map(([, y]) => Math.abs(y)));
  const vertical = Math.max(...points.map(([x]) => x));
  const positions = points.map(([x, y]) => [offset - 130 * y / horizontal, 48 + 242 * x / vertical]);
  const trace = traces[Number(startAddress.value)][Number(targetAddress.value)];
  const state = trace[tickIndex];
  const active = index => Boolean(state & (1 << index));
  pen.label(title, offset - 30, 25);
  parents.forEach((parent, offsetIndex) => {
    const child = offsetIndex + 1;
    const lit = active(child);
    pen.line([positions[parent], positions[child]], {w: lit ? 3 : 1, a: lit ? 0.9 : 0.28, seed: child});
  });
  positions.forEach(([x, y], index) => {
    if (index === Number(targetAddress.value) + 7) pen.circle(x, y, 10);
    pen.ball(x, y, active(index) ? 6 : 3);
  });
  const lit = positions.slice(7).map((_, index) => index).filter(index => active(index + 7));
  return lit.length ? lit.map(addressName).join(", ") : "none";
}

globalThis.addEventListener?.('davinci-redraw', () => draw());
function draw() {
  pen.ground(board.width, board.height);
  const replay = modelChoice.value === "school" ? routerSchoolReplay : routerReplay;
  const directional = modelChoice.value === "direction";
  const left = directional ? routerDirectionReplay.directional : replay.hyp;
  const right = directional ? routerDirectionReplay.radial : replay.flat;
  const leftTitle = directional ? "Directional" : "Curved";
  const rightTitle = directional ? "Radial" : "Flat";
  const leftLit = drawTree(left, 160, leftTitle);
  const rightLit = drawTree(right, 480, rightTitle);
  if (!window.DaVinciView?.redrawing) HyperReceiver.sample(()=>[left,right].flatMap(tree=>tree.points.map((_,i)=>(tree.traces[+startAddress.value][+targetAddress.value][tickIndex]>>>i)&1)),
    ()=>[left,right].flatMap((tree,side)=>tree.points.map(([x,y])=>({x,y,z:2*side}))));
  status.textContent = `Tick ${tickIndex}. ${leftTitle} leaves lit: ${leftLit}. ${rightTitle} leaves lit: ${rightLit}.`;
  advance.disabled = tickIndex === left.traces[0][0].length - 1;
}

function restart() {
  tickIndex = 0;
  draw();
}

modelChoice.addEventListener("change", restart);
startAddress.addEventListener("change", restart);
targetAddress.addEventListener("change", restart);
document.querySelector("#restart").addEventListener("click", restart);
advance.addEventListener("click", () => {
  tickIndex++;
  draw();
});
targetAddress.value = "2";
draw();
