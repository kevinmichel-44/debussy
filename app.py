#!/usr/bin/python3
"""cc-home : terminal léger pour piloter ses sessions Claude Code."""
import os
import shutil
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("Vte", "2.91")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango, Vte  # noqa: E402

import core  # noqa: E402

APP_ID = "io.github.cc_home"
# Jeu sombre du Padam Mobility Design System (docker-images/shared/design/tokens-app.css)
C = dict(bg="#0b0f2a", subtle="#080b22", card="#12173a", muted="#171d44", fg="#eceef7", mfg="#a4aac8",
         border="#252b52", strong="#4b5384", primary="#156ffb", link="#90e5ff", soft="#17265a",
         ring="#40c5ee", danger="#ff8fa9", warn="#fcbc06", ok="#3cd37c")
PALETTE = ["#171d44", "#ff8fa9", "#3cd37c", "#fcbc06", "#5b9bff", "#c4a5ff", "#40c5ee", "#d5d9ec",
           "#7d86b5", "#ffb3c4", "#7ee5a8", "#ffde77", "#8fbcff", "#dcc8ff", "#90e5ff", "#ffffff"]
CSS = """
window, .page { background: %(bg)s; color: %(fg)s; }
* { outline-color: %(ring)s; }
headerbar { background: %(subtle)s; color: %(fg)s; border-bottom: 1px solid %(border)s; box-shadow: none; }
.side { background: %(subtle)s; border-right: 1px solid %(border)s; }
list, row { background: transparent; color: %(fg)s; }
row { border-radius: 6px; margin: 1px 8px; padding: 6px 8px; }
row:hover { background: %(muted)s; }
row:selected { background: %(soft)s; color: %(fg)s; }
.dim { color: %(mfg)s; font-size: 0.88em; }
.section { color: %(mfg)s; font-size: 0.82em; font-weight: 600; margin: 14px 16px 4px 16px; }
.h1 { font-family: Epilogue, sans-serif; font-size: 1.5em; font-weight: 700; }
.big { font-family: Epilogue, sans-serif; font-size: 1.7em; font-weight: 700; }
.card { background: %(card)s; border: 1px solid %(border)s; border-radius: 10px; padding: 16px; }
.busy { color: %(ring)s; } .idle { color: %(ok)s; } .wait, .warn { color: %(warn)s; }
.over { color: %(danger)s; } .off { color: %(strong)s; }
button { background: %(muted)s; color: %(fg)s; border: 1px solid %(border)s; border-radius: 6px;
  box-shadow: none; text-shadow: none; -gtk-icon-shadow: none; padding: 4px 10px; }
button:hover { background: %(soft)s; }
button:disabled { color: %(strong)s; background: transparent; }
button.primary { background: %(fg)s; color: #1d1a3f; }
button.flat { background: transparent; border-color: transparent; padding: 2px 6px; }
entry, spinbutton { background: %(card)s; color: %(fg)s; border: 1px solid %(strong)s; border-radius: 6px; box-shadow: none; }
entry:focus { border-color: %(ring)s; }
notebook, notebook stack { background: %(bg)s; }
notebook header { background: %(subtle)s; border-color: %(border)s; }
notebook tab { background: transparent; color: %(mfg)s; padding: 4px 10px; border: none; }
notebook tab:checked { background: %(bg)s; color: %(fg)s; box-shadow: inset 0 -2px %(primary)s; }
paned > separator { background: %(border)s; background-image: none; min-width: 1px; min-height: 1px; padding: 0; margin: 0; }
.term { border: 1px solid transparent; } .term.active { border-color: %(primary)s; }
levelbar trough { background: transparent; border: none; padding: 0; }
levelbar block.filled { background: %(primary)s; border: none; } levelbar block.empty { background: %(muted)s; border: none; }
levelbar.warn block.filled { background: %(warn)s; } levelbar.over block.filled { background: %(danger)s; }
menu, dialog, .dialog-vbox { background: %(card)s; color: %(fg)s; }
""" % C
STATUS = {"busy": ("busy", "travaille"), "idle": ("idle", "prête"), "shell": ("busy", "commande en cours"),
          "waiting": ("wait", "attend ta réponse")}
MODELS = ["Par défaut", "opus", "sonnet", "haiku", "fable"]
EFFORTS = ["Par défaut", "low", "medium", "high", "xhigh", "max"]
SHELL = os.environ.get("SHELL") or "/bin/bash"
POOL = ThreadPoolExecutor(4)


def rgba(h):
    c = Gdk.RGBA()
    c.parse(h)
    return c


def label(text="", *classes, wrap=False, xalign=0.0):
    lb = Gtk.Label(label=text, xalign=xalign)
    lb.set_ellipsize(Pango.EllipsizeMode.NONE if wrap else Pango.EllipsizeMode.END)
    lb.set_line_wrap(wrap)
    for c in classes:
        lb.get_style_context().add_class(c)
    return lb


def box(vertical=True, spacing=0, *children):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL, spacing=spacing)
    for c in children:
        b.pack_start(c, False, False, 0)
    return b


def button(text, cb, *classes, tip=None):
    b = Gtk.Button(label=text)
    b.connect("clicked", lambda *_: cb())
    b.set_tooltip_text(tip)
    b.set_valign(Gtk.Align.CENTER)
    for c in classes:
        b.get_style_context().add_class(c)
    return b


def scrolled(child):
    s = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
    s.add(child)
    return s


def clear(container):
    for c in container.get_children():
        c.destroy()


def level_class(pct):
    return "over" if pct >= 80 else "warn" if pct >= 50 else ""


def set_level(widget, cls):
    ctx = widget.get_style_context()
    for c in ("warn", "over"):
        ctx.remove_class(c)
    if cls:
        ctx.add_class(cls)


def usd(v):
    return f"{v:.2f} $".replace(".", ",")


def duration(s):
    s = max(0, int(s))
    return f"{s // 86400} j {s % 86400 // 3600} h" if s >= 86400 else f"{s // 3600} h {s % 3600 // 60:02d}"


def ago(ts):
    s = time.time() - ts
    return "à l'instant" if s < 60 else f"il y a {int(s // 60)} min" if s < 3600 else \
        f"il y a {int(s // 3600)} h" if s < 86400 else f"il y a {int(s // 86400)} j"


def tilde(p):
    return "~" + p[len(core.HOME):] if core.inside(p, core.HOME) else p


def background(work, done):
    """Exécute work dans un thread, puis done(résultat, erreur) dans le thread GTK."""
    def run():
        try:
            r, e = work(), None
        except Exception as ex:
            r, e = None, ex
        GLib.idle_add(lambda: done(r, e) and False)
    POOL.submit(run)


class Pane(Gtk.Box):
    """Un terminal : session Claude (args = liste) ou shell (args = None)."""

    def __init__(self, win, cwd, args=None, sid="", title=""):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.win, self.cwd, self.args, self.sid = win, cwd, args, sid
        self.title = title or ("Claude" if args is not None else "Shell")
        self.pid, self.exited, self.status, self.unread = 0, False, "", False
        self.get_style_context().add_class("term")
        t = self.term = Vte.Terminal()
        t.set_colors(rgba(C["fg"]), rgba(C["bg"]), [rgba(x) for x in PALETTE])
        t.set_color_cursor(rgba(C["ring"]))
        t.set_color_highlight(rgba(C["primary"]))
        t.set_font(Pango.FontDescription(win.font))
        t.set_font_scale(win.cfg["font_scale"])
        t.set_scrollback_lines(20000)
        t.set_mouse_autohide(True)
        t.set_allow_hyperlink(True)
        t.set_cursor_blink_mode(Vte.CursorBlinkMode.OFF)
        rx = Vte.Regex.new_for_match(r"https?://[^\s\"'<>`]+[^\s\"'<>`.,;:!?)\]]", -1, 0x00000400 | 0x40000000)
        t.match_set_cursor_name(t.match_add_regex(rx, 0), "pointer")
        t.connect("child-exited", self.on_exit)
        t.connect("focus-in-event", lambda *_: win.set_active(self))
        t.connect("button-press-event", self.on_click)
        t.connect("key-press-event", self.on_key)
        t.connect("window-title-changed", lambda *_: win.refresh_tabs())
        row = box(False)
        row.pack_start(t, True, True, 0)
        row.pack_start(Gtk.Scrollbar(orientation=Gtk.Orientation.VERTICAL, adjustment=t.get_vadjustment()), False, False, 0)
        self.search = Gtk.SearchEntry(no_show_all=True)
        self.search.connect("activate", lambda *_: self.find())
        self.search.connect("stop-search", lambda *_: (self.search.hide(), t.grab_focus()))
        self.pack_start(self.search, False, False, 0)
        self.pack_start(row, True, True, 0)
        self.show_all()
        self.spawn()

    def spawn(self):
        self.exited = False
        env = []
        if self.args is None:
            argv = [SHELL]
        else:
            # Shell de login interactif : même PATH et mêmes variables que dans un terminal habituel.
            argv = [SHELL, "-lic", 'exec claude "$@"', "claude", "--settings", core.statusline_settings(), *self.args]
            env = ["CC_HOME_RESUMED=1"] if "--resume" in self.args else []
        cwd = self.cwd if os.path.isdir(self.cwd) else core.HOME
        self.term.spawn_async(Vte.PtyFlags.DEFAULT, cwd, argv, env, GLib.SpawnFlags.DEFAULT,
                              None, None, -1, None, self.on_spawn)

    def on_spawn(self, term, pid, error, *_):
        if error:
            self.exited = True
            term.feed(f"Échec du lancement : {error.message}\r\n".encode())
        else:
            self.pid = pid

    def on_exit(self, *_):
        self.pid, self.exited, self.status = 0, True, ""
        if self.args is None:
            self.win.close_pane(self, ask=False)
            return
        hint = "Entrée pour la reprendre, " if self.sid else "Entrée pour relancer, "
        self.term.feed(f"\r\n\x1b[2m── Session terminée. {hint}Ctrl+Maj+W pour fermer. ──\x1b[0m\r\n".encode())
        self.win.refresh()

    def on_key(self, _, ev):
        if self.exited and ev.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if self.sid:
                self.args = ["--resume", self.sid]
            self.spawn()
            return True
        return False

    def on_click(self, t, ev):
        if ev.button == 1 and ev.state & Gdk.ModifierType.CONTROL_MASK:
            url = t.hyperlink_check_event(ev) or t.match_check_event(ev)[0]
            if url and url.startswith(("http://", "https://")):
                Gtk.show_uri_on_window(self.win, url, ev.time)
                return True
        if ev.button == 3:
            m = Gtk.Menu(attach_widget=t)
            for text, cb in (("Copier", self.copy), ("Coller", t.paste_clipboard), (None, None),
                             ("Diviser à droite", lambda: self.win.split(False)),
                             ("Diviser en bas", lambda: self.win.split(True)), (None, None),
                             ("Fermer", lambda: self.win.close_pane(self))):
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

    def find(self):
        text = self.search.get_text()
        if text:
            self.term.search_set_regex(Vte.Regex.new_for_search(GLib.Regex.escape_string(text, -1), -1, 0x00000400 | 0x8), 0)
            self.term.search_set_wrap_around(True)
            self.term.search_find_previous()

    def name(self):
        return self.title if self.args is not None or self.sid else (self.term.get_window_title() or self.title)


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="cc-home", default_width=1400, default_height=880)
        self.cfg = core.load_config()
        self.font = Gio.Settings.new("org.gnome.desktop.interface").get_string("monospace-font-name")
        self.panes, self.active, self.live, self.usage = [], None, [], None
        self.infos, self.side_sig, self.refreshing, self.alerted = {}, None, False, set()
        self.previous = core.read_json(f"{core.STATE}/open.json", []) or []
        self.saved_open = None

        hb = Gtk.HeaderBar(show_close_button=True)
        hb.set_custom_title(label("cc-home", "dim"))
        hb.pack_start(button("＋ Session", self.new_session, "primary", tip="Ctrl+Maj+N"))
        hb.pack_start(button("＋ Shell", self.new_shell, tip="Ctrl+Maj+T"))
        self.head = label("", "dim")
        hb.pack_end(self.head)
        self.set_titlebar(hb)

        self.side = Gtk.ListBox(activate_on_single_click=True)
        self.side.connect("row-activated", lambda _, r: r.action())
        side = box(True, 0)
        side.get_style_context().add_class("side")
        side.pack_start(scrolled(self.side), True, True, 0)
        side.set_size_request(290, -1)

        self.nb = Gtk.Notebook(scrollable=True)
        self.nb.connect("switch-page", self.on_switch)
        self.nb.append_page(self.build_home(), label("Accueil", wrap=True))
        self.nb.append_page(self.build_worktrees(), label("Worktrees", wrap=True))
        paned = Gtk.Paned()
        paned.pack1(side, False, False)
        paned.pack2(self.nb, True, False)
        self.add(paned)
        self.connect("key-press-event", self.on_key)
        self.connect("delete-event", self.on_close)
        self.show_all()
        self.refresh()
        self.load_recent()
        GLib.timeout_add_seconds(2, lambda: self.refresh() or True)
        GLib.timeout_add_seconds(60, lambda: self.load_recent() or True)

    # ── Accueil ──────────────────────────────────────────────────────────────
    def build_home(self):
        self.cards = {}
        cards = Gtk.Box(spacing=12, homogeneous=True)
        for key, title in (("five_hour", "Limite 5 h"), ("seven_day", "Limite 7 jours"),
                           ("today", "Coût du jour"), ("week", "Coût sur 7 jours")):
            big, bar, sub = label("—", "big"), Gtk.LevelBar(min_value=0, max_value=100), label("", "dim")
            for o in ("low", "high", "full"):
                bar.remove_offset_value(o)
            card = box(True, 8, label(title, "dim"), big, bar, sub)
            card.get_style_context().add_class("card")
            cards.pack_start(card, True, True, 0)
            self.cards[key] = (big, bar, sub)

        def spin(key):
            s = Gtk.SpinButton.new_with_range(0, 10000, 5)
            s.set_value(self.cfg[key])
            s.connect("value-changed", lambda w: self.set_cfg(key, w.get_value()))
            return s
        budget = box(False, 10, label("Alerte par jour ($)", "dim"), spin("daily_budget_usd"),
                     label("Alerte par session ($)", "dim"), spin("session_budget_usd"),
                     label("0 = pas d'alerte. Coût estimé, sessions lancées depuis cc-home.", "dim"))
        self.filter = Gtk.SearchEntry(placeholder_text="Chercher une session par titre ou dossier")
        self.recent = Gtk.ListBox()
        self.recent.connect("row-activated", lambda _, r: self.resume(r.info))
        self.recent.set_filter_func(lambda r: self.filter.get_text().lower() in r.text)
        self.filter.connect("search-changed", lambda *_: self.recent.invalidate_filter())
        self.reopen = button("", self.reopen_previous)
        self.reopen.set_no_show_all(True)
        if self.previous:
            self.reopen.set_label(f"Rouvrir les {len(self.previous)} session(s) de la dernière fois")
            self.reopen.show()
        title = box(False, 12, label("Reprendre une session", "h1"))
        title.pack_end(self.reopen, False, False, 0)
        page = box(True, 16, cards, budget, title, self.filter)
        page.pack_start(scrolled(self.recent), True, True, 0)
        page.set_border_width(24)
        page.get_style_context().add_class("page")
        return page

    def set_cfg(self, key, value):
        self.cfg[key] = value
        core.write_json(core.CONFIG, self.cfg)
        self.alerted.clear()

    def load_recent(self):
        def done(rows, err):
            if err:
                return
            clear(self.recent)
            for i in rows:
                r = Gtk.ListBoxRow()
                r.info, r.text = i, f"{i['title']} {i['cwd']}".lower()
                top = box(False, 8)
                top.pack_start(label(i["title"]), True, True, 0)
                top.pack_end(label(ago(i["mtime"]), "dim"), False, False, 0)
                r.add(box(True, 2, top, label(" · ".join(filter(None, [
                    core.short_model(i["model"]), i["effort"], tilde(i["cwd"])])), "dim")))
                self.recent.add(r)
            self.recent.show_all()
        background(core.recent_sessions, done)

    def reopen_previous(self):
        self.reopen.hide()
        for s in self.previous:
            self.resume(s)

    def resume(self, info):
        sid = info["sid"]
        for p in self.panes:
            if p.sid == sid:
                return self.focus(p)
        ext = next((s for s in core.live_sessions() if s["sessionId"] == sid), None)
        if ext:
            return self.external(ext)
        self.add_tab(Pane(self, info.get("cwd") or core.HOME, ["--resume", sid], sid, info.get("title", "")))

    def external(self, s):
        if s.get("kind") != "interactive":
            return self.add_tab(Pane(self, s.get("cwd") or core.HOME, None, title=s.get("name") or "Claude"),
                                feed=f"claude attach {s['sessionId'][:8]}\n")
        self.message("Session ouverte dans un autre terminal",
                     f"« {s.get('name') or s['sessionId'][:8]} » tourne dans un autre terminal (pid {s['pid']}).\n\n"
                     "Pour l'ouvrir ici, quitte-la là-bas avec /exit, puis reprends-la depuis l'accueil.")

    # ── Worktrees ────────────────────────────────────────────────────────────
    def build_worktrees(self):
        self.repo, self.wt_gen, self.repos_loaded = None, 0, False
        self.repos = Gtk.ListBox()
        self.repos.connect("row-activated", lambda _, r: self.load_worktrees(r.repo))
        self.wts = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.wt_title = label("Choisis un dépôt", "h1")
        self.only_free = Gtk.CheckButton(label="Supprimables seulement")
        self.only_free.connect("toggled", lambda *_: self.wts.invalidate_filter())
        self.wts.set_filter_func(lambda r: not self.only_free.get_active() or r.free)
        head = box(False, 12, self.wt_title)
        head.pack_end(button("Actualiser", self.reload_worktrees), False, False, 0)
        head.pack_end(self.only_free, False, False, 0)
        right = box(True, 12, head)
        right.pack_start(scrolled(self.wts), True, True, 0)
        right.set_border_width(24)
        p = Gtk.Paned()
        left = scrolled(self.repos)
        left.set_size_request(260, -1)
        p.pack1(left, False, False)
        p.pack2(right, True, False)
        p.get_style_context().add_class("page")
        return p

    def reload_worktrees(self):
        self.load_repos()
        if self.repo:
            self.load_worktrees(self.repo)

    def load_repos(self):
        def work():
            out = []
            for r in core.find_repos(self.cfg["roots"]):
                try:
                    out.append((r, len(core.list_worktrees(r)) - 1))
                except Exception:
                    pass
            return sorted(out, key=lambda x: -x[1])

        def done(rows, err):
            if err:
                return self.message("Dépôts illisibles", str(err))
            clear(self.repos)
            for repo, n in rows:
                r = Gtk.ListBoxRow()
                r.repo = repo
                top = box(False, 8)
                top.pack_start(label(os.path.basename(repo)), True, True, 0)
                top.pack_end(label(str(n) if n else "", "dim"), False, False, 0)
                r.add(box(True, 0, top, label(tilde(os.path.dirname(repo)), "dim")))
                self.repos.add(r)
            self.repos.show_all()
        self.repos_loaded = True
        background(work, done)

    def load_worktrees(self, repo):
        self.repo = repo
        self.wt_gen += 1
        gen = self.wt_gen
        self.wt_title.set_text(os.path.basename(repo))
        clear(self.wts)

        def listed(res, err):
            if gen != self.wt_gen:
                return
            if err:
                return self.message("Worktrees illisibles", str(err))
            wts, busy = res
            self.wt_title.set_text(f"{os.path.basename(repo)} : {len(wts) - 1} worktree(s)")
            for w in wts:
                self.add_worktree_row(w, busy, gen)
            self.wts.show_all()
        background(lambda: (core.list_worktrees(repo), core.busy_paths()), listed)

    def add_worktree_row(self, w, busy, gen):
        r = Gtk.ListBoxRow(activatable=False)
        r.free = False
        state = label("analyse…", "dim")
        texts = box(True, 2, label(w["branch"] or "HEAD détachée"), label(tilde(w["path"]), "dim"), state)
        rm = button("Supprimer", lambda: self.delete_worktree(w))
        rm.set_sensitive(False)
        line = box(False, 8)
        line.pack_start(texts, True, True, 0)
        for b in (rm, button("Shell", lambda: self.new_shell(w["path"])),
                  button("Session", lambda: self.new_session(w["path"]))):
            line.pack_end(b, False, False, 0)
        r.add(line)
        self.wts.add(r)

        def done(st, err):
            if gen != self.wt_gen:
                return
            if err:
                return state.set_text(f"État illisible : {err}")
            r.free = not st["blocks"]
            rm.set_sensitive(r.free)
            state.set_text(" · ".join(filter(None, [ago(st["age"]) if st["age"] else "",
                                                    ", ".join(st["blocks"]) or "supprimable"])))
            r.changed()
        background(lambda: core.worktree_state(w, busy) if gen == self.wt_gen else {"age": 0, "blocks": [""]}, done)

    def delete_worktree(self, w):
        def ready(files, err):
            if err:
                return self.message("Suppression impossible", str(err))
            lost = ""
            if files:
                more = f"\n… et {len(files) - 12} autre(s)" if len(files) > 12 else ""
                lost = "\n\nFichiers ignorés par git, perdus définitivement :\n" + "\n".join(files[:12]) + more
            keep = f"La branche {w['branch']} est conservée." if w["branch"] else "Le commit reste sur le dépôt distant."
            if self.confirm("Supprimer ce worktree ?", f"{tilde(w['path'])}\n{keep}{lost}", "Supprimer"):
                background(lambda: core.remove_worktree(w),
                           lambda _, e: self.message("Suppression refusée", str(e)) if e else self.reload_worktrees())
        background(lambda: core.ignored_files(w["path"]), ready)

    # ── Onglets et panneaux ──────────────────────────────────────────────────
    def add_tab(self, pane, feed=""):
        root = box()
        root.pack_start(pane, True, True, 0)
        tab = box(False, 6)
        root.dot, root.text = label("●", "off", wrap=True), label(pane.name())
        x = button("×", lambda: self.close_tab(root), "flat", tip="Fermer l'onglet")
        for c in (root.dot, root.text, x):
            tab.pack_start(c, False, False, 0)
        tab.show_all()
        root.show()
        self.panes.append(pane)
        self.nb.set_current_page(self.nb.append_page(root, tab))
        self.nb.set_tab_reorderable(root, True)
        self.focus(pane)
        if feed:
            GLib.timeout_add(1500, lambda: pane.term.feed_child(feed.encode()) and False)
        self.refresh()

    def root_of(self, pane):
        w = pane
        while w and not hasattr(w, "dot"):
            w = w.get_parent()
        return w

    def tab_panes(self, root):
        return [p for p in self.panes if self.root_of(p) is root]

    def focus(self, pane):
        n = self.nb.page_num(self.root_of(pane))
        if self.nb.get_current_page() != n:
            self.nb.set_current_page(n)
        self.set_active(pane)
        pane.term.grab_focus()

    def set_active(self, pane):
        if self.active is not pane:
            if self.active in self.panes:
                self.active.get_style_context().remove_class("active")
            self.active = pane
        root = self.root_of(pane)
        root.last = pane
        ctx = pane.get_style_context()
        (ctx.add_class if len(self.tab_panes(root)) > 1 else ctx.remove_class)("active")
        pane.unread = False
        return False

    def on_switch(self, _, page, num):
        last = getattr(page, "last", None)
        if last in self.panes:
            GLib.idle_add(lambda: last in self.panes and self.focus(last) and False)
        if page is self.nb.get_nth_page(1) and not self.repos_loaded:
            self.load_repos()

    def current(self):
        page = self.nb.get_nth_page(self.nb.get_current_page())
        return getattr(page, "last", None) if hasattr(page, "dot") else None

    def split(self, vertical):
        cur = self.current()
        if not cur:
            return
        parent, alloc = cur.get_parent(), cur.get_allocation()
        new = Pane(self, self.pane_cwd(cur))
        pd = Gtk.Paned(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL)
        self.swap(parent, cur, pd)
        pd.pack1(cur, True, False)
        pd.pack2(new, True, False)
        pd.set_position((alloc.height if vertical else alloc.width) // 2)
        pd.show()
        self.panes.append(new)
        self.focus(new)

    @staticmethod
    def swap(parent, old, new):
        if isinstance(parent, Gtk.Paned):
            first = parent.get_child1() is old
            parent.remove(old)
            (parent.pack1 if first else parent.pack2)(new, True, False)
        else:
            parent.remove(old)
            parent.pack_start(new, True, True, 0)

    def pane_cwd(self, pane):
        try:
            return os.readlink(f"/proc/{pane.pid}/cwd")
        except OSError:
            return pane.cwd

    def close_pane(self, pane, ask=True):
        if pane not in self.panes:
            return
        if ask and pane.args is not None and not pane.exited and not self.confirm(
                "Fermer cette session ?", f"« {pane.name()} » s'arrête. Tu pourras la reprendre depuis l'accueil.", "Fermer"):
            return
        if pane not in self.panes:  # le processus a pu se terminer pendant la confirmation
            return
        root, parent = self.root_of(pane), pane.get_parent()
        self.panes.remove(pane)
        if isinstance(parent, Gtk.Paned):
            other = parent.get_child2() if parent.get_child1() is pane else parent.get_child1()
            parent.remove(other)
            self.swap(parent.get_parent(), parent, other)
            parent.destroy()
            self.focus(self.tab_panes(root)[0])
        else:
            self.nb.remove_page(self.nb.page_num(root))
            root.destroy()
        self.refresh()

    def close_tab(self, root):
        running = [p for p in self.tab_panes(root) if p.args is not None and not p.exited]
        if running and not self.confirm("Fermer cet onglet ?", f"{len(running)} session(s) Claude s'arrêtent. "
                                        "Tu pourras les reprendre depuis l'accueil.", "Fermer"):
            return
        for p in self.tab_panes(root):
            self.close_pane(p, ask=False)

    def new_shell(self, cwd=None):
        cur = self.current()
        self.add_tab(Pane(self, cwd or (self.pane_cwd(cur) if cur else core.HOME)))

    def new_session(self, cwd=None):
        cur = self.current()
        d = Gtk.Dialog(title="Nouvelle session Claude", transient_for=self, modal=True)
        d.add_buttons("Annuler", Gtk.ResponseType.CANCEL, "Lancer", Gtk.ResponseType.OK)
        d.set_default_response(Gtk.ResponseType.OK)
        folder = Gtk.FileChooserButton(title="Dossier", action=Gtk.FileChooserAction.SELECT_FOLDER)
        folder.set_filename(cwd or (self.pane_cwd(cur) if cur else core.HOME))
        name = Gtk.Entry(placeholder_text="facultatif", activates_default=True)
        wt = Gtk.Entry(placeholder_text="facultatif : crée un worktree isolé", activates_default=True)
        model, effort = Gtk.ComboBoxText(), Gtk.ComboBoxText()
        for combo, values in ((model, MODELS), (effort, EFFORTS)):
            for v in values:
                combo.append_text(v)
            combo.set_active(0)
        g = Gtk.Grid(row_spacing=10, column_spacing=12, border_width=20)
        for i, (t, w) in enumerate((("Dossier", folder), ("Modèle", model), ("Effort", effort),
                                    ("Nom", name), ("Worktree", wt))):
            w.set_hexpand(True)
            g.attach(label(t, "dim"), 0, i, 1, 1)
            g.attach(w, 1, i, 1, 1)
        d.get_content_area().add(g)
        d.set_default_size(480, -1)
        d.show_all()
        ok = d.run() == Gtk.ResponseType.OK
        path = folder.get_filename() or core.HOME
        args, n, w = [], name.get_text().strip(), wt.get_text().strip()
        for flag, combo in (("--model", model), ("--effort", effort)):
            if combo.get_active() > 0:
                args += [flag, combo.get_active_text()]
        d.destroy()
        if ok:
            # Forme --option=valeur : une saisie qui commence par un tiret reste une valeur.
            args += [f"--name={n}"] if n else []
            args += [f"--worktree={w}"] if w else []
            self.add_tab(Pane(self, path, args, title=n))

    # ── Rafraîchissement ─────────────────────────────────────────────────────
    def refresh(self):
        if self.refreshing:
            return
        self.refreshing = True

        def work():
            live = core.live_sessions()
            return live, {s["sessionId"]: core.session_info(s["sessionId"]) for s in live}, core.usage_summary()

        def done(res, err):
            self.refreshing = False
            if err:
                return print(f"cc-home: {err}", file=sys.stderr)
            self.live, self.infos, self.usage = res
            self.match_panes()
            self.refresh_side()
            self.refresh_tabs()
            self.refresh_budget()
            self.save_open()
        background(work, done)

    def match_panes(self):
        """Relie chaque session vivante au panneau qui la contient, en remontant ses processus parents."""
        by_pid = {p.pid: p for p in self.panes if p.pid}
        seen = set()
        for s in self.live:
            pid, s["pane"] = s["pid"], None
            while pid > 1 and pid not in by_pid:
                pid = core.parent_pid(pid)
            pane = by_pid.get(pid)
            if not pane or pane in seen:
                continue
            seen.add(pane)
            s["pane"], pane.sid = pane, s["sessionId"]
            pane.title = s.get("name") or self.infos[s["sessionId"]].get("title") or pane.title
            old, pane.status = pane.status, s.get("status") or ""
            if old == "busy" and pane.status not in ("busy", "shell") and not (self.is_active() and self.current() is pane):
                pane.unread = True
                self.notify_user(pane.sid, pane.name(), STATUS.get(pane.status, ("", pane.status))[1])
        for p in self.panes:
            if p not in seen:
                p.status = ""
                if p.args is None:
                    p.sid = ""

    def notify_user(self, key, title, body):
        n = Gio.Notification.new(title)
        n.set_body(body)
        self.get_application().send_notification(key, n)

    def refresh_side(self):
        def meta(s):
            i, u = self.infos.get(s["sessionId"], {}), self.usage["sessions"].get(s["sessionId"], {})
            ctx = f"{u['context_pct']:.0f} %" if u.get("context_pct") else f"{i['context'] // 1000}k" if i.get("context") else ""
            return " · ".join(filter(None, [core.short_model(i.get("model")), i.get("effort"), ctx and f"ctx {ctx}",
                                            usd(u["last"]) if "last" in u else ""]))
        groups = [("ICI", [s for s in self.live if s["pane"]]),
                  ("AUTRES TERMINAUX", [s for s in self.live if not s["pane"]])]
        rows = [(t, [(s, s.get("name") or s["sessionId"][:8], s.get("status") or "", meta(s),
                      bool(s["pane"] and s["pane"].unread)) for s in g]) for t, g in groups]
        sig = repr([(t, [(s["sessionId"], *x) for s, *x in g]) for t, g in rows])
        if sig == self.side_sig:
            return
        self.side_sig = sig
        clear(self.side)
        for title, items in rows:
            h = Gtk.ListBoxRow(activatable=False, selectable=False)
            h.add(label(f"{title} ({len(items)})", "dim"))
            self.side.add(h)
            for s, name, status, info, unread in items:
                cls, text = STATUS.get(status, ("off", status))
                r = Gtk.ListBoxRow()
                r.action = lambda s=s: self.focus(s["pane"]) if s["pane"] in self.panes else self.external(s)
                top = box(False, 8, label("●", "wait" if unread else cls))
                top.pack_start(label(name), True, True, 0)
                r.add(box(True, 2, top, label("À lire" if unread else text.capitalize(), "dim"), label(info, "dim")))
                r.set_tooltip_text(f"{name}\n{tilde(s.get('cwd') or '')}")
                self.side.add(r)
        self.side.show_all()

    def refresh_tabs(self):
        for n in range(self.nb.get_n_pages()):
            root = self.nb.get_nth_page(n)
            panes = self.tab_panes(root) if hasattr(root, "dot") else []
            if not panes:
                continue
            last = getattr(root, "last", None)
            p = last if last in panes else panes[0]
            root.text.set_text(p.name())
            root.text.set_width_chars(min(24, len(p.name()) + 1))
            ctx = root.dot.get_style_context()
            for c in ("busy", "idle", "wait", "off"):
                ctx.remove_class(c)
            ctx.add_class("wait" if any(x.unread for x in panes) else STATUS.get(p.status, ("off",))[0])

    def refresh_budget(self):
        u, head = self.usage, []
        for k, short in (("five_hour", "5 h"), ("seven_day", "7 j")):
            big, bar, sub = self.cards[k]
            w = u["limits"].get(k)
            pct = float((w or {}).get("used_percentage") or 0)
            big.set_text(f"{pct:.0f} %" if w else "—")
            bar.set_value(min(pct, 100))
            set_level(bar, level_class(pct))
            sub.set_text(f"Réinitialisée dans {duration(w['resets_at'] - time.time())} · relevé {ago(u['limits_at'])}"
                         if w else "Connue après un message envoyé ici")
            if w:
                head.append(f"{short} {pct:.0f} %")
        day, budget = u["today"], self.cfg["daily_budget_usd"]
        for k, v, limit, text in (("today", day, budget, "Aucun budget défini"),
                                  ("week", u["week"], budget * 7, f"Moyenne {usd(u['week'] / 7)} par jour")):
            big, bar, sub = self.cards[k]
            pct = 100 * v / limit if limit else 0
            big.set_text(usd(v))
            bar.set_value(min(pct, 100))
            set_level(bar, level_class(pct))
            sub.set_text(f"{pct:.0f} % de {usd(limit)}" if limit else text)
        head.append(f"{usd(day)} aujourd'hui")
        self.head.set_text("   ".join(head))
        if budget and day >= budget:
            self.alert("day" + time.strftime("%F"), "Budget du jour dépassé", f"{usd(day)} sur {usd(budget)}")
        cap = self.cfg["session_budget_usd"]
        for s in self.live:
            cost = u["sessions"].get(s["sessionId"], {}).get("last", 0)
            if cap and cost >= cap:
                self.alert(s["sessionId"], "Budget de session dépassé", f"{s.get('name') or ''} : {usd(cost)} sur {usd(cap)}")

    def alert(self, key, title, body):
        if key not in self.alerted:
            self.alerted.add(key)
            self.notify_user("budget-" + key, title, body)

    def save_open(self):
        data = [{"sid": p.sid, "cwd": core.session_info(p.sid).get("cwd") or p.cwd, "title": p.name()}
                for p in self.panes if p.sid and not p.exited]
        if data and data != self.saved_open:
            self.saved_open = data
            core.write_json(f"{core.STATE}/open.json", data)

    # ── Clavier, dialogues, fermeture ────────────────────────────────────────
    def on_key(self, _, ev):
        ctrl, shift, alt = (bool(ev.state & m) for m in (Gdk.ModifierType.CONTROL_MASK, Gdk.ModifierType.SHIFT_MASK,
                                                         Gdk.ModifierType.MOD1_MASK))
        key, p = Gdk.keyval_name(Gdk.keyval_to_lower(ev.keyval)) or "", self.current()
        n, pages = self.nb.get_current_page(), self.nb.get_n_pages()
        act = None
        if ctrl and shift and not alt:
            act = {"n": self.new_session, "t": self.new_shell, "d": lambda: self.split(False),
                   "e": lambda: self.split(True), "h": lambda: self.nb.set_current_page(0),
                   "g": lambda: self.nb.set_current_page(1), "j": self.next_unread}.get(key)
            if p and not act:
                act = {"w": lambda: self.close_pane(p), "c": p.copy, "v": p.term.paste_clipboard,
                       "f": lambda: (p.search.show(), p.search.grab_focus())}.get(key)
        if ctrl and not alt and not act:
            act = {"Page_Up": lambda: self.nb.set_current_page((n - 1) % pages),
                   "Page_Down": lambda: self.nb.set_current_page((n + 1) % pages),
                   "plus": lambda: self.zoom(0.1), "equal": lambda: self.zoom(0.1), "KP_Add": lambda: self.zoom(0.1),
                   "minus": lambda: self.zoom(-0.1), "KP_Subtract": lambda: self.zoom(-0.1)}.get(key)
        if key == "f11":
            act = self.unfullscreen if self.get_window().get_state() & Gdk.WindowState.FULLSCREEN else self.fullscreen
        if act:
            act()
        return bool(act)

    def next_unread(self):
        for want in (lambda p: p.unread, lambda p: p.status == "waiting", lambda p: p.status == "idle"):
            found = [p for p in self.panes if want(p) and p is not self.current()]
            if found:
                return self.focus(found[0])

    def zoom(self, step):
        self.cfg["font_scale"] = round(min(3, max(0.5, self.cfg["font_scale"] + step)), 1)
        core.write_json(core.CONFIG, self.cfg)
        for p in self.panes:
            p.term.set_font_scale(self.cfg["font_scale"])

    def message(self, title, body):
        d = Gtk.MessageDialog(transient_for=self, modal=True, buttons=Gtk.ButtonsType.CLOSE, text=title, secondary_text=body)
        d.run()
        d.destroy()

    def confirm(self, title, body, verb):
        d = Gtk.MessageDialog(transient_for=self, modal=True, text=title, secondary_text=body)
        d.add_buttons("Annuler", Gtk.ResponseType.CANCEL, verb, Gtk.ResponseType.OK)
        d.set_default_response(Gtk.ResponseType.CANCEL)
        ok = d.run() == Gtk.ResponseType.OK
        d.destroy()
        return ok

    def on_close(self, *_):
        running = [p for p in self.panes if p.args is not None and not p.exited]
        return bool(running) and not self.confirm(
            "Quitter cc-home ?", f"{len(running)} session(s) Claude s'arrêtent. L'accueil proposera de les rouvrir.", "Quitter")


def main():
    if os.environ.get("CLAUDECODE"):  # lancé depuis une session Claude : ne pas transmettre son identité aux nouvelles
        for k in [k for k in os.environ if k.startswith(("CLAUDE_CODE_", "CLAUDE_PID", "CLAUDE_EFFORT")) or k == "CLAUDECODE"]:
            del os.environ[k]
    if not shutil.which(SHELL):
        sys.exit(f"cc-home : shell introuvable ({SHELL})")
    GLib.set_prgname(APP_ID)
    app = Gtk.Application(application_id=APP_ID)

    def activate(a):
        if a.get_active_window():
            return a.get_active_window().present()
        Gtk.Settings.get_default().set_property("gtk-application-prefer-dark-theme", True)
        css = Gtk.CssProvider()
        css.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        a.win = Window(a)
        a.win.present()
    app.connect("activate", activate)
    return app.run([])


if __name__ == "__main__":
    sys.exit(main())
