"""Essaie la vraie fenêtre sur Mac : python3 mac/check.py capture.png. Données jetables."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT, SHOT, D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), sys.argv[1], os.path.realpath(tempfile.mkdtemp())
os.makedirs(f"{D}/claude/sessions")
os.environ.update(CLAUDE_CONFIG_DIR=f"{D}/claude", DEBUSSY_STATE=f"{D}/state", DEBUSSY_CONFIG=f"{D}/c.json")
with open(f"{D}/c.json", "w") as f:
    json.dump({"github": False, "roots": [D]}, f)
sys.path.insert(0, ROOT)
import app  # noqa: E402
import system  # noqa: E402
import theme  # noqa: E402
from gi.repository import Gdk, GLib, Gtk, Vte  # noqa: E402

FAILED = []
ICONS = ("application-x-addon", "content-loading", "dialog-error", "dialog-password", "dialog-question", "dialog-warning",
         "emblem-system", "folder", "help-browser", "list-add", "list-remove", "media-playback-start", "media-playback-stop",
         "object-select", "radio", "sidebar-show", "system-search", "user-home", "utilities-terminal", "view-list-bullet",
         "window-close")


def check(what, ok):
    print("OK" if ok else "KO", what, flush=True)
    if not ok:
        FAILED.append(what)


def press(win, name, code, mask):
    ev = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
    ev.window, ev.keyval, ev.hardware_keycode, ev.state = win.get_window(), Gdk.keyval_from_name(name), code, mask
    ev.set_device(Gdk.Display.get_default().get_default_seat().get_keyboard())
    win.emit("key-press-event", ev)


def script(w):
    cmd = Gdk.ModifierType.MOD2_MASK
    missing = [i for i in ICONS if not Gtk.IconTheme.get_default().has_icon(f"{i}-symbolic")]
    check(f"icônes {missing or ''}", not missing)
    yield 1000
    (x, y, wide, high), a = w.frame(), w.area
    check(f"fenêtre {x, y, wide, high} dans la zone libre {a.x, a.y, a.width, a.height}",
          x >= a.x and y >= a.y and x + wide <= a.x + a.width and y + high <= a.y + a.height)
    press(w, "t", 17, cmd)
    yield 1500
    press(w, "t", 17, cmd)
    yield 1500
    check("Cmd+T ouvre un terminal", len(w.panes) == 2)
    p = w.panes[1]
    os.makedirs(f"{D}/été")
    p.term.feed_child(f"cd {D}/été; echo $((40+2)) $LANG\n".encode())
    yield 1500
    check(f"dossier du shell : {w.pane_cwd(p)}", os.path.basename(w.pane_cwd(p)) == "été")
    text = p.term.get_text_format(Vte.Format.TEXT) or ""
    print(text.strip())
    check("le terminal affiche le résultat", "42" in text)
    with open(f"{D}/claude/sessions/1.json", "w") as f:
        json.dump({"pid": p.pid, "sessionId": "a-1", "name": "Essai", "status": "busy", "cwd": D, "kind": "interactive",
                   "startedAt": time.time() * 1000, "statusUpdatedAt": time.time() * 1000}, f)
    yield 3000
    check("session reliée à son terminal", any(s.get("pane") is p for s in w.live))
    press(w, "2", 19, cmd)
    yield 300
    check("Cmd+2 ouvre la deuxième ligne", w.current() is not p)
    press(w, "1", 18, cmd)
    yield 300
    check("Cmd+1 ouvre la première ligne", w.current() is p)
    subprocess.run(["screencapture", "-x", SHOT])
    w.show_page("home")
    yield 600
    subprocess.run(["screencapture", "-x", SHOT.replace(".png", "-accueil.png")])
    check("boutons Mac", "titlebutton.close" in theme.apply(theme.DEFAULT))
    line = subprocess.run(["bash", "-c", json.loads(app.core.statusline_settings())["statusLine"]["command"]],
                          text=True, capture_output=True,
                          input=json.dumps({"session_id": "a-1", "cost": {"total_cost_usd": 1.5}}))
    check(f"relevé d'usage {line.stderr}", line.returncode == 0 and os.path.exists(f"{D}/state/usage/a-1.json"))
    system.notify("Debussy", "Essai é")
    print("RÉSULTAT", "échec : " + ", ".join(FAILED) if FAILED else "OK", flush=True)
    os._exit(bool(FAILED))


class Window(app.Window):
    def __init__(self, a):
        super().__init__(a)
        steps = script(self)

        def step():
            try:
                GLib.timeout_add(next(steps), step)
            except BaseException as e:
                print("KO", repr(e), flush=True)
                os._exit(1)
            return False
        GLib.idle_add(step)


app.Window = Window
app.main()
