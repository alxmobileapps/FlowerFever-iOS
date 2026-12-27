"""Like the native Android app (Dec 24): a gold/silver/bronze rosette with the rank (1st/2nd/3rd) in the top-left corner
of the win card when the score made the level's Top 3, gently glowing; and 3D faceted stars on the level map (under each
level and in the after-win close-up). Runs last (edits the final page)."""
from pathlib import Path
path = Path(__file__).resolve().parent.parent / "www" / "index.html"
src = path.read_text(encoding="utf-8")
if "WINCARD3D_PATCH" in src: print("wincard already applied"); raise SystemExit(0)
def rep(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit("patch-wincard: anchor not found: " + a[:80])
    src = src.replace(a, b)
# Top 3 rank back from the submit
rep('''  try { const d = await topChapter(ch, true), out = topMerge(d[k], me, s); if (!out) return; await SOC().merge("lvtop/c" + ch, { [k]: out }); d[k] = out; topKeep(); } catch (e) {}
}''', '''  const rank = l => { const r = topClean(l).filter(x => x.p !== me.p && x.s > s).length + 1; return r <= 3 && topClean(l).some(x => x.p === me.p && x.s >= s) ? r : 0; };
  try { const d = await topChapter(ch, true), out = topMerge(d[k], me, s); if (!out) return rank(d[k]); await SOC().merge("lvtop/c" + ch, { [k]: out }); d[k] = out; topKeep(); return rank(out); } catch (e) {}
  return 0;
}''')
rep('  if (!wasCh) lvTopSubmit(levelIdx, score);   // LEVEL_TOP_PATCH',
    '  if (!wasCh) lvTopSubmit(levelIdx, score).then(r => { if (r) winRosette(r); });   // LEVEL_TOP_PATCH  WINCARD3D_PATCH')
rep('async function lvTopSubmit(i, s) {', '''function winRosette(rank) {
  const card = document.querySelector(".wincard"); if (!card || card.querySelector(".rosette")) return;
  const [hi, mid, lo, ink, glow] = rank === 1 ? ["#fff3a8", "#ffc928", "#b77e00", "#7a4a00", "255,214,74"] : rank === 2 ? ["#ffffff", "#d3d9e2", "#7f8a9a", "#3f4856", "214,228,255"] : ["#ffd9b0", "#d9894a", "#8a4a1c", "#5a2c0c", "255,170,100"];
  let pleat = ""; for (let j = 0; j < 32; j++) { const a = j * Math.PI * 2 / 32, rr = j % 2 ? 29 : 34; pleat += (j ? "L" : "M") + (rr * Math.cos(a)).toFixed(1) + " " + (rr * Math.sin(a)).toFixed(1); }
  const tail = s => `M${s * 6} 0L${s * 24} 50L${s * 16} 44L${s * 8} 54L${s * -6} 4Z`;
  const d = document.createElement("div"); d.className = "rosette"; d.style.setProperty("--glow", glow);
  d.innerHTML = `<svg viewBox="-60 -50 120 120" aria-label="${["", "1st", "2nd", "3rd"][rank]} place in this level"><defs><radialGradient id="rsf${rank}" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="${hi}"/><stop offset=".55" stop-color="${mid}"/><stop offset="1" stop-color="${lo}"/></radialGradient></defs>
    <path d="${tail(-1)}" fill="${mid}"/><path d="${tail(1)}" fill="${lo}"/><path d="${pleat}Z" fill="${lo}"/><circle r="27" fill="url(#rsf${rank})"/><circle r="22" fill="none" stroke="${hi}" stroke-width="2"/>
    <text y="8" text-anchor="middle" font-family="Baloo 2, sans-serif" font-weight="900" font-size="21" fill="${ink}">${["", "1st", "2nd", "3rd"][rank]}</text></svg>`;
  card.appendChild(d); sfx("star", 2);
}
async function lvTopSubmit(i, s) {''')
# 3D stars
rep('''mstars" aria-hidden="true">${[1, 2, 3].map(k => `<i class="${k <= st ? "on" : ""}">★</i>`).join("")}''',
    '''mstars" aria-hidden="true">${[1, 2, 3].map(k => `<i class="${k <= st ? "on" : ""}">${STAR3D}</i>`).join("")}''')
rep('''<div class="mzstars">${[1, 2, 3].map(k => `<i class="${k <= nOn ? "on" : ""}">★</i>`).join("")}</div>''',
    '''<div class="mzstars">${[1, 2, 3].map(k => `<i class="${k <= nOn ? "on" : ""}">${STAR3D}</i>`).join("")}</div>''')
rep('function showMap(onClose, page) {', '''/* a faceted star: every point has a lit and a shaded half (light from the top left), on a darker extruded edge */
const STAR3D = (() => { const R = 50, r = 25, pt = (k, rad) => { const a = (-90 + 36 * k) * Math.PI / 180; return [rad * Math.cos(a), rad * Math.sin(a)]; };
  const path = dy => Array.from({ length: 10 }, (_, k) => { const [x, y] = pt(k, k % 2 ? r : R); return (k ? "L" : "M") + x.toFixed(1) + " " + (y + dy).toFixed(1); }).join("") + "Z";
  const mix = (a, b, t) => "#" + [0, 2, 4].map(i => Math.round(parseInt(a.substr(1 + i, 2), 16) * (1 - t) + parseInt(b.substr(1 + i, 2), 16) * t).toString(16).padStart(2, "0")).join("");
  const facets = (light, dark) => { let o = ""; for (let p = 0; p < 5; p++) for (const side of [-1, 1]) { const [ox, oy] = pt(2 * p, R), [ix, iy] = pt((2 * p + side + 10) % 10, r);
      const mx = (ox + ix) / 3, my = (oy + iy) / 3, len = Math.hypot(mx, my) || 1, b = Math.min(1, Math.max(0, ((mx / len * -.7071 + my / len * -.7071) + 1) / 2 + (side < 0 ? .12 : -.12)));
      o += `<path d="M0 0L${ox.toFixed(1)} ${oy.toFixed(1)}L${ix.toFixed(1)} ${iy.toFixed(1)}Z" fill="${mix(dark, light, b)}"/>`; } return o; };
  return `<svg class="s3d" viewBox="-56 -54 112 116"><g class="gs"><path d="${path(6.5)}" fill="#a58c99"/>${facets("#fbf6f8", "#c9b3bf")}</g><g class="gg"><path d="${path(6.5)}" fill="#a85f00"/>${facets("#fff3a0", "#e08a00")}</g></svg>`; })();
function showMap(onClose, page) {''')
i = src.rfind('</style>'); src = src[:i] + '''/* WINCARD3D_PATCH */
.rosette{position:absolute;left:-18px;top:-26px;width:110px;height:136px;z-index:5;pointer-events:none;transform:rotate(-12deg);animation:rospop .45s cubic-bezier(.3,1.6,.5,1) both}
.rosette svg{width:100%;height:100%;overflow:visible;filter:drop-shadow(0 0 8px rgba(var(--glow),.9));animation:rosglow 2.6s ease-in-out infinite}
@keyframes rospop{0%{transform:rotate(-12deg) scale(0)}70%{transform:rotate(-12deg) scale(1.25)}100%{transform:rotate(-12deg) scale(1)}}
@keyframes rosglow{0%,100%{filter:drop-shadow(0 0 6px rgba(var(--glow),.75))}50%{filter:drop-shadow(0 0 14px rgba(var(--glow),1))}}
.wincard{overflow:visible!important}
.s3d{width:1.05em;height:1.05em;display:block;overflow:visible}
.s3d .gg{display:none}
i.on>.s3d .gg{display:inline}
i.on>.s3d .gs{display:none}
i.on>.s3d{filter:drop-shadow(0 0 2px rgba(255,210,58,.9))}
.mn .mstars i,.mn .mstars i.on{-webkit-text-stroke:0;color:transparent}
.mzstars i{-webkit-text-stroke:0!important;color:transparent!important}
''' + src[i:]
path.write_text(src, encoding="utf-8")
print("wincard patch applied")
