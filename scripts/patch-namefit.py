"""Player names like the native Android app (Dec 26): 12 letters at most for new names (names made earlier with up to
16 still show), and on Home a long name gets smaller letters so it fits its pill (ending in "…" only past that).
Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "NAMEFIT_PATCH" in src: print("namefit already applied"); raise SystemExit(0)
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit("patch-namefit: anchor not found: " + a[:80])
    src = src.replace(a, b)
rep('if (t.length > 16) return "Please use 16 letters or fewer.";', 'if (t.length > 12) return "Please use 12 letters or fewer.";   /* NAMEFIT_PATCH */')
rep('id="nmIn" maxlength="16"', 'id="nmIn" maxlength="12"')
rep('id="nkIn" maxlength="16"', 'id="nkIn" maxlength="12"')
rep('const A = ACCT(), fn = firstName(A && A.user && A.user.name).replace(/[<>&"]/g, "").slice(0, 16);', 'const A = ACCT(), fn = firstName(A && A.user && A.user.name).replace(/[<>&"]/g, "").slice(0, 12);')
rep('const fn = firstName(acc).replace(/[<>&"]/g, "").slice(0, 16), mine =', 'const fn = firstName(acc).replace(/[<>&"]/g, "").slice(0, 12), mine =')
rep('  el.querySelector("#hProfile").onclick = () => showProfile(back);',
    '''  el.querySelector("#hProfile").onclick = () => showProfile(back);
  { const nm = el.querySelector(".h3nm"); if (nm) requestAnimationFrame(() => { let k = 1; nm.style.maxWidth = nm.clientWidth + "px";   // a long name: smaller letters until it fits (its room stays the same)
      while (nm.scrollWidth > nm.clientWidth + 1 && k > .5) { k -= .05; nm.style.fontSize = k + "em"; } }); }''')
path.write_text(src, encoding="utf-8")
print("namefit patch applied")
