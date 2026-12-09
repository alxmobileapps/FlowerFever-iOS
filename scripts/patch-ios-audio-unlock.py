"""iPhone: sound still stayed off after switching to another app and back.
On iPhone the old sound engine (and even a new one made while the app comes back) can say "running" but stay
silent, because iOS has not given the speaker back to the game yet. iOS only gives it back during a tap.
So after the game comes back (or iOS interrupts the sound: call, alarm, Siri), the FIRST TAP now:
  1. plays a tiny silent sound (this makes iOS hand the speaker back),
  2. starts a fresh sound engine inside that tap and restarts the music.
Only in the iPhone build. Runs after patch-audio-rebuild.py (it edits the final www/index.html)."""
from pathlib import Path
path = Path("www/index.html"); src = path.read_text()
if "IOS_AUDIO_UNLOCK_PATCH" in src: print("iPhone audio unlock already applied"); raise SystemExit(0)
if "AUDIO_REBUILD_PATCH" not in src: raise SystemExit("patch-ios-audio-unlock: run after patch-audio-rebuild")
anchor = "window.FlowerFeverAudio = { pause() {"
if src.count(anchor) != 1: raise SystemExit("patch-ios-audio-unlock: anchor not found")
code = r"""// IOS_AUDIO_UNLOCK_PATCH: on iPhone the first tap after coming back gives the sound back
let audioDirty = false;
const SILENT_WAV = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQAAAAA=";
function audioWatch() { try { if (AC && !AC.__ffWatch) { AC.__ffWatch = 1; AC.addEventListener("statechange", () => { if (AC && AC.state !== "running" && AC.state !== "closed") audioDirty = true; }); } } catch (e) {} }
function iosUnlock() {
  if (!audioDirty || !soundOn || document.hidden) return;
  audioDirty = false;
  try { const el = new Audio(SILENT_WAV); el.setAttribute("playsinline", ""); const p = el.play(); if (p && p.catch) p.catch(() => {}); } catch (e) {}
  audioRebuild(); audioWatch();
}
["touchend", "click", "keydown"].forEach(ev => addEventListener(ev, iosUnlock, { capture: true, passive: true }));
document.addEventListener("visibilitychange", () => { if (!document.hidden) audioDirty = true; });
addEventListener("pageshow", () => { audioDirty = true; });
setTimeout(() => { try { const App = window.Capacitor && Capacitor.Plugins && Capacitor.Plugins.App; if (App && App.addListener) App.addListener("appStateChange", s => { if (s.isActive) audioDirty = true; }); } catch (e) {} }, 0);
setInterval(audioWatch, 3000);
window.ffAudioBack = () => { if (!soundOn || document.hidden) return; audioRebuild(); audioWatch(); audioDirty = true; };   // called by the app (MainViewController) after it takes the speaker back
"""
path.write_text(src.replace(anchor, code + anchor, 1)); print("iPhone: first tap after coming back gives the sound back")
