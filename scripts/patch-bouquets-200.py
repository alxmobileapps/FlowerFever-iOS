"""Like native Android (Jan 2 2027): 140 new bouquets in 12 new albums, a meaning on every bouquet card, "Find a bouquet"
(type who it is for, or tap a person and an occasion; hidden word tags), the basket keeps flowers for one album and the last
bouquet opened, doubled goals merged, Level 611 starts with a Rainbow flower. Runs after every other game patch."""
from pathlib import Path
path = Path("www/index.html"); src = path.read_text()
if "BOUQUETS_200_PATCH" in src: print("bouquets 200 already applied"); raise SystemExit(0)
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise RuntimeError(f"patch-bouquets-200: expected {n} of {a[:90]!r}, found {src.count(a)}")
    src = src.replace(a, b)

rep('<script src="bouquets.js"></script>', '<script src="bouquets.js"></script>\n<script src="bouquet-search.js"></script>')
# levels: a goal listed twice becomes one; Level 611 starts with a Rainbow flower
rep("bgmPick(i); movesUsed = 0; showerGen = 1; L = LEVELS[i]; buildLayout(L);", "bgmPick(i); movesUsed = 0; showerGen = 1; L = LEVELS[i]; buildLayout(L); fixLevel(L);")
rep("let uid = 0, levelIdx = 0, L = LEVELS[0]", """function fixLevel(L) {   // BOUQUETS_200_PATCH
  const g = []; L.goals.forEach(x => { const m = g.find(y => y.k === x.k && y.c === x.c && y.t === x.t); if (m) m.n += x.n; else g.push({ ...x }); }); L.goals = g;
  if (L.n === 611) L.starterAt = [["bomb", 5, 2]];
}
let uid = 0, levelIdx = 0, L = LEVELS[0]""")
# the basket: flowers for the first unfinished album and the last bouquet opened
rep("""  const needFor = () => { const n = {}; BQ.forEach(b => { if (!f.stk[b.no]) b.ing.forEach(([q, id]) => { n[id] = Math.max(n[id] || 0, q); }); }); return n; };""",
    """  const needFor = () => bqNeed(f);""")
i = src.index("  const st = farm().stk || {}; let n = 0;"); j = src.index("\n}", i)
src = src[:i] + "  return bqNeed(farm())[id] || 0;" + src[j:]
rep("function fixLevel(L) {", """function bqNeed(f) { const st = f.stk || {}, open = (window.BOUQUETS || []).filter(b => !st[b.no]), n = {}; if (!open.length) return n;
  const first = Math.min(...open.map(b => b.album)); open.forEach(b => { if (b.album === first || b.no === f.bqLast) b.ing.forEach(([q, id]) => { n[id] = Math.max(n[id] || 0, q); }); }); return n; }
function fixLevel(L) {""")
rep("const [g, w, c] = ALBUM_GIFT[a] || [0, 0, 0];", "const [g, w, c] = ALBUM_GIFT[a] || ((BQA[a] || {}).n === \"Master Florist\" ? [25, 10, 1000] : [5, 10, 1000]);")
# album: search button on top
rep("""aria-label="Next album">▶</button></div>
      <div class="falb">${list.map(b => { const made = !!f.stk[b.no], ok = canMake(b);""", """aria-label="Next album">▶</button></div><button class="ffindb" id="aFind">🔍 Find a bouquet</button>
      <div class="falb">${list.map(b => { const made = !!f.stk[b.no], ok = canMake(b);""")
rep("""c.querySelector("#aNext").onclick = () => albumSheet(albPage + 1);
        c.querySelectorAll(".fstk").forEach(b => b.onclick = () => stickerTap(+b.dataset.no)); });""", """c.querySelector("#aNext").onclick = () => albumSheet(albPage + 1); c.querySelector("#aFind").onclick = () => findSheet(true);
        c.querySelectorAll(".fstk").forEach(b => b.onclick = () => { backTo = null; stickerTap(+b.dataset.no); }); });""")
# one bouquet: meaning, Make (from the search), Back to where it was opened
rep("    if (canMake(b)) { makeBouquet(b); return; }\n    const made = !!f.stk[no];", "    const ok = canMake(b); if (ok && !backTo) { makeBouquet(b); return; }\n    const made = !!f.stk[no];")
rep("""    sheetShow(`<img class="fpic fstkpic${made ? "" : " grey"}" alt="" src="${b.img}"><h3>${b.n}</h3><p class="fsub">${b.occ}${made ? " · ✓" : ""}</p>""",
    """    if (f.bqLast !== no) { f.bqLast = no; persist(); }
    sheetShow(`<img class="fpic fstkpic${ok ? "" : " grey"}" alt="" src="${b.img}"><h3>${b.n}</h3><p class="fsub">${b.occ}</p>${meaning(b)}""")
rep("""<div class="btns col">${made || !plantNeed(b).length ? "" :""", """<div class="btns col">${ok ? `<button class="btn" id="sMake">💐 Make</button>` : made || !plantNeed(b).length ? "" :""")
rep("""id="sBack">Back</button></div>`, c => { c.querySelector("#sBack").onclick = () => albumSheet();
        const pa""", """id="sBack">Back</button></div>`, c => { c.querySelector("#sBack").onclick = goBack; { const mk = c.querySelector("#sMake"); if (mk) mk.onclick = () => makeBouquet(b); }
        const pa""")
rep("""<p class="fsub">${m ? `“${m.t.replace(/[<&]/g, "")}”` : b.occ}</p>
      <div class="btns col"><button class="btn" id="sShare">""", """<p class="fsub">${m ? `“${m.t.replace(/[<&]/g, "")}”` : b.occ}</p>${meaning(b)}
      <div class="btns col"><button class="btn" id="sShare">""")
rep("""      c => {
        c.querySelector("#sBack").onclick = () => albumSheet();
        c.querySelector("#sMsg")""", """      c => {
        c.querySelector("#sBack").onclick = goBack;
        c.querySelector("#sMsg")""")
rep("full ? albumGift(b.album) : albumSheet(b.album));", "full ? albumGift(b.album) : backTo ? bouquetCard(b) : albumSheet(b.album));")
rep("  let albPage = 0;\n", r'''  let albPage = 0, backTo = null;   // backTo: the search, when the bouquet was opened from there
  const goBack = () => backTo ? backTo() : albumSheet(), meaning = b => b.m ? `<div class="fmean"><b>Meaning</b>${b.m}</div>` : "";
  // Find a bouquet: type who it is for, or tap a person and an occasion
  const WHO = ["Mom", "Dad", "Wife", "Husband", "Grandma", "Grandpa", "Friend", "Sister", "Brother", "Child", "Teacher", "Coworker", "Neighbor"],
    OCC = ["Birthday", "Thank You", "Love", "Anniversary", "Get Well", "Congrats", "Sorry", "Sympathy", "Wedding", "New Baby", "Good Luck", "Christmas", "Miss You"];
  let fq = { t: "", who: "", occ: "", y: 0, x1: 0, x2: 0 };
  function findSheet(fresh) {
    area = null; if (fresh) fq = { t: "", who: "", occ: "", y: 0, x1: 0, x2: 0 };
    sheetShow(`<h3>🔍 Find a bouquet</h3><div class="ffind"><input id="fqT" maxlength="30" placeholder="Who is it for?" aria-label="Who is it for?" autocomplete="off" autocorrect="off" enterkeyhint="search"><button id="fqX" aria-label="Clear">✕</button></div>
      <b class="ffl">For</b><div class="fchips" id="fqW">${WHO.map(x => `<button>${x}</button>`).join("")}</div><b class="ffl">Occasion</b><div class="fchips" id="fqO">${OCC.map(x => `<button>${x}</button>`).join("")}</div>
      <div class="fres" id="fqR"></div><div class="btns"><button class="btn alt" id="fqB">Back</button></div>`, c => {
      const t = c.querySelector("#fqT"), W = c.querySelector("#fqW"), O = c.querySelector("#fqO"), R = c.querySelector("#fqR"), X = c.querySelector("#fqX"); t.value = fq.t;
      const cell = b => `<button class="fcell${f.stk[b.no] ? " made" : canMake(b) ? " ready" : ""}" data-no="${b.no}"><img loading="lazy" alt="" src="${b.img}"><b>${b.n}</b><span>${b.occ}</span></button>`;
      const draw = () => {
        [[W, fq.who], [O, fq.occ]].forEach(([r, v]) => r.querySelectorAll("button").forEach(b => { const on = b.textContent === v; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); }));
        const q = fq.t.trim() || (fq.who + " " + fq.occ).trim(); X.hidden = !q;
        if (!q) { R.innerHTML = `<p class="fnone">Type a name like “Mom”,<br>or tap the buttons.</p>`; return; }
        const r = window.bouquetFinder(q);
        R.innerHTML = (r.exact.length ? `<div class="fg2">${r.exact.slice(0, 40).map(cell).join("")}</div>` : "") + (r.also.length ? `<b class="ffl">${r.exact.length ? "You may also like" : "Close matches"}</b><div class="fg2">${r.also.map(cell).join("")}</div>` : "") || `<p class="fnone">No bouquet found.<br>Try a button above.</p>`;
      };
      const pick = k => e => { const b = e.target.closest("button"); if (!b) return; fq[k] = fq[k] === b.textContent ? "" : b.textContent; fq.t = t.value = ""; t.blur(); draw(); R.scrollTop = 0; };
      W.onclick = pick("who"); O.onclick = pick("occ"); X.onclick = () => findSheet(true); c.querySelector("#fqB").onclick = () => { backTo = null; albumSheet(); };
      t.oninput = () => { fq.t = t.value; if (fq.t.trim()) fq.who = fq.occ = ""; draw(); R.scrollTop = 0; }; t.onkeydown = e => { if (e.key === "Enter") t.blur(); };
      R.onclick = e => { const b = e.target.closest("[data-no]"); if (!b) return; fq.y = R.scrollTop; fq.x1 = W.scrollLeft; fq.x2 = O.scrollLeft; t.blur(); backTo = () => findSheet(); stickerTap(+b.dataset.no); };
      draw(); R.scrollTop = fq.y; W.scrollLeft = fq.x1; O.scrollLeft = fq.x2;
    });
  }
''')
css = """
/* BOUQUETS_200_PATCH */
.farm .fmean{background:#fdeef4;border-radius:14px;padding:9px 12px;margin:8px 0 2px;font:700 18px/1.35 var(--body);color:#5a2e44;text-align:center}.farm .fmean b{display:block;font:900 14px/1.2 var(--body);color:#d8346c}
.farm .ffindb{display:block;width:calc(100% - 4px);margin:8px 2px 0;border:0;border-radius:16px;background:#fff;box-shadow:0 0 0 2px #f0c2d4;color:#b8245c;font:800 18px/1.1 var(--display);padding:13px 14px 10px;cursor:pointer}
.farm .falb{max-height:50vh}
.farm .ffind{position:relative}.farm .ffind input{box-sizing:border-box;width:100%;height:54px;border:2px solid #f0c2d4;border-radius:16px;background:#fff;color:#5a2e44;font:700 18px/1.2 var(--body);padding:0 52px 0 16px;-webkit-appearance:none;user-select:text;-webkit-user-select:text}
.farm .ffind input::placeholder{color:#a77f90}.farm .ffind button{position:absolute;right:5px;top:5px;width:44px;height:44px;border:0;background:none;color:#b8325f;font-size:20px;cursor:pointer}.farm .ffind button[hidden]{display:none}
.farm .ffl{display:block;text-align:left;font:900 15px/1.2 var(--body);color:#8a6a50;margin:9px 2px 5px}
.farm .fchips{display:flex;gap:7px;overflow-x:auto;-webkit-overflow-scrolling:touch;touch-action:pan-x;scrollbar-width:none;padding:1px 0 3px}.farm .fchips::-webkit-scrollbar{display:none}
.farm .fchips button{flex:none;min-height:44px;border:0;border-radius:999px;background:#fde3ee;color:#b8245c;font:800 17px/1 var(--display);padding:4px 16px 0;cursor:pointer}.farm .fchips .on{background:#d83a75;color:#fff}
.farm .fres{height:calc(90vh - 400px);height:calc(90dvh - 400px);min-height:210px;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;margin-top:9px;padding:3px;touch-action:pan-y}
.farm .fg2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.farm .fcell{position:relative;border:0;border-radius:16px;background:#fff;box-shadow:0 0 0 2px #f5c2d6;padding:6px 5px 8px;cursor:pointer;color:#8a6a50;font:700 14px/1.2 var(--body)}
.farm .fcell.ready{box-shadow:0 0 0 3px #ffb81f}.farm .fcell.made::after{content:"✓";position:absolute;right:6px;top:6px;width:24px;height:24px;border-radius:50%;background:#2f8a3e;color:#fff;font:800 15px/24px var(--display)}
.farm .fcell img{display:block;width:100%;max-width:130px;aspect-ratio:1;object-fit:contain;margin:auto}.farm .fcell b{display:block;font:800 16px/1.1 var(--display);color:#5a2e44;margin:3px 0 1px}
.farm .fnone{font:700 18px/1.4 var(--body);color:#8a5e6e;text-align:center;margin:24px 0 0}
</style>"""
i = src.rfind("</style>", 0, src.find("<body"))
src = src[:i] + css + src[i + len("</style>"):]
path.write_text(src); print("176 bouquets, meanings, Find a bouquet; merged goals; Level 611 rainbow")
