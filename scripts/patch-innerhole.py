"""Like the native Android app (Dec 24): a hole inside the board (board cells above it in the same column) works like a
garden stone: the cells under it fill by diagonal slides from the next columns, and new flowers drop out of it only when
nothing can slide in. Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "INNER_HOLE_PATCH" in src: print("inner hole already applied"); raise SystemExit(0)
a = '(forceFill || top === 0 || mask[top - 1][c] === 0 || (mask[top - 1][c] === 2 && ![c - 1, c + 1].some(x => x >= 0 && x < COLS && !blockedCell(top - 1, x))))   /* ROCK_FILL_PATCH */'
b = '(forceFill || top === 0 || (mask[top - 1][c] === 0 && !innerHole(top, c)) || ((mask[top - 1][c] === 2 || innerHole(top, c)) && ![c - 1, c + 1].some(x => x >= 0 && x < COLS && !blockedCell(top - 1, x))))   /* ROCK_FILL_PATCH INNER_HOLE_PATCH */'
if src.count(a) != 1: raise SystemExit("patch-innerhole: anchor not found")
src = src.replace(a, b)
a2 = 'function ppp() {'
if src.count(a2) != 1: raise SystemExit("patch-innerhole: ppp anchor not found")
src = src.replace(a2, 'function innerHole(top, c) { if (top <= 0 || mask[top - 1][c] !== 0) return false; for (let y = 0; y < top - 1; y++) if (mask[y][c] !== 0) return true; return false; }\n' + a2)
path.write_text(src, encoding="utf-8")
print("inner hole patch applied")
