"""Panneau de terminal, sur VTE."""
import os

import gi

gi.require_version("Vte", "2.91")
from gi.repository import Gdk, GLib, Gtk, Pango, Vte  # noqa: E402

import core  # noqa: E402
import system  # noqa: E402
from lang import tr  # noqa: E402
from theme import T, palette  # noqa: E402
from widgets import add_classes, box, open_url, rgba  # noqa: E402

LINK_MASK = Gdk.ModifierType.MOD2_MASK if system.MAC else Gdk.ModifierType.CONTROL_MASK  # Cmd+clic sur Mac
SHELL = os.environ.get("SHELL") or "/bin/bash"


class Pane(Gtk.Box):
    """Un terminal : shell (args = None), session Claude (options), ou session d'arrière-plan (["attach", id]),
    ou commande claude (["mcp", …])."""

    def __init__(self, win, cwd, args=None, sid="", title=""):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.win, self.cwd, self.args, self.sid = win, cwd, args, sid
        self.title = title or ("Claude" if args is not None else "Shell")
        self.launched = False
        self.pid, self.exited, self.status, self.unread = 0, False, "", False
        add_classes(self, "term")
        t = self.term = Vte.Terminal()
        self.set_palette(win.cfg["palette"])
        t.set_font(Pango.FontDescription(win.font))
        t.set_font_scale(win.cfg["font_scale"])
        t.set_scrollback_lines(20000)
        t.set_mouse_autohide(True)
        t.set_property("margin", 6)
        t.set_allow_hyperlink(True)
        t.set_cursor_blink_mode(Vte.CursorBlinkMode.OFF)
        rx = Vte.Regex.new_for_match(r"https?://[^\s\"'<>`]+[^\s\"'<>`.,;:!?)\]]", -1, 0x00000400 | 0x40000000)
        t.match_set_cursor_name(t.match_add_regex(rx, 0), "pointer")
        t.connect("child-exited", self.on_exit)
        t.connect("focus-in-event", lambda *_: win.set_active(self))
        t.connect("button-press-event", self.on_click)
        t.connect("key-press-event", self.on_key)
        t.connect("window-title-changed", lambda *_: win.refresh_panes())
        row = box(False)
        row.pack_start(t, True, True, 0)
        bar = Gtk.Scrollbar(orientation=Gtk.Orientation.VERTICAL, adjustment=t.get_vadjustment())
        t.get_vadjustment().connect("changed", lambda a: bar.set_opacity(a.get_upper() > a.get_page_size()))
        row.pack_start(bar, False, False, 0)
        self.search = Gtk.SearchEntry(no_show_all=True)
        self.search.connect("activate", lambda *_: self.find())
        self.search.connect("stop-search", lambda *_: (self.search.hide(), t.grab_focus()))
        self.pack_start(self.search, False, False, 0)
        self.pack_start(row, True, True, 0)
        self.show_all()
        self.spawn()

    def set_palette(self, name):
        bg, fg, cursor, ansi = palette(name)
        self.term.set_colors(rgba(fg), rgba(bg), [rgba(x) for x in ansi])
        self.term.set_color_cursor(rgba(cursor))
        self.term.set_color_highlight(rgba(T["select"]))
        self.term.set_color_highlight_foreground(rgba(T["white"]))

    def spawn(self):
        self.exited = False
        env = []
        if self.launched and self.args and "--" in self.args:
            self.args = self.args[:self.args.index("--")]  # une relance ne renvoie pas le premier message
        self.launched = True
        if self.args is None:
            argv = [SHELL, "-l"] if system.MAC else [SHELL]  # comme Terminal : le PATH vient de .zprofile
        else:
            opts = [] if self.attached or self.tool else ["--settings", core.statusline_settings()]
            argv = core.claude_argv(*opts, *self.args)
            env = ["DEBUSSY_RESUMED=1"] if "--resume" in self.args else []
        cwd = self.cwd if os.path.isdir(self.cwd) else core.HOME
        self.term.spawn_async(Vte.PtyFlags.DEFAULT, cwd, argv, env, GLib.SpawnFlags.DEFAULT,
                              None, None, -1, None, self.on_spawn)

    def on_spawn(self, term, pid, error, *_):
        if error:
            self.exited = True
            term.feed((tr("Échec du lancement : {err}", err=error.message) + "\r\n").encode())
        else:
            self.pid = pid

    def on_exit(self, *_):
        self.pid, self.exited, self.status = 0, True, ""
        if self.args is None:
            self.win.close_pane(self, ask=False)
            return
        what = tr("Session détachée ou arrêtée") if self.attached else tr("Commande terminée") if self.tool else \
            tr("Session terminée")
        keys = "Cmd+W" if system.MAC else f"Ctrl+{tr('Maj')}+W"
        hint = tr("{what}. Entrée pour la reprendre, {keys} pour fermer." if self.sid or self.attached else
                  "{what}. Entrée pour relancer, {keys} pour fermer.", what=what, keys=keys)
        self.term.feed(f"\r\n\x1b[2m── {hint} ──\x1b[0m\r\n".encode())
        if self.tool:
            self.win.extensions.load_servers()
        self.win.refresh()

    def on_key(self, _, ev):
        if self.exited and ev.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if self.sid and not self.attached:
                self.args = ["--resume", self.sid]
            self.spawn()
            return True
        return False

    def on_click(self, t, ev):
        if ev.button == 1 and ev.state & LINK_MASK:
            url = t.hyperlink_check_event(ev) or t.match_check_event(ev)[0]
            if url and url.startswith(("http://", "https://")):
                open_url(self.win, url)
                return True
        if ev.button == 3:
            m = Gtk.Menu(attach_widget=t)
            for text, cb in ((tr("Copier"), self.copy), (tr("Coller"), t.paste_clipboard), (None, None),
                             (tr("Diviser à droite"), lambda: self.win.split(False)),
                             (tr("Diviser en bas"), lambda: self.win.split(True)), (None, None),
                             *([(tr("Arrêter la session"), self.win.stop_current)] if self.attached else []),
                             (tr("Fermer"), lambda: self.win.close_pane(self))):
                it = Gtk.MenuItem(label=text) if text else Gtk.SeparatorMenuItem()
                if text:
                    it.connect("activate", lambda _, f=cb: f())
                m.append(it)
            m.show_all()
            self.win.set_active(self)
            m.popup_at_pointer(ev)
            return True
        return False

    def copy(self):
        self.term.copy_clipboard_format(Vte.Format.TEXT)

    def open_search(self):
        self.search.show()
        self.search.grab_focus()

    def find(self):
        text = self.search.get_text()
        if text:
            self.term.search_set_regex(Vte.Regex.new_for_search(GLib.Regex.escape_string(text, -1), -1, 0x00000400 | 0x8), 0)
            self.term.search_set_wrap_around(True)
            self.term.search_find_previous()

    @property
    def tool(self):
        return bool(self.args) and self.args[0] == "mcp"

    @property
    def attached(self):
        """Identifiant de la session d'arrière-plan affichée ici, ou vide."""
        return self.args[1] if self.args and self.args[0] == "attach" else ""

    def would_stop(self):
        """Fermer ce panneau arrêterait-il une session Claude ?"""
        return bool(self.args is not None or self.sid) and not self.exited and not self.attached

    def state(self):
        if self.exited:
            return "ended"
        return "unread" if self.unread and self.status != "waiting" else self.status

    def name(self):
        return self.title if self.args is not None or self.sid else (self.term.get_window_title() or self.title)
