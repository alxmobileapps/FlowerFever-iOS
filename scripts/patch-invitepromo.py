"""Like the native Android app (Dec 24): every 25 levels, 1.8 s after the win, a popup "Invite your friends and get 10
free diamonds!" with "📤 Invite friends" (shares the Android link with this player's referral, the iPhone link, and the
Player ID to enter in Profile) and "Later". The reward itself comes from patch-invite.py. Runs last."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "INVITE_PROMO_PATCH" in src: print("invite promo already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-invitepromo: anchor not found: " + a[:80])
    src = src.replace(a, b)
rep('  if (!wasCh) lvTopSubmit(levelIdx, score).then(r => { if (r) winRosette(r); });',
    '  if (!wasCh) lvTopSubmit(levelIdx, score).then(r => { if (r) winRosette(r); });\n  if (!wasCh && SOC() && (levelIdx + 1) % 25 === 0) setTimeout(invitePromo, 1800);   /* INVITE_PROMO_PATCH */')
rep('function winRosette(rank) {', '''async function inviteShare() {
  socEnsure();
  const text = `Play Flower Fever with me! 🌷\\nAndroid: https://play.google.com/store/apps/details?id=com.alxmobileapps.flowerfever&referrer=${encodeURIComponent("ref=" + save.pid)}\\niPhone: https://apps.apple.com/ph/app/flower-fever-match-3/id6835387214\\nNew players: tap Profile, then "Who invited you?" and enter my Player ID ${pidShow(save.pid)}`;
  const Shr = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.Share;
  try { if (Shr) await Shr.share({ title: "Flower Fever", text, dialogTitle: "Invite friends" }); else if (navigator.share) await navigator.share({ text }); else await navigator.clipboard.writeText(text); } catch (e) {}
}
function invitePromo(tries) {
  tries = tries || 0; if (document.querySelector(".invpromo")) return;
  const card = document.querySelector(".wincard"), shown = card && !overlay.hidden && card.isConnected && getComputedStyle(card).display !== "none";
  // another window (the garden promo, a video offer) is up: wait for the win card to come back, for a minute at most
  const other = !shown || document.querySelector(".gpromo") || [...document.querySelectorAll(".card")].some(c => c !== card && c.isConnected && c.offsetParent !== null);
  if (other) { if (tries < 60 && (card || tries < 5)) setTimeout(() => invitePromo(tries + 1), 1000); return; }
  sfx("pick"); track("invite_promo_show", {});
  const d = document.createElement("div"); d.className = "plcard invpromo"; d.style.position = "fixed";
  d.innerHTML = `<div class="plin"><div style="font-size:56px;line-height:64px">🎁</div><h3 style="margin:6px 6px;font:800 22px/1.2 var(--display);color:#5a2e44">Invite your friends and get 10 free diamonds!</h3>
    <p style="margin:0 0 12px;font:700 15px/1.35 var(--body);color:#7a4a5e">You get <span class="invg">${GEM_SVG}</span><b>10</b> for every friend who installs Flower Fever and reaches Level 5.</p>
    <div class="btns"><button class="btn" data-a="go">📤 Invite friends</button><button class="btn alt" data-a="later">Later</button></div></div>`;
  document.body.appendChild(d);
  d.onclick = e => { const a = e.target.closest("[data-a]"); if (!a) return; d.remove(); if (a.dataset.a === "go") { track("invite_promo_share", {}); inviteShare(); } };
}
function winRosette(rank) {''')
i = src.rfind("</style>"); src = src[:i] + ".invg svg{width:1.15em;height:1.15em;vertical-align:-.22em;margin:0 2px}\n" + src[i:]
path.write_text(src, encoding="utf-8")
print("invite promo patch applied")
