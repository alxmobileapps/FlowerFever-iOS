"""Level map like the native Android app (Dec 27): no "GARDEN N" label, a smaller garden name with the "Levels 1–25"
chip under it, and a gold "🏆 Leaderboard" button next to ✕. The leaderboard counts every player's gold, silver and
bronze levels (1st/2nd/3rd in a level's Top 3), ranked like the Olympics (gold, then silver, then bronze; ties share a
rank), with each player's max level: Top 10, plus this player's own row if lower. Tap a player to visit their garden.
Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "LEADERBOARD_MAP_PATCH" in src: print("leaderboard already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-leaderboard: anchor not found: " + a[:80])
    src = src.replace(a, b)
rep('''      <div class="mt"><span></span><h2></h2></div>
      <div class="mchip"></div><button class="mclose" aria-label="Close map">✕</button></header>''',
    '''      <div class="mt"><span></span><h2></h2><div class="mchip"></div></div>
      ${SOC() ? `<button class="mboard">🏆 Leaderboard</button>` : ""}<button class="mclose" aria-label="Close map">✕</button></header>''')
rep("el.querySelector(\".mchip\").textContent = `${from + 1}–${Math.min(LEVELS.length, from + 25)}`;",
    "el.querySelector(\".mchip\").textContent = `Levels ${from + 1}–${Math.min(LEVELS.length, from + 25)}`;")
rep('''  el.querySelector(".mclose").onclick = close;''', '''  el.querySelector(".mclose").onclick = close;
  { const lb = el.querySelector(".mboard"); if (lb) lb.onclick = () => boardCard(el, onClose); }   /* LEADERBOARD_MAP_PATCH */''')
rep('''function playerCard(mapEl, x, onClose) {''', '''/* ---- leaderboard: medals from every level's Top 3 ---- */
async function boardData(n) {
  const chs = await Promise.all(Array.from({ length: Math.ceil(LEVELS.length / 25) }, (_, ch) => topChapter(ch).catch(() => null)));
  const med = {}, names = {};
  for (const d of chs) { if (!d) continue; for (const k of Object.keys(d)) topClean(d[k]).forEach((t, i) => { (med[t.p] = med[t.p] || [0, 0, 0])[i]++; names[t.p] = t.n; }); }
  const rows = Object.keys(med).map(p => ({ p, n: p === save.pid ? String(save.nick || names[p] || "Player").slice(0, 16) : names[p] || "Player", g: med[p][0], s: med[p][1], b: med[p][2], lv: 0 }))
    .sort((a, b) => b.g - a.g || b.s - a.s || b.b - a.b);
  rows.forEach((r, i) => { const pr = rows[i - 1]; r.rank = pr && pr.g === r.g && pr.s === r.s && pr.b === r.b ? pr.rank : i + 1; });
  const top = rows.slice(0, n), me = rows.find(r => r.p === save.pid && !top.includes(r));
  await Promise.all([...top, ...(me ? [me] : [])].map(async r => { if (r.p === save.pid) { r.lv = save.unlocked; return; }
    try { const d = await SOC().get("profiles/" + r.p); r.lv = Math.floor((d && d.lv) || 0); } catch (e) {} }));
  return { top, me };
}
function boardCard(mapEl, onClose) {
  mapEl.querySelectorAll(".plcard").forEach(c => c.remove());
  const c = document.createElement("div"); c.className = "plcard";
  const shell = body => `<div class="plin lbin"><h3>🏆 Leaderboard</h3><p class="lbsub">Medals = 1st, 2nd, 3rd places in level Top 3</p>${body}<div class="btns"><button class="btn alt" data-a="close">Close</button></div></div>`;
  c.innerHTML = shell(`<p class="lbmsg">Loading…</p>`); mapEl.appendChild(c);
  c.onclick = e => { const a = e.target.closest("[data-a]"); if (!a) { if (e.target === c) c.remove(); return; }
    if (a.dataset.a === "close") c.remove();
    else if (a.dataset.a === "visit") { const p = a.dataset.p; const mb = mapBackTo(mapEl, onClose); mapEl.remove(); mapOpen = null; busy = false; track("board_visit", {}); visitFriend(p, mb); } };
  const row = (r, me) => `<${me ? "div" : "button"} class="lbrow${me ? " me" : ""}"${me ? "" : ` data-a="visit" data-p="${r.p}"`}><b>${r.rank}</b><span class="lbn">${socEsc(r.n)}${me ? "" : " ›"}</span><i>${r.g}</i><i>${r.s}</i><i>${r.b}</i><em>${r.lv || "–"}</em></${me ? "div" : "button"}>`;
  boardData(10).then(({ top, me }) => {
    if (!c.isConnected) return;
    c.innerHTML = shell(!top.length ? `<p class="lbmsg">No medals yet. Get into a level's Top 3 to be the first!</p>`
      : `<div class="lbrow lbhead"><b>#</b><span class="lbn">Player</span><i>🥇</i><i>🥈</i><i>🥉</i><em>Max Lv</em></div>` + top.map(r => row(r, r.p === save.pid)).join("") + (me ? `<p class="lbdots">⋯</p>` + row(me, true) : ""));
    c.querySelectorAll(".lbn").forEach(s => { let k = 1; while (s.scrollWidth > s.clientWidth + 1 && k > .75) { k -= .05; s.style.fontSize = k + "em"; } });
  }).catch(() => { if (c.isConnected) c.innerHTML = shell(`<p class="lbmsg">No connection. Try again later.</p>`); });
}
function playerCard(mapEl, x, onClose) {''')
rep('</style>', '''/* LEADERBOARD_MAP_PATCH: map header + leaderboard */
#mapView .mt span{display:none}
#mapView .mt h2{font-size:18px!important}
#mapView .mt .mchip{display:inline-block;margin-top:5px;font-size:16px;padding:8px 13px 6px;border-radius:16px}
.mboard{flex:none;border:0;border-radius:18px;padding:9px 13px 7px;font:800 16px/1 var(--display);color:#6b3a10;background:linear-gradient(180deg,#ffe891,#e3b22b);box-shadow:0 3px 0 #c9971c,0 5px 10px rgba(0,0,0,.12)}
.lbin{max-width:360px!important;padding:16px 12px 12px!important}
.lbin h3{margin:0;font:800 24px/1.15 var(--display);color:#6b2147}
.lbsub{margin:2px 0 10px;font:700 13px/1.3 var(--body);color:#8a5e6e}
.lbmsg{margin:16px 0;font:800 16px/1.35 var(--body);color:#8a5e6e}
.lbrow{display:flex;align-items:center;gap:4px;width:100%;box-sizing:border-box;margin:0 0 5px;padding:7px 8px;border:0;border-radius:12px;background:#fff;font:800 17px/1.2 var(--display);color:#5a2e44;text-align:left}
.lbrow b{width:26px;text-align:center;flex:none}
.lbrow .lbn{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:16px}
button.lbrow .lbn{color:#c2185b}
.lbrow i,.lbrow em{font-style:normal;width:38px;text-align:center;flex:none}
.lbrow em{width:50px}
.lbrow.me{background:#fde3ee}
.lbhead{background:none;font:800 13px/1.2 var(--body);color:#8a5e6e}
.lbhead i{font-size:18px}
.lbdots{margin:0 0 5px;color:#8a5e6e;font-weight:800}
</style>''') if src.count('</style>') == 1 else None
if "LEADERBOARD_MAP_PATCH: map header" not in src:
    i = src.rfind('</style>'); src = src[:i] + '''/* LEADERBOARD_MAP_PATCH: map header + leaderboard */
#mapView .mt span{display:none}
#mapView .mt h2{font-size:18px!important}
#mapView .mt .mchip{display:inline-block;margin-top:5px;font-size:16px;padding:8px 13px 6px;border-radius:16px}
.mboard{flex:none;border:0;border-radius:18px;padding:9px 13px 7px;font:800 16px/1 var(--display);color:#6b3a10;background:linear-gradient(180deg,#ffe891,#e3b22b);box-shadow:0 3px 0 #c9971c,0 5px 10px rgba(0,0,0,.12)}
.lbin{max-width:360px!important;padding:16px 12px 12px!important}
.lbin h3{margin:0;font:800 24px/1.15 var(--display);color:#6b2147}
.lbsub{margin:2px 0 10px;font:700 13px/1.3 var(--body);color:#8a5e6e}
.lbmsg{margin:16px 0;font:800 16px/1.35 var(--body);color:#8a5e6e}
.lbrow{display:flex;align-items:center;gap:4px;width:100%;box-sizing:border-box;margin:0 0 5px;padding:7px 8px;border:0;border-radius:12px;background:#fff;font:800 17px/1.2 var(--display);color:#5a2e44;text-align:left}
.lbrow b{width:26px;text-align:center;flex:none}
.lbrow .lbn{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:16px}
button.lbrow .lbn{color:#c2185b}
.lbrow i,.lbrow em{font-style:normal;width:38px;text-align:center;flex:none}
.lbrow em{width:50px}
.lbrow.me{background:#fde3ee}
.lbhead{background:none;font:800 13px/1.2 var(--body);color:#8a5e6e}
.lbhead i{font-size:18px}
.lbdots{margin:0 0 5px;color:#8a5e6e;font-weight:800}
''' + src[i:]
path.write_text(src, encoding="utf-8")
print("leaderboard patch applied")
