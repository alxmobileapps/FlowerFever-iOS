"""Lifeline rules (Jan 2, 2027, the user's words), like the native Android app:
- Free swap: a Rainbow flower only changes place; its power does not go off. (Switch already only moves flowers.)
- Instant power-up: tapping a flower that is already a power-up does nothing, and the diamonds (or the free lifeline)
  are only taken when a flower really becomes a power-up.
Runs last."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "LIFELINE_RULES_PATCH" in src: print("lifelines already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-lifelines: anchor not found (%d): %s" % (src.count(a), a[:90]))
    src = src.replace(a, b)
rep('''  const ka = kind(a), kb = kind(b); moveMult = comboMult(ka, kb);
  if (ka === "bomb" || kb === "bomb" || (ka !== "normal" && kb !== "normal")) {''', '''  const ka = kind(a), kb = kind(b); moveMult = comboMult(ka, kb);
  /* LIFELINE_RULES_PATCH: Free swap — a Rainbow flower only changes place */
  if (forced && (ka === "bomb" || kb === "bomb")) { moveMult = 1; useMove(true); if (findGroups().length) await resolve([[r2, c2], [r1, c1]]); await afterTurn(); return; }
  if (ka === "bomb" || kb === "bomb" || (ka !== "normal" && kb !== "normal")) {''')
rep('''async function useBooster(m) {
  if (busy || reminderOpen) return;
  if (boosterMode === m) { boosterMode = null; syncTray(); return; }''', '''let magicPay = null;   // Instant power-up: "gem" or "free", taken only when a flower really becomes a power-up
async function useBooster(m) {
  if (busy || reminderOpen) return;
  if (boosterMode === m) { boosterMode = null; magicPay = null; syncTray(); return; }
  magicPay = null;   // a new choice: nothing carried over from an earlier one''')
rep('''      addGems(-lifePrice()); lifePaidUses++;
    }
    else if (how === "gem") { addGems(-lifePrice()); lifePaidUses++; }
    else if (how === "free") { save.freeLife = freeLives() - 1; persist(); }''', '''      if (m === "magic") magicPay = "gem"; else { addGems(-lifePrice()); lifePaidUses++; }
    }
    else if (how === "gem") { if (m === "magic") magicPay = "gem"; else { addGems(-lifePrice()); lifePaidUses++; } }
    else if (how === "free") { if (m === "magic") magicPay = "free"; else { save.freeLife = freeLives() - 1; persist(); } }''')
rep('''    hide(); busy = false; lastInput = T(); lifelineCredit(true);
  }''', '''    hide(); busy = false; lastInput = T(); if (!magicPay) lifelineCredit(true);
  }''')
rep('''  busy = true; boosterMode = null; lifelineCredit(false); syncTray(); chainCount = 0;
  const type = grand() < .2 ? "bomb" : ["stripeH", "stripeV", "wrap", "bee"][grnd(4)];''', '''  if (magicPay === "gem" && (save.gems || 0) < lifePrice()) { boosterMode = null; magicPay = null; syncTray(); useBooster("magic"); return; }
  if (magicPay === "gem") { addGems(-lifePrice()); lifePaidUses++; } else if (magicPay === "free") { save.freeLife = Math.max(0, freeLives() - 1); persist(); }
  magicPay = null;
  busy = true; boosterMode = null; lifelineCredit(false); syncTray(); chainCount = 0;
  const type = grand() < .2 ? "bomb" : ["stripeH", "stripeV", "wrap", "bee"][grnd(4)];''')
path.write_text(src, encoding="utf-8"); print("lifelines applied")
