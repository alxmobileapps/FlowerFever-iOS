"""iPhone: sound still stayed off after switching to another app and back.
On iPhone the old sound engine (and even a new one made while the app comes back) can say "running" but stay
silent, because iOS has not given the speaker back to the game yet. iOS only gives it back during a tap.
So after the game comes back from another app, the FIRST TAP starts a fresh sound engine inside that tap and
restarts the music. Taps at other times never touch the sound (an earlier version restarted the music on taps
after ads and short pauses, which made the music stop when buttons were pressed). Short interruptions are
handled by wakeAudio (patch-audio-resume.py), which just resumes.
Only in the iPhone build. Runs after patch-audio-rebuild.py (it edits the final www/index.html)."""
from pathlib import Path
path = Path("www/index.html"); src = path.read_text()
if "IOS_AUDIO_UNLOCK_PATCH" in src: print("iPhone audio unlock already applied"); raise SystemExit(0)
if "AUDIO_REBUILD_PATCH" not in src: raise SystemExit("patch-ios-audio-unlock: run after patch-audio-rebuild")
anchor = "window.FlowerFeverAudio = { pause() {"
if src.count(anchor) != 1: raise SystemExit("patch-ios-audio-unlock: anchor not found")
code = r"""// IOS_AUDIO_UNLOCK_PATCH: after coming back from another app, the first tap gives the sound back
let audioDirty = false;   // true only after the app came back from the background (not for ads or short pauses)
function iosUnlock() {
  if (!audioDirty || !soundOn || document.hidden) return;
  audioDirty = false;
  audioRebuild();   // a fresh sound engine, made inside the tap so iOS lets it play
}
["touchend", "click", "keydown"].forEach(ev => addEventListener(ev, iosUnlock, { capture: true, passive: true }));
setTimeout(() => { try { const App = window.Capacitor && Capacitor.Plugins && Capacitor.Plugins.App; if (App && App.addListener) App.addListener("appStateChange", s => { if (!s.isActive) audioDirty = true; }); } catch (e) {} }, 0);
document.addEventListener("visibilitychange", () => { if (document.hidden) audioDirty = true; });
// called by the app (MainViewController) after it takes the speaker back: start the sound again; if it still
// isn't playing a moment later, the next tap makes a fresh engine
window.ffAudioBack = () => {
  if (!soundOn || document.hidden) return;
  audioRebuild(); audioDirty = false;
  setTimeout(() => { if (!AC || AC.state !== "running") audioDirty = true; }, 600);
};
"""
path.write_text(src.replace(anchor, code + anchor, 1)); print("iPhone: first tap after coming back gives the sound back")
