"""Level 1 training for a new install, like the native Android app (Dec 27).
The player builds each power-up (Striped bloom, Bouquet, Busy bee, Rainbow flower) with one shown swap, the game pauses
on a speech bubble pointing at the new power-up (what it does, OK), then uses it with one more shown swap; a last tip
says to combine power-ups. Everything but the flowers of the shown match is dimmed (1 s after the board settles), a
hand shows the swap, a note under the board says what to do, other swaps and buttons do nothing. 8 extra moves; the win
check waits for the end of the training. Nothing is recoloured: the game logic draws from its own random numbers, and
during the training they come from fixed seeds (TRAIN_SEEDS, found by scripts/design-training.js), so each next match
appears through normal falling and cascades; if a phone ever plays out differently, an ordinary "Shuffle!" brings it.
Home says "Play Level 1 (Training)". Runs last (edits the final page)."""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parent
path = root.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "TRAINING_PATCH" in src: print("training already applied"); raise SystemExit(0)
seeds = json.loads((root / "data" / "training-seeds.json").read_text()) if (root / "data" / "training-seeds.json").exists() else [1] * 9
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit("patch-training: anchor not found (%d): %s" % (src.count(a), a[:90]))
    src = src.replace(a, b)

# ---- 1. the game logic's own random numbers ----
lines = src.split("\n")
LOGIC = ["refillColor", "hiveHit", "releaseBees", "scatterSpores", "pickBeeTarget", "pickGift", "pickObstacle", "giftTarget",
         "applyGift", "frogPops", "flyBee", "doCombo", "verticalPass", "diagStep", "shuffleBoard", "useMagic"]
FX = ("parts.push", "sparkleAt", "drift.push", "pops.push", "blooms.push", "fxRing", "Math.random() * TAU")
cur = None; changed = 0
for i, l in enumerate(lines):
    m = re.match(r'(?:async\s+)?function\s+(\w+)\s*\(', l)
    if m: cur = m.group(1)
    if cur in LOGIC and not any(k in l for k in FX):
        nl = l.replace("Math.random()", "grand()"); nl = re.sub(r'(?<![\w.])rnd\(', 'grnd(', nl)
        if nl != l: lines[i] = nl; changed += 1
src = "\n".join(lines)
if changed < 15: raise SystemExit("patch-training: only %d random calls moved" % changed)
rep('const randColor = () => palette[rnd(palette.length)];', '''/* TRAINING_PATCH: the game logic's random numbers (fixed seeds during the Level 1 training) */
let gameRng = null;
const grand = () => gameRng ? gameRng() : Math.random(), grnd = n => Math.floor(grand() * n);
const randColor = () => palette[grnd(palette.length)];''')

# ---- 2. the training ----
rep('function startLevel(i, asChallenge = false) {', '''const TRAIN = ["stripe", "wrap", "bee", "bomb"];
let TRAIN_SEEDS = ''' + json.dumps(seeds) + ''';
let trainStep = -1, forcedSwap = null, trainLit = [], trainMade = [], trainShuffles = 0, trainSkips = 0, trainShowAt = 0, trainWhat = null, trainTeach = null;
const training = () => trainStep >= 0;
const trainDue = () => save.unlocked <= 1 && !((save.stars || {})[0] > 0) && !save.trained;
function trainArm(i, ch) { trainStep = -1; forcedSwap = null; trainLit = []; trainMade = []; gameRng = null;
  if (i === 0 && !ch && trainDue()) { trainStep = 0; trainShuffles = 0; trainSkips = 0; gameRng = mulberry(TRAIN_SEEDS[0]); } }
const tKindIs = (k, want) => k === want || (want === "stripe" && /^stripe/.test(k || ""));
const tNormal = (r, c) => { const p = grid[r] && grid[r][c]; return !!p && !p.frozen && !p.shield && p.type === "normal"; };
function tPairs() { const out = []; for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) { if (c + 1 < COLS) out.push([[r, c], [r, c + 1]]); if (r + 1 < ROWS) out.push([[r, c], [r + 1, c]]); }
  const mr = ROWS / 2, mc = COLS / 2; return out.sort((x, y) => (Math.abs(x[0][0] + x[1][0] - 2 * mr) + Math.abs(x[0][1] + x[1][1] - 2 * mc)) - (Math.abs(y[0][0] + y[1][0] - 2 * mr) + Math.abs(y[0][1] + y[1][1] - 2 * mc))); }
function tGroupsIf(a, b) { const pa = grid[a[0]][a[1]], pb = grid[b[0]][b[1]], t = pa.color; pa.color = pb.color; pb.color = t; const gs = findGroups(); pb.color = pa.color; pa.color = t; return gs; }
const tNow = (cells, a, b) => { const seen = new Set(), out = []; for (const x of [...cells.map(x => x[0] === a[0] && x[1] === a[1] ? b : x[0] === b[0] && x[1] === b[1] ? a : x), a, b]) { const k = x[0] * COLS + x[1]; if (!seen.has(k)) { seen.add(k); out.push(x); } } return out; };
const tFind = kd => { for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (grid[r][c] && tKindIs(kind(grid[r][c]), kd)) return [r, c]; return null; };
function trainMove(step) {
  if (step < 0 || step >= 8) return null; const kd = TRAIN[step >> 1];
  if (step % 2 === 0) {
    for (const [a, b] of tPairs()) { if (!tNormal(a[0], a[1]) || !tNormal(b[0], b[1]) || grid[a[0]][a[1]].color === grid[b[0]][b[1]].color) continue;
      const g = tGroupsIf(a, b).find(g => g.cells.some(x => (x[0] === a[0] && x[1] === a[1]) || (x[0] === b[0] && x[1] === b[1])) && tKindIs(decide(g), kd)); if (!g) continue;
      const sel = kd === "bee" ? g.squares.flatMap(s => s.cells || s) : kd === "wrap" ? g.runs.flatMap(r => r.cells) : g.runs.filter(r => r.cells.length >= (kd === "bomb" ? 5 : 4)).flatMap(r => r.cells);
      return [[a, b], tNow(sel.length ? sel : g.cells, a, b)]; }
    return null;
  }
  let pos = null; for (let i = trainMade.length - 1; i >= 0; i--) { const [k, at] = trainMade[i]; if (tKindIs(k, kd) && grid[at[0]][at[1]] && tKindIs(kind(grid[at[0]][at[1]]), kd)) { pos = at; break; } }
  if (!pos) { for (let r = 0; r < ROWS && !pos; r++) for (let c = 0; c < COLS; c++) if (grid[r][c] && tKindIs(kind(grid[r][c]), kd)) { pos = [r, c]; break; } }
  if (!pos) return null; const [r, c] = pos;
  if (kd === "bomb") { const nb = [[r, c + 1], [r, c - 1], [r + 1, c], [r - 1, c]].filter(([y, x]) => tNormal(y, x));
    if (!nb.length) return null; const cnt = col => { let n = 0; eachPiece(p => { if (p.type === "normal" && p.color === col) n++; }); return n; };
    nb.sort((x, y) => cnt(grid[y[0]][y[1]].color) - cnt(grid[x[0]][x[1]].color)); return [[pos, nb[0]], [pos, nb[0]]]; }
  for (const [a, b] of tPairs()) { if (!tNormal(a[0], a[1]) || !tNormal(b[0], b[1]) || grid[a[0]][a[1]].color === grid[b[0]][b[1]].color) continue;
    const g = tGroupsIf(a, b).find(g => g.cells.some(x => x[0] === r && x[1] === c)); if (!g) continue;
    const run = (g.runs.find(rn => rn.cells.some(x => x[0] === r && x[1] === c)) || g).cells; return [[a, b], tNow(run, a, b)]; }
  return null;
}
async function trainShuffleFor() {
  const ps = [], pos = []; eachPiece((p, r, c) => { if (!p.frozen) { ps.push(p); pos.push([r, c]); } });
  for (let t = 0; t < 400; t++) { for (let i = ps.length - 1; i > 0; i--) { const j = grnd(i + 1); [ps[i], ps[j]] = [ps[j], ps[i]]; }
    ps.forEach((p, i) => { const [r, c] = pos[i]; grid[r][c] = p; p.r = r; p.c = c; }); if (!findGroups().length && trainMove(trainStep)) break; }
  ps.forEach(p => moveTween(p, p.r, p.c, 480)); sfx("swap"); await settle();
}
async function trainSetup() {
  forcedSwap = null; trainLit = []; trainWhat = null;
  if (trainStep >= 8) return trainEnd();
  let m = trainMove(trainStep);
  if (!m && trainStep % 2 === 1) { trainSkips++; trainStep++; return trainSetup(); }   // the power-up went off by itself
  for (let g = 0; !m && g < 6; g++) { trainShuffles++; praise("Shuffle!"); await sleep(500); await trainShuffleFor(); m = trainMove(trainStep); }
  if (!m) { trainStep++; return trainSetup(); }
  forcedSwap = m[0]; trainLit = m[1]; trainWhat = trainStep % 2 === 0 ? TRAIN[trainStep >> 1] : "use"; trainShowAt = performance.now() + 1000;
}
async function trainBegin() { if (!training() || forcedSwap) return; busy = true; await trainSetup(); busy = false; lastInput = T(); }
async function trainAfter() {
  const kd = TRAIN[trainStep >> 1];
  if (trainStep % 2 === 0) { let m = null; for (let i = trainMade.length - 1; i >= 0; i--) if (tKindIs(trainMade[i][0], kd)) { m = trainMade[i]; break; }
    if (m) { forcedSwap = null; const at = grid[m[1][0]][m[1][1]] && tKindIs(kind(grid[m[1][0]][m[1][1]]), kd) ? m[1] : (tFind(kd) || m[1]);
      await trainTeachAt(kd, at[0], at[1]); trainStep++; } }
  else trainStep++;
  await trainSetup();
}
async function trainEnd() { trainStep = -1; forcedSwap = null; trainLit = []; gameRng = null; save.trained = 1; persist(); track("training_done", {}); await trainTeachAt("combo", -1, -1); }
const TEACH = { stripe: ["Striped bloom", "You matched 4 in a line!", "Match it with 2 more of its colour and it clears a whole row or column."],
  wrap: ["Bouquet", "You matched in an L shape!", "Match it and it bursts twice, clearing the flowers all around it."],
  bee: ["Busy bee", "You matched a 2×2 square!", "Match it and it flies off to a flower you still need. Remember, the Busy bee always helps you complete your goal!"],
  bomb: ["Rainbow flower", "You matched 5 in a line!", "Swap it with any flower to clear every flower of that kind."],
  combo: ["Combine power-ups!", "Two power-ups next to each other?", "Swap them together for a much bigger blast, and more points!"] };
function trainTeachAt(kd, r, c) { return new Promise(res => { if (window.__trainAuto) return res(); sfx("create"); trainTeach = { kd, r, c, done: () => { trainTeach = null; res(); } }; trainDraw(true); }); }
/* the training layer: dim with holes, gold rings, hand, note, bubble */
let trainEl = null, trainRaf = 0;
function trainDraw(force) {
  const on = (training() && forcedSwap && !busy && performance.now() >= trainShowAt) || trainTeach;
  if (!on) { if (trainEl) trainEl.hidden = true; return; }
  if (!trainEl) { trainEl = document.createElement("div"); trainEl.id = "trainOv"; document.body.appendChild(trainEl);
    trainEl.addEventListener("click", e => { const b = e.target.closest("#trOk"); if (b && trainTeach) trainTeach.done(); }); }
  trainEl.hidden = false; lastInput = T();   // no idle hints during the training
  const b = canvas.getBoundingClientRect(), C = CELL, W = innerWidth, H = innerHeight;
  const lit = trainTeach ? (trainTeach.r >= 0 ? [[trainTeach.r, trainTeach.c]] : []) : trainLit;
  const holes = lit.map(([r, c]) => `M${b.left + c * C} ${b.top + r * C}h${C}v${C}h${-C}Z`).join("");
  const rings = lit.map(([r, c]) => `<rect x="${b.left + c * C + 1.5}" y="${b.top + r * C + 1.5}" width="${C - 3}" height="${C - 3}" rx="10" fill="none" stroke="#ffd23a" stroke-width="3"/>`).join("");
  let html = `<svg class="trdim" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><path d="M0 0H${W}V${H}H0Z${holes}" fill="rgba(40,15,30,.6)" fill-rule="evenodd"/>${rings}</svg>`;
  if (trainTeach) { const [name, how, what] = TEACH[trainTeach.kd] || TEACH.combo, icon = ICONS[trainTeach.kd === "combo" ? "bomb" : trainTeach.kd];
    html += `<div class="trbub" id="trBub"><div class="trbh">${icon ? `<img alt="" src="${icon}">` : ""}<b>${name}</b></div><p>${how}</p><p class="trw">${what}</p><button class="btn" id="trOk">OK</button><i class="trtail"></i></div>`;
  } else { const f = forcedSwap, msg = { stripe: "Swap to line up 4 flowers: you make a Striped bloom!", wrap: "Swap to make an L or T shape: you make a Bouquet!", bee: "Swap to make a 2×2 square: you make a Busy bee!", bomb: "Swap to line up 5 flowers: you make a Rainbow flower!" }[trainWhat]
      || (f.some(([r, c]) => grid[r][c] && grid[r][c].type === "bomb") ? "Swap the Rainbow flower with the flower next to it!" : "Now use it: swap to match it!");
    html += `<div class="trhand" id="trHand">👆</div><div class="trnote" id="trNote">${msg}</div>`; }
  if (force || trainEl.dataset.k !== html.length + "|" + Math.round(b.top) + "|" + Math.round(b.left)) { trainEl.innerHTML = html; trainEl.dataset.k = html.length + "|" + Math.round(b.top) + "|" + Math.round(b.left); }
  if (trainTeach) { const bub = trainEl.querySelector("#trBub"); if (bub) { const bw = Math.min(W - 32, 340); bub.style.width = bw + "px";
      if (trainTeach.r < 0) { bub.style.left = (W - bw) / 2 + "px"; bub.style.top = (H - bub.offsetHeight) / 2 + "px"; bub.querySelector(".trtail").hidden = true; }
      else { const cx = b.left + (trainTeach.c + .5) * C, top = b.top + trainTeach.r * C, bot = top + C, below = bot + 18 + bub.offsetHeight < H - 10;
        const x = Math.max(16, Math.min(W - 16 - bw, cx - bw / 2)); bub.style.left = x + "px"; bub.style.top = (below ? bot + 18 : top - 18 - bub.offsetHeight) + "px";
        const t = bub.querySelector(".trtail"); t.className = "trtail " + (below ? "up" : "dn"); t.style.left = (Math.max(x + 24, Math.min(x + bw - 24, cx)) - x - 12) + "px"; } } }
  else { const f = forcedSwap, k0 = ((performance.now() - trainShowAt) % 1400) / 1400, k = k0 < .7 ? k0 / .7 : 1, e = k * k * (3 - 2 * k);
    const hand = trainEl.querySelector("#trHand"); if (hand) { hand.style.left = (b.left + (f[0][1] + .5 + (f[1][1] - f[0][1]) * e) * C - 6) + "px"; hand.style.top = (b.top + (f[0][0] + .5 + (f[1][0] - f[0][0]) * e) * C + C * .15) + "px"; }
    const note = trainEl.querySelector("#trNote"); if (note) { const bw = Math.min(W - 32, 360); note.style.width = bw + "px"; note.style.left = (W - bw) / 2 + "px";
      const below = b.top + ROWS * C + 12; note.style.top = (below + note.offsetHeight < H - 12 ? below : Math.max(8, b.top - 12 - note.offsetHeight)) + "px"; } }
}
(function trainLoop() { try { trainDraw(false); } catch (e) {} trainRaf = requestAnimationFrame(trainLoop); })();
function startLevel(i, asChallenge = false) {''')
rep('  genBoard(); layout(); tileCache = null; buildHud(); syncTray();', '  trainArm(i, asChallenge); genBoard(); if (training()) moves += 8; layout(); tileCache = null; buildHud(); syncTray();')
rep('''        syncTray(); hide(); busy = false; lastInput = T(); ac(); setTimeout(() => say("Let's bloom!"), 550); };''',
    '''        syncTray(); hide(); busy = false; lastInput = T(); ac(); setTimeout(() => say("Let's bloom!"), 550); if (training()) trainBegin(); };''')
rep('''async function trySwap(r1, c1, r2, c2, forced = false) {''', '''async function trySwap(r1, c1, r2, c2, forced = false) {
  if (training() && !forced) { const f = forcedSwap, okk = f && ((f[0][0] === r1 && f[0][1] === c1 && f[1][0] === r2 && f[1][1] === c2) || (f[0][0] === r2 && f[0][1] === c2 && f[1][0] === r1 && f[1][1] === c1));
    if (!okk) { const a = grid[r1] && grid[r1][c1], b = grid[r2] && grid[r2][c2]; if (a) a.nope = T(); if (b) b.nope = T(); sfx("bad"); selected = null; return; }
    gameRng = mulberry(TRAIN_SEEDS[trainStep + 1] || 7); }''')
rep('grid[spawn[0]][spawn[1]] = np; score += 60;', 'grid[spawn[0]][spawn[1]] = np; if (training()) trainMade.push([kind(np), [spawn[0], spawn[1]]]); score += 60;')
rep('''  syncIceGoal();
  updateHud();
  if (goalsDone()) { await flowerShower(); titleBonus(); await roundTitle(); return showWin(); }''', '''  syncIceGoal();
  updateHud();
  if (training()) { await trainAfter(); if (training()) { busy = false; lastInput = T(); return; } }
  if (goalsDone()) { await flowerShower(); titleBonus(); await roundTitle(); return showWin(); }''')
# Home
rep('Play Level ${next + 1}<', '${next === 0 && trainDue() ? "Play Level 1 (Training)" : `Play Level ${next + 1}`}<')
i = src.rfind("</style>"); src = src[:i] + '''/* TRAINING_PATCH */
#trainOv{position:fixed;inset:0;z-index:60;pointer-events:none}
#trainOv .trdim{position:absolute;inset:0;pointer-events:none}
#trainOv .trdim path{pointer-events:visiblePainted}
.trhand{position:absolute;font-size:44px;line-height:52px;text-shadow:0 3px 4px rgba(0,0,0,.35);pointer-events:none}
.trnote{position:absolute;background:#fff;border-radius:18px;padding:12px 18px;box-shadow:0 8px 22px rgba(0,0,0,.3);font:800 19px/1.25 var(--display);color:#5a2e44;text-align:center;box-sizing:border-box;pointer-events:none}
.trbub{position:absolute;background:#fff;border-radius:20px;padding:14px 16px;box-shadow:0 10px 28px rgba(0,0,0,.35);text-align:center;box-sizing:border-box;pointer-events:auto}
.trbub .trbh{display:flex;align-items:center;justify-content:center;gap:10px}
.trbub .trbh img{width:44px;height:44px}
.trbub .trbh b{font:800 22px/1.2 var(--display);color:#5a2e44}
.trbub p{margin:6px 0 0;font:700 16px/1.3 var(--body);color:#8a5e6e}
.trbub p.trw{font-weight:800;color:#7a3a55}
.trbub .btn{width:100%;margin-top:10px}
.trtail{position:absolute;width:0;height:0;border-left:12px solid transparent;border-right:12px solid transparent}
.trtail.up{top:-13px;border-bottom:14px solid #fff}
.trtail.dn{bottom:-13px;border-top:14px solid #fff}
''' + src[i:]
path.write_text(src, encoding="utf-8")
print("training patch applied (%d random calls moved)" % changed)
