"""Invites from friends (Flower Fever native Android sends the invites; iPhone players can be invited too).
1. Profile: new players (up to Level 5) see "Who invited you?" and type the friend's Player ID.
2. After Level 5 the inviter is told, once per phone: devices/<code of this phone> is created first (it can only be
   created once, so a second account on the same phone does not count), then profiles/<inviter>/invites/<my ID>.
   The phone code is a one-way hash of an id the app keeps in the iPhone Keychain (window.FF_DEVICE, set by
   MainViewController); the raw id never leaves the phone.
3. iPhone players who invited someone get 10 diamonds for each friend who reached Level 5 (claimed like gifts).
Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "INVITE_PATCH" in src: print("invite already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-invite: anchor not found: " + a[:80])
    src = src.replace(a, b)

# --- logic ---
rep('''/* --- water gifts --- */
let socWaterNews = null;''', '''/* INVITE_PATCH: invites (10 diamonds for each invited friend who reaches Level 5; one count per phone) */
const INVITE_GEMS = 10, INVITE_LEVEL = 5;
let socInviteNews = null;
async function inviteDeviceKey() {
  const id = window.FF_DEVICE || ""; if (!id) return "";
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("ff-device-v1:" + id));
  return Array.from(new Uint8Array(h)).map(b => b.toString(16).padStart(2, "0")).join("").slice(0, 32);
}
async function inviteSet(code) {
  const S = SOC(); if (!S) return "Friends' gardens work in the Flower Fever app.";
  const by = pidParse(code); if (!by) return "That doesn't look like a Player ID.";
  socEnsure(); if (by === save.pid) return "That's your own Player ID.";
  if (save.unlocked > INVITE_LEVEL + 1) return "This is only for new players.";
  let p = null; try { p = await S.get("profiles/" + by); } catch (e) { return "No connection. Try again."; }
  if (!p) return "No player with that ID.";
  save.refBy = by; save.refByName = String(p.name || "").slice(0, 16); persist(); return "";
}
async function inviteReport() {
  const S = SOC(); if (!S || !save.refBy || save.refDone || !save.pid || save.unlocked <= INVITE_LEVEL) return;
  const dev = await inviteDeviceKey(); if (!dev) return;
  // after a refusal, try again at most every 6 hours (the rules may not be live yet); give up after 60 days
  if (save.refTry && Date.now() - save.refTry < 6 * 3600e3) return;
  if (!save.refFirst) { save.refFirst = Date.now(); persist(); }
  const denied = e => /permission/i.test(String(e && (e.code || e.message || e)));
  // the phone record may already be ours from an earlier try that lost its connection before the invite was written:
  // a refusal here is not the end — the invite write decides (the rules accept it only if the record is ours)
  try { await S.set("devices/" + dev, { by: save.refBy, p: save.pid, at: Date.now() }); }
  catch (e) { if (!denied(e)) return; }
  try { await S.set(`profiles/${save.refBy}/invites/${save.pid}`, { from: save.pid, name: String(save.nick || "").slice(0, 16), dev, at: Date.now() }); save.refDone = 1; persist(); }
  catch (e) { if (denied(e)) { save.refTry = Date.now(); if (Date.now() - save.refFirst > 60 * 864e5) save.refDone = 1; persist(); } }
}
async function socClaimInvites() {
  const S = SOC(); if (!S || !save.pid) return;
  let docs; try { docs = await S.list(`profiles/${save.pid}/invites`); } catch (e) { return; }
  const names = [];
  for (const w of docs) { try { await S.del(`profiles/${save.pid}/invites/${w.id}`); } catch (e) { continue; }
    const d = w.data || {}; save.gems = (save.gems || 0) + INVITE_GEMS; names.push(String(d.name || "A friend").slice(0, 16));
    if (d.from) addFriend({ p: d.from, n: String(d.name || "").slice(0, 16) }); }
  if (names.length) { persist(); socInviteNews = [...(socInviteNews || []), ...names]; track("invite_reward", { n: names.length }); }
}
setInterval(() => { if (socInviteNews && homeOpen && overlay.hidden && !document.getElementById("gardenView")) {
  const l = socInviteNews; socInviteNews = null; sfx("create");
  show(`<div class="ribbon">Invite reward</div><div style="font-size:52px;line-height:60px;text-align:center">🎉</div>
    <h2>${l.length === 1 ? socEsc(l[0]) : l.length + " friends"} reached Level 5!</h2>
    <p class="sub">You got 💎<b>${INVITE_GEMS * l.length}</b> for inviting them.</p>
    <div class="btns"><button class="btn" id="invOk">Yay!</button></div>`, el => { el.querySelector("#invOk").onclick = () => { hide(); showHome(); }; });
} }, 2500);

/* --- water gifts --- */
let socWaterNews = null;''')
rep('try { do { socAgain = false; await socClaimWater(); await socClaimCoins(); await socClaimFlowers(); } while (socAgain); }',
    'try { do { socAgain = false; await socClaimWater(); await socClaimCoins(); await socClaimFlowers(); await socClaimInvites(); inviteReport(); } while (socAgain); }')
rep('for (const k of ["water", "coins", "flowers"])', 'for (const k of ["water", "coins", "flowers", "invites"])')
rep('''  if (!wasCh) save.unlocked = Math.max(save.unlocked, Math.min(LEVELS.length, levelIdx + 2));''',
    '''  if (!wasCh) save.unlocked = Math.max(save.unlocked, Math.min(LEVELS.length, levelIdx + 2));
  if (!wasCh && levelIdx + 1 >= INVITE_LEVEL) inviteReport();   // INVITE_PATCH''')

# --- Profile: Who invited you? ---
rep('''    ${socProfileBox()}
    ${acctBox()}''', '''    ${socProfileBox()}
    ${SOC() && save.unlocked <= INVITE_LEVEL + 1 ? (save.refBy ? `<div class="cloudbox"><b>🎁 Invited by ${socEsc(save.refByName || pidShow(save.refBy))}</b></div>`
      : `<div class="cloudbox"><b>🎁 Who invited you?</b><div style="display:flex;gap:8px;margin:8px 0 4px;width:100%;box-sizing:border-box"><input id="invCode" maxlength="9" placeholder="FF-ABC234" autocapitalize="characters" autocomplete="off" style="flex:1;width:auto;min-width:0;box-sizing:border-box;margin:0;height:44px;border:2px solid #f3b6cc;border-radius:14px;padding:0 12px;font:800 20px/1 monospace;letter-spacing:.15em;text-align:center;color:#7a3a55"><button class="btn" id="invOk" style="flex:none;width:auto;min-width:0;margin:0;padding:0 18px;height:44px">OK</button></div><span id="invMsg">Enter your friend's Player ID</span></div>`) : ""}
    ${acctBox()}''')
rep('''    socProfileWire(el, () => showProfile(back));
  });
}''', '''    socProfileWire(el, () => showProfile(back));
    const io = el.querySelector("#invOk"), ic = el.querySelector("#invCode");
    if (io && ic) io.onclick = async () => { io.disabled = true; const m = await inviteSet(ic.value); io.disabled = false;
      if (!m) { try { ic.blur(); } catch (e) {} showProfile(back); } else el.querySelector("#invMsg").textContent = m; };
  });
}''')

path.write_text(src, encoding="utf-8")
print("invite patch applied")
