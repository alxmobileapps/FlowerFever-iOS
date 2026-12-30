"""Account rules like the native Android app (Dec 28 + Dec 30).
1. Signing in on a phone whose game is not this account's (a new install, or another account's game): if the account
   has progress and is at least as far, the account's game comes back whole (levels, stars, diamonds, garden, Player
   ID); purchases made on this phone stay. The same account's phone keeps the best of both (play done offline).
2. The one-time upload of old best scores to the level Top 3 lists runs once per Player ID, and again after a sign-in
   brings a game back (a new install had marked it done before the account's levels came back).
3. Signing out saves to the account first (if that fails, nothing happens), then removes the game from this phone:
   only purchases, "training done" and the settings stay; the app starts again like a new install. Otherwise the next
   account signed in on this phone would take the game over.
Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "ACCOUNT_RULES_PATCH" in src: print("account already applied"); raise SystemExit(0)
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit("patch-account: anchor not found: " + a[:80])
    src = src.replace(a, b)

rep('async function cloudRestore(code) {', '''/* ACCOUNT_RULES_PATCH */
const saveProgress = x => (x.unlocked || 1) > 1 || Object.keys(x.stars || {}).length > 0 || ((x.farm && x.farm.xp) || 0) > 0;
function restoreSave(local, cloud, uid) {
  const linked = "acctUid" in local ? local.acctUid === uid : !!local.acctAt;
  if (linked || !saveProgress(cloud) || (local.unlocked || 1) > (cloud.unlocked || 1)) return mergeSaves(local, cloud);
  const m = JSON.parse(JSON.stringify(cloud));
  m.noAds = !!(local.noAds || cloud.noAds); m.starterBought = !!(local.starterBought || cloud.starterBought);
  if (local.trained || cloud.trained) m.trained = 1;   // the Level 1 training was already done on this phone
  m.savedAt = Math.max(local.savedAt || 0, cloud.savedAt || 0); m.acctUid = uid;
  return m;
}
const freshAfterSignOut = old => { const f = { unlocked: 1, stars: {}, boost: { shovel: 0, swap: 0, shuffle: 0 }, adOnly: true };
  for (const k of ["noAds", "starterBought", "trained"]) if (k in old) f[k] = old[k]; return f; };
async function cloudRestore(code) {''')

rep('    if (cloud) { const merged = mergeSaves(save, cloud); Object.keys(save).forEach(k => delete save[k]); Object.assign(save, merged); try { localStorage.setItem("petalpop.v1", JSON.stringify(save)); } catch (e) {} }',
    '''    if (cloud) { const merged = restoreSave(save, cloud, A.user.uid); Object.keys(save).forEach(k => delete save[k]); Object.assign(save, merged); try { localStorage.setItem("petalpop.v1", JSON.stringify(save)); } catch (e) {} setTimeout(() => lvTopBackfill(), 3000); }
    if (save.acctUid !== A.user.uid) { save.acctUid = A.user.uid; try { localStorage.setItem("petalpop.v1", JSON.stringify(save)); } catch (e) {} }''')

rep('''async function lvTopBackfill() {   // once: the best scores already on this phone
  if (save.topUp || !SOC() || !save.pid || save.hideMe) return;''', '''let lvTopBusy = false;
async function lvTopBackfill() {   // once per Player ID: the best scores already on this phone
  if (lvTopBusy || save.topUpP === save.pid || !SOC() || !save.pid || save.hideMe) return;
  lvTopBusy = true; try { await lvTopBackfillNow(); } finally { lvTopBusy = false; }
}
async function lvTopBackfillNow() {
  const myPid = save.pid;''')
rep('''    } catch (e) { return; }   // offline: try again next time the app opens
    await new Promise(r => setTimeout(r, 1500));
  }
  save.topUp = 1; persist();''', '''    } catch (e) { return; }   // offline: try again next time the app opens
    await new Promise(r => setTimeout(r, 1500)); if (save.pid !== myPid) return;   // another game was brought back meanwhile
  }
  save.topUp = 1; save.topUpP = myPid; persist();''')

rep('<h2>Sign out?</h2><p>Your progress stays on this phone. It stops saving to your account until you sign in again.</p>',
    '<h2>Sign out?</h2><p>Your progress is saved to your account and will be removed from this phone. Sign in again to get it back.</p>')
rep('e2.querySelector("#oYes").onclick = async () => { await acctSave(); acctReady = false; await ACCT().signOut(); track("sign_out", {}); again(); };',
    '''e2.querySelector("#oYes").onclick = async () => { const A = ACCT();
      while (acctWriting) { try { await acctWriting; } catch (e) {} }
      let ok = false; try { ok = acctReady && !!(A && A.user) && await acctSaveNow(A); } catch (e) { ok = false; }
      if (!ok) { show(`<div class="ribbon">Your account</div><h2>Can't reach your account</h2><p>Connect to the internet and try again. Nothing was removed.</p><div class="btns"><button class="btn" id="oOk">OK</button></div>`, e3 => e3.querySelector("#oOk").onclick = again); return; }
      acctReady = false; await A.signOut(); track("sign_out", {});
      clearTimeout(acctTimer); clearTimeout(cloudTimer);
      try { localStorage.setItem("petalpop.v1", JSON.stringify(freshAfterSignOut(save))); localStorage.removeItem("petalpop.level"); } catch (e) {}
      window.persist = () => {}; location.reload(); };''')
path.write_text(src, encoding="utf-8"); print("account applied")
