"""Valentine promo like the native Android app (Dec 24-25):
- Every morning in February at 9:07 a notification "A free Valentine bouquet 💝 / Pick a free bouquet, add a sweet
  message, and send it to someone you care about." until the player has picked their free bouquet that year.
- Tapping it (or the garden) opens the free-bouquet picker: any bouquet of the albums, once a year; it becomes made.
- Its message is free all February. Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "VALENTINE_PATCH" in src: print("valentine already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-valentine: anchor not found: " + a[:80])
    src = src.replace(a, b)
# message free for the Valentine bouquet in February
rep('    const cur = f.bmsg[b.no], free = cur && Date.now() - cur.at < MSG_FREE_MS;',
    '    const cur = f.bmsg[b.no], free = valMsgFree(b) || (cur && Date.now() - cur.at < MSG_FREE_MS);')
rep('          } else f.bmsg[b.no].t = v;', '          } else f.bmsg[b.no] = Object.assign(f.bmsg[b.no] || { at: Date.now() }, { t: v });')
rep('<button class="btn" id="mUse">${free ? "Use message · free"', '<button class="btn" id="mUse">${free ? (valMsgFree(b) ? "Use message · free 💝" : "Use message · free")')
rep('<button class="btn alt" id="sMsg">${m ? "✏️ Change message" : `', '<button class="btn alt" id="sMsg">${m ? "✏️ Change message" : valMsgFree(b) ? "✏️ Add a message · free 💝" : `')
rep('  function messageSheet(b) {', '''  /* VALENTINE_PATCH: the free February bouquet */
  const valYearNow = () => new Date().getFullYear(), valOpen = () => new Date().getMonth() === 1;
  function valMsgFree(b) { return f.valYear === valYearNow() && f.valNo === b.no && valOpen(); }
  function valentineSheet(pg) {
    area = null;
    if (f.valYear === valYearNow()) { const mine = BQ.find(b => b.no === f.valNo);
      sheetShow(`<h3>💝 Happy Valentine's Day</h3><p class="fsub">You already picked your free bouquet this year.</p><div class="btns col">${mine ? `<button class="btn" id="vSee">💐 See my bouquet</button>` : ""}<button class="btn alt" data-x>Close</button></div>`,
        c => { const s = c.querySelector("#vSee"); if (s) s.onclick = () => bouquetCard(mine); }); return; }
    if (!valOpen()) { sheetShow(`<h3>💝 Valentine's gift</h3><p class="fsub">The free bouquet is a Valentine gift for February.</p><div class="btns"><button class="btn alt" data-x>Close</button></div>`); return; }
    const page = Math.max(0, Math.min(BQA.length - 1, pg || 0)), list = BQ.filter(b => b.album === page), A = BQA[page] || { n: "" };
    sheetShow(`<h3>💝 A free bouquet for you</h3><p class="fsub">Pick one, add a sweet message, and send it to someone you care about. You can pick only one.</p>
      <div class="falbh"><button class="fpg" id="vPrev" ${page ? "" : "disabled"} aria-label="Previous album">◀</button><div><h3>${A.n}</h3></div><button class="fpg" id="vNext" ${page < BQA.length - 1 ? "" : "disabled"} aria-label="Next album">▶</button></div>
      <div class="falb">${list.map(b => `<button class="fstk made" data-no="${b.no}" aria-label="${b.n}"><img class="fsimg" alt="" src="${b.img}"></button>`).join("")}</div>
      <div class="btns"><button class="btn alt" data-x>Later</button></div>`,
      c => { c.querySelector("#vPrev").onclick = () => valentineSheet(page - 1); c.querySelector("#vNext").onclick = () => valentineSheet(page + 1);
        c.querySelectorAll(".fstk").forEach(x => x.onclick = () => valentinePick(BQ.find(b => b.no === +x.dataset.no), page)); });
  }
  function valentinePick(b, page) {
    sheetShow(`<img class="fpic fstkpic" alt="" src="${b.img}"><h3>${b.n}</h3><p class="fsub">${b.occ}</p><p class="fsub">This is your free Valentine bouquet. You can pick only one.</p>
      <div class="btns col"><button class="btn" id="vPick">💝 Pick this one</button><button class="btn alt" id="vBack">Back</button></div>`,
      c => { c.querySelector("#vBack").onclick = () => valentineSheet(page);
        c.querySelector("#vPick").onclick = () => { if (f.valYear === valYearNow()) { valentineSheet(); return; }
          f.valYear = valYearNow(); f.valNo = b.no; if (!f.stk[b.no]) f.stk[b.no] = 1; persist(); sfx("win"); track("valentine_pick", { no: b.no }); valentineNotes(); bouquetCard(b); }; });
  }
  if (!visit) window.__valentine = valentineSheet;
  function messageSheet(b) {''')
# notifications + opening from them, at the top level
rep('function showMyGarden(onClose, plantCh, visit) {', '''/* VALENTINE_PATCH: February mornings at 9:07 until the free bouquet is picked (ids 7001-7029) */
const VAL_IDS = Array.from({ length: 29 }, (_, i) => 7001 + i);
function valentineNotes() {
  const N = window.FlowerFeverNotify; if (!N || typeof N.schedule !== "function") return;
  const now = new Date(); let y = now.getFullYear(); if (now.getMonth() > 1) y++;
  const fm = (save.farm || {}); N.cancel(VAL_IDS);
  if (fm.valYear === y) return;
  const list = []; for (let d = 1; d <= 29; d++) { const at = new Date(y, 1, d, 9, 7, 0); if (at.getMonth() !== 1 || at <= now) continue;
    list.push({ id: 7000 + d, title: "A free Valentine bouquet 💝", body: "Pick a free bouquet, add a sweet message, and send it to someone you care about.", at: at.getTime() }); }
  if (list.length) N.schedule(list);
}
function openValentine() { if (document.getElementById("gardenView")) { if (window.__valentine) window.__valentine(); return; }
  const first = !(save.farm && save.farm.seen);   // a first garden visit shows its tour first; the notification comes again tomorrow
  hide(); showMyGarden(() => showHome()); if (!first) setTimeout(() => { if (window.__valentine) window.__valentine(); }, 700); }
setTimeout(() => { try { valentineNotes();
  const LN = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.LocalNotifications;
  if (LN) LN.addListener("localNotificationActionPerformed", e => { const id = e && e.notification && e.notification.id; if (id >= 7001 && id <= 7029) setTimeout(openValentine, 800); });
} catch (e) {} }, 4000);
function showMyGarden(onClose, plantCh, visit) {''')
path.write_text(src, encoding="utf-8")
print("valentine patch applied")
