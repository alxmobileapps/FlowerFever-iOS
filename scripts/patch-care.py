"""Garden care + Leaderboard like the native Android app (Jan 2, 2027, the user's design).
- Every animal helps: Honeybee +5% coins, Bluebird +10% coins, Monarch/Blue butterfly 5% faster, Hummingbird 10% faster,
  Dragonfly +5% Garden XP, Ladybug +1 h / Fireflies +2 h / Bunny +3 h before flowers wilt.
- A flower not picked within 12 hours of blooming (+ those hours) wilts: it stays in the bed, earns nothing, and the
  player removes it by hand. Flowers ready before this update count from the first time the game opens with it.
- 7 days without planting: a warning. From day 8 one animal leaves each day (cheapest first). Planting within 7 days of
  an animal leaving brings it back; after 7 days away it is gone for good (a warning the day before).
- Reminders: flowers ready, flowers wilting in 2 hours, animals restless / left / last chance (ids 5..49).
- Leaderboard: every player at Max Level 100 and up (not only the Top 10), in a list that scrolls.
Runs last."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "GARDEN_CARE_PATCH" in src: print("care already applied"); raise SystemExit(0)
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit("patch-care: anchor not found (%d): %s" % (src.count(a), a[:90]))
    src = src.replace(a, b)

rep('function plotState(p) { if (!p) return "empty"; const left = p.at + p.ms - Date.now(); return left <= 0 ? "ready" : (1 - left / p.ms) < .5 ? "sprout" : "bud"; }',
    'function plotState(p, fm) { if (!p) return "empty"; const left = p.at + p.ms - Date.now(); if (left <= 0) { const F = fm || farm(); return F && Date.now() >= careWiltAt(p, F) ? "wilted" : "ready"; } return (1 - left / p.ms) < .5 ? "sprout" : "bud"; }')
rep('["ladybug", "Ladybug", 3, 150, 2, "Crawls happily around the garden", "walk"]', '["ladybug", "Ladybug", 3, 150, 2, "Flowers stay fresh 1 hour longer", "walk"]')
rep('["dragonfly", "Dragonfly", 7, 500, 2, "Zips over your flower beds", "dart"]', '["dragonfly", "Dragonfly", 7, 500, 2, "+5% Garden XP from every flower you pick", "dart"]')
rep('["firefly", "Fireflies", 9, 700, 1, "Little lights that glow all day", "glow"]', '["firefly", "Fireflies", 9, 700, 1, "Flowers stay fresh 2 hours longer", "glow"]')
rep('["songbird", "Bluebird", 11, 1000, 1, "Hops about and sings in your garden", "bird"]', '["songbird", "Bluebird", 11, 1000, 1, "+10% coins from every flower you pick", "bird"]')
rep('["hummingbird", "Hummingbird", 13, 1300, 1, "Visits your flowers", "hover"]', '["hummingbird", "Hummingbird", 13, 1300, 1, "Flowers grow 10% faster", "hover"]')
rep('["bunny", "Bunny", 15, 1800, 1, "Hops around the lawn", "hop"]', '["bunny", "Bunny", 15, 1800, 1, "Flowers stay fresh 3 hours longer", "hop"]')
rep('''const beeBonus = f => 1 + .05 * petCount(f, "bee");
const growMul = f => 1 - .05 * (petCount(f, "monarch") + petCount(f, "bluefly"));''', r'''/* GARDEN_CARE_PATCH */
const CARE_H = 3600000, CARE_D = 24 * CARE_H;
const careAwayN = (f, k) => (f.away || []).filter(a => a && a.k === k).length;
const careHere = (f, k) => Math.max(0, petCount(f, k) - careAwayN(f, k));   // animals in the garden now: only these help and are drawn
const careHereTotal = f => PETS.reduce((n, p) => n + careHere(f, p[0]), 0);
const careFresh = f => 12 * CARE_H + (careHere(f, "ladybug") + 2 * careHere(f, "firefly") + 3 * careHere(f, "bunny")) * CARE_H;
const careReadyAt = (p, f) => Math.max(p.at + p.ms, (f && f.wiltFrom) || 0);
const careWiltAt = (p, f) => careReadyAt(p, f) + careFresh(f);
const petName = k => (PETS.find(p => p[0] === k) || [k, k])[1];
const careOrder = () => PETS.slice().sort((a, b) => a[3] - b[3]);
function careTick(f, now = Date.now()) {
  if (!("wiltFrom" in f)) f.wiltFrom = now;
  if (!("lastPlant" in f)) f.lastPlant = now;
  f.away = f.away || []; const ev = [];
  while (careHereTotal(f) > 0) { const at = f.lastPlant + (8 + (f.leftN || 0)) * CARE_D; if (now < at) break;
    const p = careOrder().find(x => careHere(f, x[0]) > 0); f.away.push({ k: p[0], at }); f.leftN = (f.leftN || 0) + 1; ev.push({ k: p[0], gone: false }); }
  f.away = f.away.filter(a => { if (now >= a.at + 7 * CARE_D) { if (f.pets) f.pets[a.k] = Math.max(0, (f.pets[a.k] || 0) - 1); ev.push({ k: a.k, gone: true }); return false; } return true; });
  return ev;
}
function carePlanted(f, now = Date.now()) { careTick(f, now); const back = (f.away || []).map(a => a.k); f.away = []; f.leftN = 0; f.lastPlant = now; return back; }
const CARE_PL = { bee: "Honeybees", monarch: "Monarch butterflies", ladybug: "Ladybugs", bluefly: "Blue butterflies", dragonfly: "Dragonflies" };
const careNames = ks => { const c = {}; ks.forEach(k => c[k] = (c[k] || 0) + 1); return Object.keys(c).map(k => c[k] > 1 ? `${c[k]} ${CARE_PL[k] || petName(k)}` : petName(k)).join(", "); };
const careBackText = back => `Your ${careNames(back)} came back to your garden! 🐝`;
function careEventText(ev) {
  const left = ev.filter(e => !e.gone).map(e => e.k), gone = ev.filter(e => e.gone).map(e => e.k); let t = "";
  if (left.length) t += `<p>Your ${careNames(left)} left because nothing new was planted. Plant something within 7 days to bring ${left.length > 1 ? "them" : "it"} back.</p>`;
  if (gone.length) t += `<p>Your ${careNames(gone)} left for good.</p>`;
  return t;
}
function careNotes(f, now = Date.now()) {
  const out = []; let nr = Infinity, nw = Infinity; const fresh = careFresh(f);
  [...(f.beds || []), ...Object.values(f.areas || {})].forEach(s => { if (s && s.open) (s.plots || []).forEach(p => { if (!p) return; const r = careReadyAt(p, f), w = r + fresh;
    if (r > now) nr = Math.min(nr, r); if (w - 2 * CARE_H > now) nw = Math.min(nw, w - 2 * CARE_H); }); });
  if (nr < Infinity) out.push({ id: 5, title: "Your flowers are ready to pick 🌸", body: `Pick them within ${fresh / CARE_H} hours, before they wilt.`, at: nr });
  if (nw < Infinity) out.push({ id: 6, title: "Your flowers will wilt in 2 hours! 🥀", body: "Pick them now to keep their coins.", at: nw });
  const last = f.lastPlant || now; let leftN = f.leftN || 0, id = 10; const here = {}; PETS.forEach(p => here[p[0]] = careHere(f, p[0]));
  const total = () => Object.values(here).reduce((a, b) => a + b, 0);
  if (total() > 0 && last + 7 * CARE_D > now) out.push({ id: 7, title: "Your garden animals are getting restless 🐝", body: "Plant something new today, or they will start to leave your garden.", at: last + 7 * CARE_D });
  (f.away || []).forEach(a => { const t = a.at + 6 * CARE_D; if (t > now && id < 50) out.push({ id: id++, title: `Last chance for your ${petName(a.k)} 🥺`, body: `Plant something today, or your ${petName(a.k)} will leave for good.`, at: t }); });
  while (total() > 0 && id < 48) { const at = last + (8 + leftN) * CARE_D, p = careOrder().find(x => here[x[0]] > 0); here[p[0]]--; leftN++;
    if (at > now) out.push({ id: id++, title: `Your ${p[1]} left your garden 😢`, body: "Plant something within 7 days to bring it back.", at });
    const fin = at + 6 * CARE_D; if (fin > now) out.push({ id: id++, title: `Last chance for your ${p[1]} 🥺`, body: `Plant something today, or your ${p[1]} will leave for good.`, at: fin }); }
  return out;
}
const beeBonus = f => 1 + .05 * careHere(f, "bee") + .10 * careHere(f, "songbird");
const growMul = f => 1 - .05 * (careHere(f, "monarch") + careHere(f, "bluefly")) - .10 * careHere(f, "hummingbird");
const pickXP = (sd, f) => Math.max(1, Math.round(sellXP(sd) * (1 + .05 * careHere(f, "dragonfly"))));''')

# wilted flowers in the beds and areas
rep('const left = p && st !== "ready" ? fmtLeft(p.at + p.ms - Date.now()) : "";', 'const left = p && st === "wilted" ? "🥀 Wilted" : p && st !== "ready" ? fmtLeft(p.at + p.ms - Date.now()) : "";')
rep('st === "empty" ? "tap to plant" : st === "ready" ? "ready to pick" : "growing, " + left + " left"', 'st === "empty" ? "tap to plant" : st === "ready" ? "ready to pick" : st === "wilted" ? "wilted" : "growing, " + left + " left"')
rep('if (tm && p) tm.textContent = fmtLeft(p.at + p.ms - Date.now());', 'if (tm && p && st !== "wilted") tm.textContent = fmtLeft(p.at + p.ms - Date.now());')
rep('<small>${st === "ready" ? "🌸 Ready to pick" : "⏳ " + fmtLeft(p.at + p.ms - Date.now())}</small>', '<small>${st === "ready" ? "🌸 Ready to pick" : st === "wilted" ? "🥀 Wilted" : "⏳ " + fmtLeft(p.at + p.ms - Date.now())}</small>')
rep('''    } else if (st === "ready") {
      pickPlot(i, btn);
    } else {''', '''    } else if (st === "ready") {
      pickPlot(i, btn);
    } else if (st === "wilted") {
      sheetShow(`<img class="fpic wilted" alt="" src="${plotImg(p, st)}"><h3>🥀 ${sd ? sd.n : "This flower"} wilted</h3><p>It was not picked within ${careFresh(f) / CARE_H} hours of blooming, so it can't be picked anymore.</p>
        <div class="btns col"><button class="btn" id="sRm">Remove wilted flower</button><button class="btn alt" data-x>Keep it for now</button></div>`,
        c => c.querySelector("#sRm").onclick = () => { s.plots[i] = null; persist(); sheet.hidden = true; sfx("dirt"); render(); });
    } else {''')
rep('</head>', '''<style>/* GARDEN_CARE_PATCH: wilted flowers droop and turn brown-grey */
.farm .fplot img.fpl.wilted,.farm img.fxpl.wilted{filter:grayscale(.65) brightness(.72) sepia(.25);transform:rotate(-14deg) scaleY(.82);transform-origin:50% 100%;animation:none!important}
.fxslot.wilted img,.fpic.wilted{filter:grayscale(.65) brightness(.72) sepia(.25)}
.fpt .faway{display:block;color:#c0392b;font-style:normal;font-size:.78em;font-weight:700}
.lbscroll{max-height:50vh;overflow-y:auto;-webkit-overflow-scrolling:touch;margin:0 -4px;padding:0 4px}
.lbjoin{color:#c2185b;font-weight:800;text-align:center;margin:8px 0 0}.lbjoin small{display:block;color:#8a5e6e;font-weight:700}
</style>
</head>''')
# picking XP (Dragonfly)
rep('const sd = SEEDS[p.b], xp = sellXP(sd), wb = sd.t === "water" ? 1 : 0;', 'const sd = SEEDS[p.b], xp = pickXP(sd, f), wb = sd.t === "water" ? 1 : 0;')
rep('f.inv[p.b] = (f.inv[p.b] || 0) + 1; xp += sellXP(sd);', 'f.inv[p.b] = (f.inv[p.b] || 0) + 1; xp += pickXP(sd, f);')
rep('const gain = Math.round(sd.gain * beeBonus(f)), xp = sellXP(sd), wb', 'const gain = Math.round(sd.gain * beeBonus(f)), xp = pickXP(sd, f), wb')
# planting brings animals back
rep('''          persist(); sfx("dirt"); track("garden_plant_all", { n: again.plan.length, bouquet: no }); render();
          sheetShow(`<h3>🌱 Planted ${again.plan.length} seed${again.plan.length > 1 ? "s" : ""}!</h3><p>They are growing in your garden. Come back when they bloom.</p>''',
    '''          const back = carePlanted(f); persist(); sfx("dirt"); track("garden_plant_all", { n: again.plan.length, bouquet: no }); render();
          sheetShow(`<h3>🌱 Planted ${again.plan.length} seed${again.plan.length > 1 ? "s" : ""}!</h3><p>They are growing in your garden. Come back when they bloom.</p>${back.length ? `<p>${careBackText(back)}</p>` : ""}''')
rep('''s.plots[i] = { b: k, at: Date.now(), ms: Math.round(sd.min * 60000 * growMul(f)) }; persist(); sheet.hidden = true; sfx("dirt"); track("garden_plant", { flower: k }); render();''',
    '''s.plots[i] = { b: k, at: Date.now(), ms: Math.round(sd.min * 60000 * growMul(f)) }; const back = carePlanted(f); persist(); sheet.hidden = true; sfx("dirt"); track("garden_plant", { flower: k }); render();
          if (back.length) sheetShow(`<h3>🐝 Welcome back!</h3><p>${careBackText(back)}</p><div class="btns"><button class="btn" data-x>OK</button></div>`);''')
# the store shows who is away; only animals in the garden are drawn
rep('<em>${n ? `You have ${n}${p[4] > 1 ? ` of ${p[4]}` : ""}` : ""}</em>', '<em>${n ? `You have ${n}${p[4] > 1 ? ` of ${p[4]}` : ""}` : ""}</em>${careAwayN(f, p[0]) ? `<em class="faway">${careAwayN(f, p[0])} left your garden · plant something to bring ${careAwayN(f, p[0]) > 1 ? "them" : "it"} back</em>` : ""}')
rep('PETS.forEach(p => { for (let k = 0; k < petCount(f, p[0]) * (p[0] === "firefly" ? 5 : 1); k++) {', 'PETS.forEach(p => { for (let k = 0; k < careHere(f, p[0]) * (p[0] === "firefly" ? 5 : 1); k++) {')
# opening the garden: animals that left / went for good
rep('''  const f = visit ? visit.farm : farm();

  const old = document.getElementById("gardenView");''', '''  const f = visit ? visit.farm : farm();
  const careEv = visit ? [] : careTick(f); if (careEv.length) persist();   // before the animals are drawn: only those still here

  const old = document.getElementById("gardenView");''')
rep('''  if (visit) {} else if (!f.seen) { f.seen = 1; persist();''', '''  if (careEv.length) { sheetShow(`<h3>😢 ${careEv.every(e => e.gone) ? "Animals left for good" : "Your animals are leaving"}</h3>${careEventText(careEv)}<div class="btns"><button class="btn" data-x>OK</button></div>`); }
  else if (visit) {} else if (!f.seen) { f.seen = 1; persist();''')
# reminders
rep('''  try { if (N.cancel) N.cancel([1, 2, 3]); N.schedule(list); } catch (e) {}''', '''  try { const f = farm(); careTick(f); persist(); list.push(...careNotes(f)); } catch (e) {}
  try { if (N.cancel) N.cancel([1, 2, 3, ...Array.from({ length: 45 }, (_, i) => 5 + i)]); N.schedule(list); } catch (e) {}''')
# leaderboard: everyone at Level 100 and up
i = src.index("async function boardData(n) {"); j = src.index("function boardCard(mapEl, onClose) {")
src = src[:i] + '''const BOARD_MIN = 100;
async function boardData() {   // everyone at Max Level 100 and up, ranked by gold, silver, bronze (ties share a rank)
  const chs = Promise.all(Array.from({ length: Math.ceil(LEVELS.length / 25) }, (_, ch) => topChapter(ch).catch(() => null)));
  const profs = window.FlowerFeverSocial && window.FlowerFeverSocial.fromLv ? window.FlowerFeverSocial.fromLv(BOARD_MIN, 500) : Promise.resolve([]);
  const med = {}; for (const d of await chs) { if (!d) continue; for (const k of Object.keys(d)) topClean(d[k]).forEach((t, i) => { (med[t.p] = med[t.p] || [0, 0, 0])[i]++; }); }
  const blocked = new Set(save.blocked || []), isFr = p => (save.friends || []).some(y => y.p === p);
  const rows = (await profs).filter(x => x.id !== save.pid && !blocked.has(x.id) && !(x.data.hide && !isFr(x.id)))
    .map(x => { const m = med[x.id] || [0, 0, 0]; return { p: x.id, n: String(x.data.name || "Player").slice(0, 16), g: m[0], s: m[1], b: m[2], lv: Math.floor(x.data.lv || 0) }; });
  const mm = med[save.pid] || [0, 0, 0], mine = { p: save.pid, n: String(save.nick || "Player").slice(0, 16), g: mm[0], s: mm[1], b: mm[2], lv: save.unlocked || 1 };
  if (mine.lv >= BOARD_MIN) rows.push(mine);
  rows.sort((a, b) => b.g - a.g || b.s - a.s || b.b - a.b || b.lv - a.lv);
  rows.forEach((r, i) => { const pr = rows[i - 1]; r.rank = pr && pr.g === r.g && pr.s === r.s && pr.b === r.b ? pr.rank : i + 1; });
  return { top: rows, me: mine.lv >= BOARD_MIN ? null : mine };
}
''' + src[j:]
rep('<p class="lbsub">Medals = 1st, 2nd, 3rd places in level Top 3</p>', '<p class="lbsub">Players at Level 100 and up · Medals = 1st, 2nd, 3rd places in level Top 3</p>')
rep('''  boardData(10).then(({ top, me }) => {
    if (!c.isConnected) return;
    c.innerHTML = shell(!top.length ? `<p class="lbmsg">No medals yet. Get into a level's Top 3 to be the first!</p>`
      : `<div class="lbrow lbhead"><b>#</b><span class="lbn">Player</span><i>🥇</i><i>🥈</i><i>🥉</i><em>Max Lv</em></div>` + top.map(r => row(r, r.p === save.pid)).join("") + (me ? `<p class="lbdots">⋯</p>` + row(me, true) : ""));''',
    '''  boardData().then(({ top, me }) => {
    if (!c.isConnected) return;
    c.innerHTML = shell((!top.length ? `<p class="lbmsg">No players at Level 100 yet. Be the first!</p>`
      : `<div class="lbrow lbhead"><b>#</b><span class="lbn">Player</span><i>🥇</i><i>🥈</i><i>🥉</i><em>Max Lv</em></div><div class="lbscroll">` + top.map(r => row(r, r.p === save.pid)).join("") + `</div>`)
      + (me ? `<p class="lbjoin">Reach Level 100 to join the Leaderboard<small>You are at Level ${me.lv}</small></p>` : ""));
    const mineRow = c.querySelector(".lbscroll .lbrow.me"); if (mineRow) { const sc = c.querySelector(".lbscroll"); sc.scrollTop = mineRow.offsetTop - sc.offsetTop - sc.clientHeight / 2; }''')
path.write_text(src, encoding="utf-8"); print("care applied")
