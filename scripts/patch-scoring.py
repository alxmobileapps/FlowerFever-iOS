"""Scoring like the native Android app (Dec 26-27). Runs last (edits the final page).
- A move that combines 2 Striped blooms, 2 Bouquets or 2 Busy bees scores x2; a Rainbow flower + any power-up (Petal
  Storm = 2 Rainbow flowers too) scores x3, on top of the cascade multiplier.
- Each "Unbelievable!" adds 5,000.
- After the Flower Shower the round title multiplies the score: Amazing x1.1, Magnificent x1.2, Phenomenal x1.3.
- Star targets recalibrated for this scoring (scripts/data/native-stars.json, same as the native app; only used when the
  level's moves match)."""
import json
from pathlib import Path
root = Path(__file__).resolve().parent
path = root.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "SCORING_PATCH" in src: print("scoring already applied"); raise SystemExit(0)
def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit("patch-scoring: anchor not found: " + a[:80])
    src = src.replace(a, b)
data = json.loads((root / "data" / "native-stars.json").read_text())
rep('function ppp() { return Math.round(20 * Math.max(1, comboLevel) * (inShower ? 1.2 : 1)); }',
    '''/* SCORING_PATCH */
let moveMult = 1;
function comboMult(ka, kb) { return (ka === "bomb" && kb !== "normal") || (kb === "bomb" && ka !== "normal") ? 3 : (ka === kb && ["stripe", "wrap", "bee"].includes(ka)) ? 2 : 1; }
function ppp() { return Math.round(20 * Math.max(1, comboLevel) * moveMult * (inShower ? 1.2 : 1)); }
function titleBonus() { const t = TITLES.find(([n]) => roundMaxCascade >= n); if (!t) return; const k = 1 + t[2] / 10;
  score = Math.round(score * k); popups.push({ x: COLS / 2, y: ROWS * .42, text: "×" + k, color: "#c48a00", t0: T() }); updateHud(); }
const NATIVE_STARS = ''' + json.dumps(data, separators=(",", ":")) + ''';
LEVELS.forEach((lv, i) => { if (NATIVE_STARS.moves[i] === lv.moves && NATIVE_STARS.stars[i]) lv.stars = NATIVE_STARS.stars[i].slice(); });''')
rep('busy = true; selected = null; hint = null; lastInput = T(); comboLevel = 0; bigShown = 0; chainCount = 0; unbelievMove = false;',
    'busy = true; selected = null; hint = null; lastInput = T(); comboLevel = 0; bigShown = 0; chainCount = 0; unbelievMove = false; moveMult = 1;')
rep('''  await settle();
  const ka = kind(a), kb = kind(b);
  if (ka === "bomb" || kb === "bomb" || (ka !== "normal" && kb !== "normal")) {''','''  await settle();
  const ka = kind(a), kb = kind(b); moveMult = comboMult(ka, kb);
  if (ka === "bomb" || kb === "bomb" || (ka !== "normal" && kb !== "normal")) {''')
rep('''      await doCombo(p, mate, [mate.r, mate.c]);
      await resolve(null);
      continue;''','''      moveMult = comboMult(kind(p), kind(mate));
      await doCombo(p, mate, [mate.r, mate.c]);
      await resolve(null); moveMult = 1;
      continue;''')
rep('if (!inShower && chainCount >= 20 && !unbelievMove) { unbelievMove = true; bigPraise("Unbelievable!"); }',
    'if (!inShower && chainCount >= 20 && !unbelievMove) { unbelievMove = true; bigPraise("Unbelievable!"); score += 5000; popups.push({ x: COLS / 2, y: ROWS * .6, text: "+5,000", color: "#c48a00", t0: T() }); updateHud(); }')
rep('if (goalsDone()) { await flowerShower(); await roundTitle(); return showWin(); }',
    'if (goalsDone()) { await flowerShower(); titleBonus(); await roundTitle(); return showWin(); }')
rep('  comboLevel = 1; fxRing(r, c, 0, 2); sfx("boom"); shake(5);', '  comboLevel = 1; moveMult = 1; fxRing(r, c, 0, 2); sfx("boom"); shake(5);')
rep('inShower = true; showerEffectAt = -Infinity;', 'inShower = true; moveMult = 1; showerEffectAt = -Infinity;')
path.write_text(src, encoding="utf-8")
print("scoring patch applied")
