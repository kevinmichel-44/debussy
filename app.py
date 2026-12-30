#!/usr/bin/python3
"""Debussy : terminal léger pour piloter ses sessions Claude Code."""
import os
import shutil
import sys
import time

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

import core  # noqa: E402
import dialogs  # noqa: E402
import lang  # noqa: E402
import prs  # noqa: E402
import search  # noqa: E402
import system  # noqa: E402
import theme  # noqa: E402
from emblem import Emblem  # noqa: E402
from extensions import Extensions  # noqa: E402
from glyphs import Glyph, tool  # noqa: E402
from lang import tr  # noqa: E402
from terminal import SHELL, Pane  # noqa: E402
from widgets import (Days, List, add_classes, ago, background, basename, box, button, clock, duration, icon,  # noqa: E402
                     label, level, open_url, percent, row, scrolled, set_class, short_age, size, spread, status_icon, tilde,
                     usd)

APP_ID = "io.github.debussy"
PAGES = (("queue", "À traiter"), ("home", "Accueil"), ("worktrees", "Worktrees"), ("extensions", "Extensions"),
         ("terminals", "Terminaux"))


# Touches 1 à 9, et leur modificateur. Sur Mac, Option sert à écrire des signes comme { ou [.
DIGITS = (18, 19, 20, 21, 23, 22, 26, 28, 25) if system.MAC else tuple(range(10, 19))
LINE_MASK = Gdk.ModifierType.MOD2_MASK if system.MAC else Gdk.ModifierType.MOD1_MASK


class Window(Gtk.ApplicationWindow):
    MAX_JOBS = 6  # jobs détaillés par PR

    def __init__(self, app):
        super().__init__(application=app, title="Debussy")
        screen = Gdk.Display.get_default()
        area = self.area = (screen.get_primary_monitor() or screen.get_monitor(0)).get_workarea()
        self.set_default_size(min(1400, area.width), min(880, area.height - 40))  # 40 : barre de titre
        if system.MAC:  # sinon la barre de titre passe sous la barre de menus
            self.placing = self.connect("map-event", lambda *_: GLib.idle_add(self.place) and False)
        self.cfg = core.load_config()
        self.font = "Menlo 13"
        if not system.MAC:
            self.font = Gio.Settings.new("org.gnome.desktop.interface").get_string("monospace-font-name")
        self.panes, self.active, self.live, self.usage, self.recent_all = [], None, [], None, []
        self.infos, self.side_sig, self.refreshing, self.alerted = {}, None, False, set()
        lang.use(self.cfg["language"])
        self.previous = core.read_json(f"{core.STATE}/open.json", []) or []
        self.saved_open, self.toast_timer = None, 0
        self.tracker, self.polling, self.links = prs.Tracker(), False, {}
        # {groupe: [(libellé, touches, action)]}. Source unique du clavier, de la palette et de la fiche des raccourcis.
        self.groups = {
            "Sessions": [
                ("Rechercher ou lancer", "ctrl+shift+p", self.palette),
                ("Nouvelle session", "ctrl+shift+n", self.new_session),
                ("Nouveau shell", "ctrl+shift+t", self.new_shell),
                ("Session suivante à traiter", "ctrl+shift+j", self.next_session),
                ("Arrêter la session d'arrière-plan", "", self.stop_current),
            ],
            "Pages": [
                ("À traiter", "ctrl+shift+a", lambda: self.show_page("queue")),
                ("Accueil", "ctrl+shift+h", lambda: self.show_page("home")),
                ("Worktrees", "ctrl+shift+g", lambda: self.show_page("worktrees")),
                ("Extensions", "ctrl+shift+x", lambda: self.show_page("extensions")),
                ("Terminaux", "ctrl+shift+l", lambda: self.show_page("terminals")),
                ("Réglages", "ctrl+shift+s", lambda: self.settings()),
                ("Raccourcis", "f1", lambda: dialogs.shortcuts(self, self.groups)),
            ],
            "Terminal": [
                ("Terminal précédent", "ctrl+page_up", lambda: self.step(-1)),
                ("Terminal suivant", "ctrl+page_down", lambda: self.step(1)),
                ("Diviser à droite", "ctrl+shift+d", lambda: self.split(False)),
                ("Diviser en bas", "ctrl+shift+e", lambda: self.split(True)),
                ("Fermer le panneau", "ctrl+shift+w", lambda: self.on_current(self.close_pane)),
                ("Copier", "ctrl+shift+c", lambda: self.on_current(Pane.copy)),
                ("Coller", "ctrl+shift+v", lambda: self.on_current(lambda p: p.term.paste_clipboard())),
                ("Chercher dans le terminal", "ctrl+shift+f", lambda: self.on_current(Pane.open_search)),
            ],
            "Affichage": [
                ("Agrandir le texte", "ctrl+plus", lambda: self.zoom(0.1)),
                ("Réduire le texte", "ctrl+minus", lambda: self.zoom(-0.1)),
                ("Plein écran", "f11", self.toggle_fullscreen),
                ("Afficher ou masquer la liste des sessions", "ctrl+shift+b", self.toggle_side),
            ],
        }
        self.commands = [c for g in self.groups.values() for c in g]
        self.keymap = {k: f for _, k, f in self.commands if k}
        self.css = Gtk.CssProvider()
        self.gtk_theme = Gtk.Settings.get_default().get_property("gtk-theme-name") or ""
        self.apply_theme(self.cfg["palette"])
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), self.css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_titlebar(Gtk.HeaderBar(show_close_button=True))
        self.wt_gen, self.nb = 0, None
        self.build()
        self.connect("key-press-event", self.on_key)
        self.connect("delete-event", self.on_close)
        self.refresh()
        self.load_recent()
        self.load_repos()
        if core.config_error():
            self.say(tr("Réglages illisibles, valeurs par défaut utilisées. {path} : {err}", path=core.CONFIG,
                        err=core.config_error()), error=True)
        GLib.timeout_add_seconds(2, lambda: self.refresh() or True)
        GLib.timeout_add_seconds(60, lambda: self.load_recent() or True)
        GLib.timeout_add_seconds(1, self.tick_clocks)

    def frame(self):
        """Position à l'écran de la fenêtre visible, sans son ombre."""
        _, x, y = self.get_window().get_origin()
        head, foot = self.get_titlebar().get_allocation(), self.get_child().get_allocation()
        return x + head.x, y + head.y, head.width, foot.y + foot.height - head.y

    def place(self):
        """Centre la fenêtre dans la zone libre, à l'ouverture seulement."""
        self.disconnect(self.placing)
        area, (x, y, w, h) = self.area, self.frame()
        px, py = self.get_position()
        self.move(px + area.x + max(0, area.width - w) // 2 - x, py + area.y + max(0, area.height - h) // 2 - y)
        return False

    def keys(self, command):
        return dialogs.keys_label(next(k for t, k, _ in self.commands if t == command))

    def tip(self, command):
        return f"{tr(command)} ({self.keys(command)})"

    # ── Structure ────────────────────────────────────────────────────────────
    def set_language(self, name):
        """Reconstruit la fenêtre dans une autre langue, autour des terminaux, qui continuent."""
        self.set_cfg("language", name)
        lang.use(name)
        page = self.stack.get_visible_child_name()
        self.tabs.remove(self.nb)
        self.get_child().destroy()
        for w in self.get_titlebar().get_children():
            w.destroy()
        self.side_sig = None
        self.wt_gen += 1  # une lecture en cours ne remplit pas la nouvelle liste
        self.build()
        self.show_page(page)
        self.fill_recent()
        self.load_repos()
        self.refresh_panes()
        self.refresh()

    def build(self):
        hb = self.get_titlebar()
        self.heading = add_classes(Gtk.Label(ellipsize=Pango.EllipsizeMode.END), "title")
        hb.set_custom_title(self.heading)
        side = "Afficher ou masquer la liste des sessions"
        hb.pack_start(tool("sidebar", self.tip(side), self.toggle_side))
        for text, ic, cb in (("Nouvelle session", "plus", self.new_session),
                             ("Nouveau shell", "terminal", self.new_shell),
                             ("Rechercher ou lancer", "search", self.palette)):
            hb.pack_end(tool(ic, self.tip(text), cb))
        hb.show_all()

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=120)
        self.stack.add_named(self.build_home(), "home")
        self.stack.add_named(self.build_queue(), "queue")
        self.stack.add_named(self.build_worktrees(), "worktrees")
        self.extensions = Extensions(self)
        self.stack.add_named(self.extensions, "extensions")
        self.stack.add_named(self.build_terminals(), "terminals")

        pages = add_classes(box(True, 2), "pages")
        self.nav, first = {}, None
        for name, text in PAGES:
            b = Gtk.RadioButton.new_from_widget(first)
            first = first or b
            b.set_mode(False)
            if name != "terminals":  # sans bouton : la liste des sessions y mène
                b.add(spread(box(False, 10, Glyph(name), label(tr(text)))))
            if name == "queue":
                self.count = add_classes(Gtk.Label(no_show_all=True, valign=Gtk.Align.CENTER), "badge")
                b.get_child().pack_end(self.count, False, False, 0)
            b.set_tooltip_text(self.tip(text))
            b.connect("toggled", lambda w, n=name: w.get_active() and self.show_page(n))
            self.nav[name] = b
            if name != "terminals":
                pages.pack_start(b, False, False, 0)
        for text, command, ic, cb in (
                ("Réglages", "Réglages", "settings", lambda: self.settings()),
                ("Aide", "Raccourcis", "help", lambda: dialogs.shortcuts(self, self.groups))):
            b = Gtk.Button()
            b.add(box(False, 8, Glyph(ic), label(tr(text))))
            b.set_tooltip_text(self.tip(command))
            b.connect("clicked", lambda _, f=cb: f())
            self.nav[command] = b
        foot = add_classes(box(False, 2, self.nav.pop("Réglages"), self.nav.pop("Raccourcis")), "pages")

        self.side, self.side_pane = List(), None
        self.side.connect("row-activated", lambda *_: self.select_side())
        self.side.state(tr("Chargement des sessions…"))
        self.side_box = add_classes(box(True, 0, pages), "side")
        self.side_box.pack_start(scrolled(self.side), True, True, 0)
        self.side_box.pack_start(foot, False, False, 0)
        self.side_box.set_size_request(270, -1)
        body = Gtk.Paned()
        body.pack1(self.side_box, False, False)
        self.toast_text = label("", wrap=True)
        self.toast_text.set_max_width_chars(60)
        self.toast = add_classes(spread(self.toast_text, button(tr("Fermer"), self.hide_toast)), "toast")
        self.toast.set_halign(Gtk.Align.END)
        self.toast.set_valign(Gtk.Align.START)  # en haut : la saisie de Claude est en bas du terminal
        over = Gtk.Overlay()
        over.add(self.stack)
        over.add_overlay(self.toast)
        body.pack2(over, True, False)

        self.bar_sign, self.bar_text, self.bar_sig = Gtk.Box(), label("", "dim"), None
        self.head = add_classes(Gtk.Label(), "dim")
        bar = add_classes(spread(box(False, 8, self.bar_sign, self.bar_text), self.head, spacing=16), "status")

        root = box()
        root.pack_start(body, True, True, 0)
        root.pack_start(bar, False, False, 0)
        self.add(root)
        self.show_all()
        self.toast.hide()
        self.show_page("home")

    def show_page(self, name):
        self.stack.set_visible_child_name(name)
        self.nav[name].set_active(True)
        if name == "worktrees" and not self.repos_loaded:
            self.load_repos()
        if name == "extensions":
            self.extensions.open()
        if name == "terminals" and self.current():
            self.current().term.grab_focus()
        self.refresh_bar()

    def toggle_side(self):
        self.side_box.set_visible(not self.side_box.get_visible())

    def toggle_fullscreen(self):
        full = self.get_window().get_state() & Gdk.WindowState.FULLSCREEN
        (self.unfullscreen if full else self.fullscreen)()

    def say(self, text, error=False):
        """Message par-dessus la page, sans la redimensionner. Un succès part seul, une erreur attend."""
        if self.toast.get_visible() and not self.toast_timer:  # une erreur encore ouverte n'est pas remplacée
            text, error = f"{self.toast_text.get_text()}\n{text}", True
        self.stop_toast_timer()
        self.toast_text.set_text(text)
        set_class(self.toast, "error" if error else "", "error")
        self.toast.show()
        if not error:
            self.toast_timer = GLib.timeout_add_seconds(5, self.expire_toast)

    def stop_toast_timer(self):
        if self.toast_timer:
            GLib.source_remove(self.toast_timer)
        self.toast_timer = 0

    def expire_toast(self):
        self.toast_timer = 0  # la source s'arrête en rendant False
        self.toast.hide()
        return False

    def hide_toast(self):
        self.stop_toast_timer()
        self.toast.hide()

    def confirm(self, title, body, verb):
        return dialogs.confirm(self, title, body, verb)

    def set_cfg(self, key, value):
        old = self.cfg[key]
        try:
            self.cfg = core.save_config(key, value)
        except (OSError, ValueError) as e:
            self.cfg[key] = value  # vaut jusqu'à la fermeture
            self.say(tr("Réglage non enregistré. {err}", err=e), error=True)
        if key in (n[0] for n in dialogs.NUMBERS):
            self.alerted.clear()
        if key == "roots" and value != old:
            self.repos_loaded = False

    def settings(self):
        while dialogs.settings(self):  # la langue a changé : le dialogue revient, traduit
            pass
        if not self.repos_loaded:  # les dossiers ont changé
            self.load_repos()

    # ── Accueil ──────────────────────────────────────────────────────────────
    def build_home(self):
        self.cards, self.days = {}, Days()
        cards = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True, column_spacing=8, row_spacing=8,
                            min_children_per_line=2, max_children_per_line=2)
        cards.connect("size-allocate", self.fit_cards)
        for key, title in (("five_hour", tr("Limite 5 h")), ("seven_day", tr("Limite 7 jours")),
                           ("today", tr("Coût du jour")), ("week", tr("Coût sur 7 jours"))):
            big, bar, sub = label("—", "big"), Gtk.LevelBar(min_value=0, max_value=100), label("", "dim", wrap=True)
            for o in ("low", "high", "full"):
                bar.remove_offset_value(o)
            body = box(True, 8, label(title, "dim"), big, bar, sub)
            cards.add(add_classes(spread(body, self.days, spacing=16) if key == "week" else body, "card"))
            self.cards[key] = (big, bar, sub)
        for c in cards.get_children():
            c.set_can_focus(False)
        self.finder, self.hits = None, []
        self.filter = Gtk.SearchEntry(placeholder_text=tr("Chercher par titre, dossier ou texte des conversations"))
        self.filter.connect("search-changed", lambda *_: self.search_past())
        self.recent, self.recent_sig = List(), None
        self.recent.state(tr("Chargement des sessions passées…"))
        self.reopen = button("", self.reopen_previous)
        self.reopen.set_no_show_all(True)
        if self.previous:
            self.reopen.set_label(tr("Rouvrir {n} session(s) de la dernière fois", n=len(self.previous)))
            self.reopen.show()
        page = box(True, 16, cards, spread(label(tr("Reprendre une session"), "h1"), self.reopen), self.filter)
        page.pack_start(scrolled(self.recent), True, True, 0)
        page.set_border_width(24)
        return add_classes(page, "page")

    @staticmethod
    def fit_cards(cards, alloc):
        """Quatre cartes sur une ligne, ou deux sur deux lignes. Jamais trois et une."""
        n = 4 if alloc.width >= 1100 else 2
        if cards.get_max_children_per_line() != n:
            GLib.idle_add(lambda: (cards.set_max_children_per_line(n), cards.set_min_children_per_line(n)) and False)

    def load_recent(self):
        def done(rows, err):
            if err:
                return self.recent.state(tr("Sessions illisibles : {err}", err=err), tr("Réessayer"), self.load_recent)
            self.recent_all = rows
            self.fill_recent()
        background(core.recent_sessions, done)

    def past(self):
        live = {s["sessionId"] for s in self.live}
        return [i for i in self.recent_all if i["sid"] not in live]

    def search_past(self):
        """Filtre les titres tout de suite, puis cherche dans le texte des conversations."""
        if self.finder:
            self.finder.cancel()
        text = self.filter.get_text().strip()
        self.finder, self.hits = search.Search(text) if len(text) >= 3 else None, []
        self.fill_recent()
        finder = self.finder

        def done(found, err):
            if finder is not self.finder:
                return  # une recherche plus récente a commencé
            self.finder, self.hits = None, found or []
            if err:
                self.say(tr("Recherche impossible : {err}", err=err), error=True)
            self.fill_recent()
        if finder:
            background(finder.run, done)

    def fill_recent(self):
        words = core.fold(self.filter.get_text()).split()
        found = [i for i in self.past() if all(w in core.fold(f"{i['title']} {i['cwd']}") for w in words)]
        titles = {i["sid"] for i in found}
        hits = [(i, text) for i, text in self.hits if i["sid"] not in titles]
        sig = [(i["sid"], i["title"], ago(i["mtime"]), i["model"], i["effort"], text)
               for i, text in [(i, None) for i in found] + hits]
        if sig and sig == self.recent_sig:
            return
        self.recent_sig = sig

        def past_row(i, *more):
            meta = " · ".join(filter(None, [core.short_model(i["model"]), i["effort"], tilde(i["cwd"])]))
            return row(box(True, 2, spread(label(i["title"]), label(ago(i["mtime"]), "dim")), label(meta, "dim"), *more),
                       sid=i["sid"], action=lambda: self.resume(i))
        rows = [past_row(i) for i in found]
        if hits:
            rows.append(row(label(tr("DANS LES CONVERSATIONS ({n})", n=len(hits))), "head"))
            rows += [past_row(i, label(text, wrap=True, lines=2)) for i, text in hits]
        self.recent.refill(rows)
        if self.finder:
            self.recent.empty(tr("Recherche dans les conversations…"))
        elif words:
            self.recent.empty(tr("Aucune session passée ne correspond."), tr("Effacer la recherche"),
                              lambda: self.filter.set_text(""))
        else:
            self.recent.empty(tr("Aucune session passée."), tr("Nouvelle session"), self.new_session)

    def reopen_previous(self):
        self.reopen.hide()
        previous, self.previous = self.previous, []
        for s in previous:
            self.resume(s)

    def resume(self, info):
        sid = info["sid"]
        pane = next((p for p in self.panes if p.sid == sid), None)
        if pane:
            return self.focus(pane)
        ext = next((s for s in core.live_sessions() if s["sessionId"] == sid), None)
        if ext:
            return self.open_session(ext)
        self.add_tab(Pane(self, info.get("cwd") or core.HOME, ["--resume", sid], sid, info.get("title", "")))

    def open_session(self, s):
        """Affiche une session vivante, où qu'elle tourne."""
        if s.get("pane") in self.panes:
            return self.focus(s["pane"])
        if s.get("kind") != "interactive" and s.get("jobId"):
            pane = next((p for p in self.panes if p.attached == s["jobId"] and not p.exited), None)
            if pane:
                return self.focus(pane)
            return self.add_tab(Pane(self, s.get("cwd") or core.HOME, ["attach", s["jobId"]], s["sessionId"], self.name_of(s)))
        self.say(tr("« {name} » tourne dans un autre terminal (pid {pid}). Pour l'ouvrir ici, quitte-la là-bas avec /exit, "
                    "puis reprends-la depuis l'accueil.", name=self.name_of(s), pid=s["pid"]), error=True)

    @staticmethod
    def name_of(s):
        return s.get("name") or s["sessionId"][:8]

    # ── À traiter ────────────────────────────────────────────────────────────
    def build_queue(self):
        self.queue, self.queue_sig = List(), None
        self.queue.state(tr("Chargement des sessions…"))
        self.pr_list, self.pr_sig, self.clocks = List(), None, []
        self.pr_list.state(tr("Aucune PR ouverte dans les sessions en cours."))
        self.pr_note = label("", "dim", wrap=True)
        lists = box(True, 16, label(tr("À traiter"), "h1"), self.queue,
                    label(tr("Pull requests ouvertes"), "h1"), self.pr_note, self.pr_list)
        page = box()
        page.pack_start(scrolled(lists), True, True, 0)
        page.set_border_width(24)
        return add_classes(page, "page")

    def to_handle(self):
        """Attentes d'abord, puis résultats non lus. La plus ancienne d'abord."""
        rank = {"waiting": 0, "unread": 1}
        return sorted((s for s in self.live if s["state"] in rank),
                      key=lambda s: (rank[s["state"]], s.get("statusUpdatedAt") or 0))

    def refresh_queue(self):
        found = self.to_handle()
        self.count.set_text(str(len(found)))
        self.count.set_visible(bool(found))
        shown = [(s, self.name_of(s), s["state"], short_age((s.get("statusUpdatedAt") or 0) / 1000),
                  core.reason(s["state"], s.get("waitingFor"), self.infos.get(s["sessionId"], {}))) for s in found]
        sig = repr([(s["sessionId"], *x) for s, *x in shown])
        if sig == self.queue_sig:
            return
        self.queue_sig = sig
        rows = []
        for s, name, state, age, why in shown:
            place = "" if s["pane"] else tr("Arrière-plan") if s.get("jobId") else tr("Autre terminal")
            head = " · ".join(filter(None, [theme.word(state), age, place, tilde(s.get("cwd") or "")]))
            body = box(True, 4, label(name), label(head, "dim"))
            if why:
                text = "\n".join(x for x in why.split("\n") if x.strip())[:600]
                body.pack_start(label(text, wrap=True, lines=3), False, False, 0)
            rows.append(row(box(False, 12, Emblem(state)), sid=s["sessionId"], action=lambda s=s: self.open_session(s)))
            rows[-1].get_child().pack_start(body, True, True, 0)
        self.queue.refill(rows)
        self.queue.empty(tr("Rien à traiter. Les sessions qui attendent une réponse ou ont fini apparaissent ici."))

    # ── Pull requests ────────────────────────────────────────────────────────
    def prs_of(self, s):
        return self.tracker.view(self.links.get(s["sessionId"], []), links_only=not self.cfg["github"])

    def poll_prs(self):
        urls = list(dict.fromkeys(u for s in self.live for u in self.links.get(s["sessionId"], [])))
        due = self.tracker.due(urls) if self.cfg["github"] and not self.polling else []
        if not due:
            return

        def done(ended, err):
            self.polling = False
            for pr in ended or []:
                name = tr(theme.CI[pr["ci"]][2]) + (tr(" : ") + ", ".join(pr["failing"][:3]) if pr["failing"] else "")
                self.notify_user("ci-" + pr["url"], f"{pr['repo']} #{pr['number']}", f"{name}\n{pr['title']}")
            self.refresh_side()
            self.refresh_prs()
        self.polling = True
        background(lambda: self.tracker.poll(due), done)

    def refresh_prs(self):
        t, shown = self.tracker, {}
        for s in self.live:
            for pr in self.prs_of(s):
                if prs.is_open(pr) or not pr["state"]:
                    shown.setdefault(pr["url"], (pr, []))[1].append(self.name_of(s))
        note = ""
        if not self.cfg["github"]:
            note = tr("Lecture de GitHub désactivée dans les réglages : liens seulement.")
        elif t.error:
            note = tr("GitHub ne répond pas : {err}. État relevé {age}.", err=t.error, age=ago(t.at) if t.at else tr("jamais"))
        elif any(pr["live"] for pr, _ in shown.values()):
            note = tr("En direct : relevé toutes les {s} secondes.", s=prs.LIVE_DELAY)
        self.pr_note.set_text(note)
        self.pr_note.set_visible(bool(note))
        sig = repr(shown)
        if sig == self.pr_sig:
            return
        self.pr_sig, self.clocks = sig, []
        order = sorted(shown.values(), key=lambda x: (x[0]["ci"] != "failed", not x[0]["live"]))  # échecs, puis en cours
        self.pr_list.refill(self.pr_row(pr, names) for pr, names in order)
        self.pr_list.empty(tr("Aucune PR ouverte dans les sessions en cours."))
        self.tick_clocks()

    def tick_clocks(self):
        """Durée des jobs en cours, sans reconstruire la liste."""
        if self.stack.get_visible_child_name() == "queue":
            for lb, start in self.clocks:
                lb.set_text(clock(time.time() - start))
        return True

    def pr_row(self, pr, names):
        ic, color, word = theme.CI.get(pr["ci"], ("radio-symbolic", "mfg", "Pas de CI" if pr["state"] else ""))
        threads = tr("{n} fil(s) de review ouvert(s)", n=pr["threads"]) if pr["threads"] else ""
        count = f"{pr['done']}/{pr['total']} jobs" if pr["total"] else ""
        meta = " · ".join(filter(None, [tr(theme.PR_STATES.get(pr["state"], "")), tr(word), threads, ", ".join(names)]))
        title = label(f"{pr['repo']} #{pr['number']}  {pr['title']}")
        text = box(True, 4, spread(title, label(count, "dim")), label(meta, "dim"))
        if pr["live"]:
            bar = Gtk.LevelBar(min_value=0, max_value=pr["total"], value=pr["done"])
            for o in ("low", "high", "full"):
                bar.remove_offset_value(o)
            text.pack_start(set_class(bar, "danger" if pr["failing"] else "", "danger"), False, False, 0)
        for job in pr["jobs"][:self.MAX_JOBS]:
            text.pack_start(self.job_line(job), False, False, 0)
        if len(pr["jobs"]) > self.MAX_JOBS:
            text.pack_start(label(tr("et {n} autre(s) job(s)", n=len(pr["jobs"]) - self.MAX_JOBS), "dim"), False, False, 0)
        r = row(box(False, 12, icon(ic, color)), sid=pr["url"],
                action=lambda: open_url(self, pr["url"]))
        r.get_child().pack_start(text, True, True, 0)
        r.set_tooltip_text(tr("Ouvrir {url}", url=pr["url"]))
        return r

    def job_line(self, job):
        """Un job échoué ou en cours. Un clic ouvre son journal."""
        ic, color, word = theme.CI["failed" if job["failed"] else "pending"]
        side = label(tr("Échec") if job["failed"] else "", "danger" if job["failed"] else "dim")
        if job["start"] and not job["failed"]:
            self.clocks.append((side, job["start"]))
        b = Gtk.Button(sensitive=job["url"].startswith("https://"))
        b.add(spread(box(False, 8, icon(ic, color), label(job["name"])), side))
        b.set_tooltip_text(tr("{word} : ouvrir le journal de {job}", word=tr(word), job=job["name"]))
        b.connect("clicked", lambda *_: open_url(self, job["url"]))
        return add_classes(b, "flat", "job")

    # ── Worktrees ────────────────────────────────────────────────────────────
    def build_worktrees(self):
        self.repo, self.repos_loaded, self.wt_known = None, False, {}
        self.repos, self.wts = List(), List(selection_mode=Gtk.SelectionMode.NONE)
        self.wts.state(tr("Choisis un dépôt dans la liste."))
        self.wt_title = label(tr("Worktrees"), "h1")
        self.only_free = Gtk.CheckButton(label=tr("Supprimables seulement"))
        self.only_free.connect("toggled", lambda *_: self.wts.invalidate_filter())
        self.wts.set_filter_func(lambda r: not self.only_free.get_active() or r.free)
        self.wt_count = label("", "dim")
        self.wt_sizes = button(tr("Tailles"), self.compute_sizes, tip=tr("Calculer la taille de chaque worktree"))
        self.wt_all = button(tr("Tout sélectionner"), self.select_all)
        self.wt_remove = button(tr("Supprimer"), lambda: self.delete_worktrees(self.selected()), "delete",
                                tip=tr("Supprimer la sélection"))
        self.wt_bar = spread(self.wt_count, self.wt_sizes, self.wt_all, self.wt_remove)
        right = box(True, 12, spread(self.wt_title, self.only_free, button(tr("Actualiser"), self.reload_worktrees)), self.wt_bar)
        right.pack_start(scrolled(self.wts), True, True, 0)
        right.set_border_width(24)
        p = Gtk.Paned()
        left = scrolled(self.repos)
        left.set_size_request(230, -1)
        p.pack1(left, False, False)
        p.pack2(right, True, False)
        return add_classes(p, "page")

    def reload_worktrees(self):
        self.load_repos()
        if self.repo:
            self.load_worktrees(self.repo)

    def load_repos(self):
        def work():
            out = []
            for r in core.find_repos(self.cfg["roots"]):
                try:
                    out.append((r, core.list_worktrees(r)))
                except Exception as e:  # un dépôt cassé ne cache pas les autres
                    print(f"debussy: {r}: {e}", file=sys.stderr)
            return sorted(out, key=lambda x: -len(x[1]))

        def done(rows, err):
            if err:
                return self.repos.state(tr("Dépôts illisibles : {err}", err=err), tr("Réessayer"), self.load_repos)
            self.wt_known = dict(rows)
            self.repos.fill(row(box(True, 0, spread(label(basename(repo)), label(str(len(w) - 1) if len(w) > 1 else "", "dim")),
                                    label(tilde(os.path.dirname(repo)), "dim")),
                                action=lambda repo=repo: self.load_worktrees(repo)) for repo, w in rows)
            self.repos.empty(tr("Aucun dépôt git dans les dossiers configurés."), tr("Réglages"), lambda: self.settings())
        self.repos_loaded = True
        if not self.wt_known:
            self.repos.state(tr("Recherche des dépôts…"))
        background(work, done)

    def load_worktrees(self, repo):
        self.repo = repo
        self.wt_gen += 1
        gen = self.wt_gen
        self.wt_title.set_text(basename(repo))
        self.wts.state(tr("Lecture des worktrees…"))

        def work():
            wts, merged = core.list_worktrees(repo), {}
            if self.cfg["github"]:
                try:
                    merged = prs.merged_heads(core.git(repo, "remote", "get-url", "origin"), [w["head"] for w in wts])
                except Exception as e:  # sans GitHub, les commits non poussés bloquent, comme avant
                    print(f"debussy: {repo}: {e}", file=sys.stderr)
            return wts, system.cwds(), merged

        def listed(res, err):
            if gen != self.wt_gen:
                return
            if err:
                return self.wts.state(tr("Worktrees illisibles : {err}", err=err), tr("Réessayer"),
                                      lambda: self.load_worktrees(repo))
            wts, busy, merged = res
            self.wt_title.set_text(tr("{name} : {n} worktree(s)", name=basename(repo), n=len(wts) - 1))
            self.wts.fill(self.worktree_row(w, busy, merged, gen) for w in wts)
            self.wts.empty(tr("Aucun worktree supprimable ici."), tr("Tout afficher"), lambda: self.only_free.set_active(False))
            self.count_selected()
        self.count_selected()
        background(work, listed)

    def worktree_row(self, w, busy, merged, gen):
        state = label(tr("Analyse…"), "dim", wrap=True)
        check = Gtk.CheckButton(sensitive=False, valign=Gtk.Align.CENTER)
        check.get_accessible().set_name(tr("Sélectionner {name}", name=basename(w["path"])))
        check.connect("toggled", lambda *_: self.count_selected())
        text = spread(box(True, 2, label(w["branch"] or tr("HEAD détachée")), label(tilde(w["path"]), "dim"), state),
                      button("Session", lambda: self.new_session(w["path"])),
                      button("Shell", lambda: self.new_shell(w["path"])))
        r = row(box(False, 12, check), "plain", free=False, w=w, check=check, size=None, merged=merged, note=[])
        r.get_child().pack_start(text, True, True, 0)
        r.show_note = lambda: state.set_text(" · ".join(filter(None, [*r.note, size(r.size) if r.size is not None else ""])))

        def done(st, err):
            if gen != self.wt_gen:
                return
            if err:
                return state.set_text(tr("État illisible : {err}", err=err))
            r.free = not st["blocks"]
            check.set_sensitive(r.free)
            check.set_tooltip_text("" if r.free else tr("Bloqué : ") + ", ".join(st["blocks"]))
            r.note = [ago(st["age"]) if st["age"] else "",
                      tr("PR #{number} mergée", number=merged[w["head"]]) if st.get("merged") else "",
                      ", ".join(st["blocks"]) or tr("supprimable")]
            r.show_note()
            r.changed()
            self.count_selected()
        background(lambda: core.worktree_state(w, busy, merged) if gen == self.wt_gen else None, done)
        return r

    def selected(self):
        return [r for r in self.wts.get_children() if r.check.get_active()]

    def count_selected(self):
        rows, chosen = self.wts.get_children(), self.selected()
        known = [r.size for r in chosen if r.size is not None]
        total = f" · {size(sum(known))}" + (tr(" ou plus") if len(known) < len(chosen) else "") if known else ""
        self.wt_count.set_text(tr("{n} sélectionné(s)", n=len(chosen)) + total if chosen else
                               tr("{n} supprimable(s)", n=sum(r.free for r in rows)) if rows else "")
        self.wt_remove.set_sensitive(bool(chosen))
        self.wt_all.set_sensitive(any(r.free for r in rows))
        self.wt_sizes.set_sensitive(bool(rows))

    def select_all(self):
        rows = [r for r in self.wts.get_children() if r.free]
        on = not all(r.check.get_active() for r in rows)
        for r in rows:
            r.check.set_active(on)

    def compute_sizes(self):
        """Un worktree à la fois. S'arrête si la liste change."""
        gen, todo = self.wt_gen, [r for r in self.wts.get_children() if r.size is None and not r.w["main"] and not r.w["missing"]]
        self.wt_sizes.set_sensitive(False)

        def step():
            if gen != self.wt_gen:
                return
            if not todo:
                return self.count_selected()
            r = todo.pop(0)

            def done(n, err):
                if gen != self.wt_gen:
                    return
                if err or n is None:
                    r.note.append(tr("taille illisible"))
                r.size = n
                r.show_note()
                step()
            background(lambda: core.folder_size(r.w["path"], lambda: gen != self.wt_gen), done)
        step()

    def delete_worktrees(self, rows):
        items = [(r.w, r.merged) for r in rows]

        def look():
            found = []
            for w, _ in items:
                try:
                    found.append(core.ignored_files(w["path"]))
                except Exception as e:
                    found.append(e)
            return found

        def work():
            kept = []
            for w, merged in items:  # chaque état est revérifié juste avant sa suppression
                try:
                    core.remove_worktree(w, merged)
                except Exception as e:
                    kept.append(f"{basename(w['path'])}{tr(' : ')}{e}")
            return kept

        def removed(kept, err):
            kept = [str(err)] if err else kept
            n = len(items) - len(kept)
            text = tr("{n} worktree(s) supprimé(s). Les branches sont conservées.", n=n) if n else tr("Aucun worktree supprimé.")
            self.say("\n".join([text, *([tr("Conservés :")] if kept else []), *kept]), error=bool(kept))
            self.reload_worktrees()

        def ready(ignored, err):
            if err:
                return self.say(tr("Suppression impossible : {err}", err=err), error=True)
            lines = []
            for (w, _), files in zip(items, ignored):
                lines.append(f"{tilde(w['path'])}  ({w['branch'] or tr('HEAD détachée')})")
                if isinstance(files, Exception):  # il sera conservé, et le rapport dira pourquoi
                    lines.append("      " + tr("illisible, conservé"))
                    continue
                lines += ["      " + tr("perdu : {file}", file=f) for f in files[:6]]
                lines += ["      " + tr("… et {n} autre(s)", n=len(files) - 6)] if len(files) > 6 else []
            sizes = [r.size for r in rows if r.size is not None]
            freed = tr(" {size} ou plus libérés." if len(sizes) < len(rows) else " {size} libérés.",
                       size=size(sum(sizes))) if sizes else ""
            intro = tr("Les branches sont conservées. Les fichiers ignorés par git, marqués « perdu », sont supprimés "
                       "définitivement.") + freed
            if dialogs.confirm_list(self, tr("Supprimer {n} worktree(s) ?", n=len(items)), intro, lines, tr("Supprimer")):
                self.wt_remove.set_sensitive(False)
                background(work, removed)
        if items:
            background(look, ready)

    # ── Terminaux ────────────────────────────────────────────────────────────
    def build_terminals(self):
        if not self.nb:
            self.nb = Gtk.Notebook(show_tabs=False)  # une page par terminal ou groupe divisé, choisie dans la liste de gauche
            self.nb.connect("switch-page", self.on_switch)
        empty = box(True, 12, label(tr("Aucun terminal ouvert."), "dim"), button(tr("Nouvelle session"), self.new_session),
                    button(tr("Nouveau shell"), self.new_shell))
        empty.set_halign(Gtk.Align.CENTER)
        empty.set_valign(Gtk.Align.CENTER)
        empty.show_all()  # sinon le premier enfant visible, donc affiché, serait self.nb
        self.tabs = Gtk.Stack()
        self.tabs.add_named(add_classes(empty, "page"), "empty")
        self.tabs.add_named(self.nb, "tabs")
        if self.panes:
            self.tabs.set_visible_child_name("tabs")
        return add_classes(self.tabs, "page")

    def add_tab(self, pane, focus=True):
        root = box()
        root.pack_start(pane, True, True, 0)
        root.show()
        self.panes.append(pane)
        self.tabs.set_visible_child_name("tabs")
        n = self.nb.append_page(root)
        if focus:
            self.nb.set_current_page(n)
            self.focus(pane)
        else:
            root.last = pane
        self.refresh_panes()
        self.refresh()

    def root_of(self, pane):
        w = pane
        while w and w.get_parent() is not self.nb:
            w = w.get_parent()
        return w

    def tab_panes(self, root):
        return [p for p in self.panes if self.root_of(p) is root]

    def focus(self, pane):
        n = self.nb.page_num(self.root_of(pane))
        if self.nb.get_current_page() != n:
            self.nb.set_current_page(n)
        self.set_active(pane)
        self.show_page("terminals")
        pane.term.grab_focus()

    def set_active(self, pane):
        if self.active is not pane:
            if self.active in self.panes:
                set_class(self.active, "", "active")
            self.active = pane
        root = self.root_of(pane)
        root.last = pane
        set_class(pane, "active", "active")
        set_class(root, "split" if len(self.tab_panes(root)) > 1 else "", "split")
        pane.unread = False
        self.refresh_bar()
        return False

    def on_switch(self, *_):
        def later():  # le panneau courant a pu changer entre-temps
            if self.shown_pane():
                self.focus(self.shown_pane())
            return False
        GLib.idle_add(later)

    def current(self):
        """Panneau courant, même si une autre page est affichée."""
        last = getattr(self.nb.get_nth_page(self.nb.get_current_page()), "last", None)
        return last if last in self.panes else None

    def visible_pane(self):
        """Panneau que l'utilisateur regarde, ou None s'il est dans une autre application."""
        return self.shown_pane() if self.is_active() else None

    def shown_pane(self):
        """Panneau affiché. Vaut aussi juste après un dialogue, quand la fenêtre n'est pas encore redevenue active."""
        return self.current() if self.stack.get_visible_child_name() == "terminals" else None

    def on_current(self, act):
        if self.current() and self.stack.get_visible_child_name() == "terminals":
            act(self.current())

    def step(self, step):
        """Terminal voisin de cette fenêtre, dans l'ordre de la liste."""
        panes = [r.pane for r in self.side.get_children() if getattr(r, "pane", None) in self.panes]
        if panes:
            here = self.current()
            self.focus(panes[(panes.index(here) + step) % len(panes)] if here in panes else panes[0])

    def split(self, vertical):
        cur = self.current()
        if not cur or self.stack.get_visible_child_name() != "terminals":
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
        return system.cwd(pane.pid) or pane.cwd

    def cwd(self):
        return self.pane_cwd(self.current()) if self.current() else core.HOME

    def close_pane(self, pane, ask=True):
        if pane not in self.panes:
            return
        if ask and pane.would_stop() and not self.confirm(
                tr("Fermer cette session ?"),
                tr("« {name} » s'arrête. Tu pourras la reprendre depuis l'accueil.", name=pane.name()),
                tr("Fermer")):
            return
        if pane not in self.panes:  # le processus a pu se terminer pendant la confirmation
            return
        if pane.attached and not pane.exited:
            self.say(tr("« {name} » continue en arrière-plan.", name=pane.name()))
        root, parent = self.root_of(pane), pane.get_parent()
        self.panes.remove(pane)
        if isinstance(parent, Gtk.Paned):
            other = parent.get_child2() if parent.get_child1() is pane else parent.get_child1()
            parent.remove(other)
            self.swap(parent.get_parent(), parent, other)
            parent.destroy()
            rest = self.tab_panes(root)[0]
            if self.current() is None and self.nb.get_nth_page(self.nb.get_current_page()) is root \
                    and self.stack.get_visible_child_name() == "terminals":
                self.focus(rest)
            else:  # un shell qui se termine ailleurs ne prend pas le focus
                root.last = root.last if root.last in self.panes else rest
                set_class(root, "split" if len(self.tab_panes(root)) > 1 else "", "split")
        else:
            self.nb.remove_page(self.nb.page_num(root))
            root.destroy()
            if not self.nb.get_n_pages():
                self.tabs.set_visible_child_name("empty")
        self.refresh_panes()
        self.refresh()

    def new_shell(self, cwd=None):
        self.add_tab(Pane(self, cwd or self.cwd()))

    def new_session(self, cwd=None, template=None):
        v = dialogs.Launch(self, cwd or self.cwd(), template).run()
        if v:
            self.launch(v)

    def launch_template(self, t):
        """Lance un préréglage directement, ou ouvre le dialogue si son dossier manque."""
        cwd = t.get("cwd") or self.cwd()
        if not os.path.isdir(cwd) or (t.get("worktree") and not core.in_repo(cwd)):
            return self.new_session(template=t["title"])
        self.launch({**t, "cwd": cwd})

    def launch(self, v):
        prompt = v.get("prompt", "")
        fields = core.prompt_fields(prompt)
        if fields:
            values = dialogs.ask(self, tr("Compléter le premier message"), fields, tr("Lancer"),
                                 lambda x: core.fill_prompt(prompt, x))
            if not values:
                return
            v = {**v, "prompt": core.fill_prompt(prompt, values)}
        args = core.launch_args(v)

        def started(job, err):
            if isinstance(err, LookupError):
                return self.say(str(err), error=True)
            if err:
                self.say(tr("Session lancée sans arrière-plan, elle s'arrêtera avec la fenêtre. Cause : {err}", err=err),
                         error=True)
            pane = Pane(self, v["cwd"], args if err else ["attach", job], title=v.get("name", ""))
            self.add_tab(pane, focus=self.get_focus() is held)  # ne prend pas le clavier si l'utilisateur est passé ailleurs
        if self.cfg["persistent"]:
            held = self.get_focus()
            self.say(tr("Lancement de la session en arrière-plan…"))
            background(lambda: core.start_background(v["cwd"], args), started)
        else:
            self.add_tab(Pane(self, v["cwd"], args, title=v.get("name", "")))

    def stop_current(self):
        pane = self.shown_pane()
        s = next((s for s in self.live if pane and pane.attached and s.get("jobId") == pane.attached), None)
        if s:
            self.stop_session(s)
        else:
            self.say(tr("Ce panneau n'affiche pas une session d'arrière-plan."))

    def stop_session(self, s):
        """Arrête une session d'arrière-plan. Sa conversation est conservée."""
        name = self.name_of(s)
        if s.get("status") != "idle" and not self.confirm(
                tr("Arrêter cette session ?"),
                tr("« {name} » n'a pas fini. Sa conversation est conservée.", name=name), tr("Arrêter")):
            return

        def done(_, err):
            self.say(tr("Arrêt impossible : {err}", err=err) if err else
                     tr("« {name} » est arrêtée. Tu peux la reprendre depuis l'accueil.", name=name),
                     error=bool(err))
            self.refresh()
        background(lambda: core.run_claude(core.HOME, "stop", s["jobId"]), done)

    # ── Rafraîchissement ─────────────────────────────────────────────────────
    def refresh(self):
        if self.refreshing:
            return
        self.refreshing = True

        def work():
            live, links = core.live_sessions(), {}
            for s in live:
                path = core.transcript_path(s["sessionId"])
                links[s["sessionId"]] = prs.links(path)[:15] if path else []
            return live, {s["sessionId"]: core.session_info(s["sessionId"]) for s in live}, core.usage_summary(), links

        def done(res, err):
            self.refreshing = False
            if err:
                self.side_sig = None
                return self.side.state(tr("Sessions illisibles : {err}", err=err), tr("Réessayer"), self.refresh)
            before = {s["sessionId"] for s in self.live}
            self.live, self.infos, self.usage, self.links = res
            self.match_panes()
            self.refresh_panes()
            self.refresh_queue()
            self.refresh_prs()
            self.poll_prs()
            self.refresh_budget()
            self.save_open()
            if before != {s["sessionId"] for s in self.live}:
                self.fill_recent()
        background(work, done)

    def match_panes(self):
        """Relie chaque session vivante au panneau qui la contient, par ses processus parents ou son attachement."""
        by_pid = {p.pid: p for p in self.panes if p.pid and not p.attached}
        by_job = {p.attached: p for p in self.panes if p.attached and not p.exited}
        seen = set()
        for s in self.live:
            pid = s["pid"]
            while pid > 1 and pid not in by_pid:
                pid = system.parent_pid(pid)
            pane = by_job.get(s.get("jobId")) or by_pid.get(pid)
            s["pane"], s["state"] = None, s.get("status") or ""
            if not pane or pane in seen:
                continue
            seen.add(pane)
            s["pane"], pane.sid = pane, s["sessionId"]
            pane.title = s.get("name") or self.infos[s["sessionId"]].get("title") or pane.title
            old, pane.status = pane.status, s["state"]
            if old == "busy" and pane.status not in ("busy", "shell") and self.visible_pane() is not pane:
                pane.unread = True
                self.notify_user(pane.sid, pane.name(), theme.word(pane.status))
            s["state"] = pane.state()
        for p in self.panes:
            if p not in seen:
                p.status = ""
                if p.args is None:
                    p.sid = ""

    def notify_user(self, key, title, body):
        if system.MAC:
            return system.notify(title, body)
        n = Gio.Notification.new(title)
        n.set_body(body)
        self.get_application().send_notification(key, n)

    def usage_of(self, s):
        """Relevé de la status line. Dans un autre terminal, la part de contexte n'est plus tenue à jour."""
        u = self.usage["sessions"].get(s["sessionId"], {})
        return u if s["pane"] or s.get("jobId") else {k: v for k, v in u.items() if k != "context_pct"}

    def context_of(self, s):
        i, pct = self.infos.get(s["sessionId"], {}), self.usage_of(s).get("context_pct")
        ctx = percent(pct) if pct is not None else f"{i['context'] // 1000}k" if i.get("context") else ""
        return ctx and f"ctx {ctx}"

    def meta(self, s):
        """Détail d'une session : statut, modèle, contexte, effort."""
        i = self.infos.get(s["sessionId"], {})
        return " · ".join(filter(None, [theme.word(s["state"]), core.short_model(i.get("model")), self.context_of(s),
                                        i.get("effort")]))

    @staticmethod
    def where(s):
        """Dossier, après le statut s'il ne se déduit pas du titre du groupe."""
        word = theme.word(s["state"]) if s["state"] in ("unread", "shell") else ""
        return " · ".join(filter(None, [word, basename(s.get("cwd") or "")]))

    def cost_of(self, s):
        u = self.usage["sessions"].get(s["sessionId"], {})
        return usd(u["last"]) if u.get("last") else ""

    def over_limit(self, s):
        """Seuils dépassés, en toutes lettres."""
        over = core.over_limits(self.infos.get(s["sessionId"], {}), self.usage_of(s), self.cfg)
        return [text for key, text in (("budget", "Budget de session dépassé"), ("context", "Contexte presque plein"))
                if key in over]

    def pr_badge(self, s):
        """(état de CI le plus urgent des PR ouvertes, résumé des PR)."""
        found = [p for p in self.prs_of(s) if p["state"]]
        ci = {p["ci"] for p in found if prs.is_open(p)}
        lines = [f"PR {p['repo']} #{p['number']}{tr(' : ')}" + ", ".join(filter(None, [
            tr(theme.PR_STATES[p["state"]]).lower(), tr(theme.CI.get(p["ci"], ("", "", ""))[2]),
            f"{p['done']}/{p['total']} jobs" if p["live"] else "", *p["failing"][:3]]))
            for p in found if prs.is_open(p)]
        closed = len(found) - len(lines)
        return next((c for c in ("failed", "pending", "passed") if c in ci), ""), \
            "\n".join(lines + ([tr("{n} PR mergée(s) ou fermée(s)", n=closed)] if closed else []))

    def grouped(self):
        """{groupe: sessions}, dans l'ordre de la liste : la plus pressée d'abord."""
        groups = {g: [] for g, _ in theme.GROUPS}
        for s in self.live:
            groups[theme.group(s["state"])].append(s)
        for g in groups.values():
            g.sort(key=lambda s: (s["state"] != "waiting", s.get("statusUpdatedAt") or 0))  # même ordre que la file
        return groups

    def refresh_side(self):
        if self.usage is None:  # premier relevé en cours
            return
        shown = {g: [(s, self.name_of(s), self.meta(s), self.where(s), self.context_of(s),
                      short_age((s.get("statusUpdatedAt") or 0) / 1000), self.over_limit(s), self.pr_badge(s), self.cost_of(s))
                     for s in ss] for g, ss in self.grouped().items() if ss}
        held = [s["pane"] for s in self.live]
        others = [(p, p.name(), p.state()) for p in self.panes if p not in held]  # shells, sessions qui démarrent ou terminées
        sig = repr([{g: [(s["sessionId"], s["state"], id(s["pane"]), *x) for s, *x in v] for g, v in shown.items()},
                    [(id(p), p.sid, *x) for p, *x in others]])
        if sig == self.side_sig:
            return
        self.side_sig = sig
        rows = []
        for g, items in shown.items():
            rows.append(row(label(f"{tr(g)} ({len(items)})"), "head"))
            for s, name, meta, where, ctx, age, over, badge, cost in items:
                signs = [icon("dialog-warning-symbolic", "danger")] if over else []
                signs += [icon(*theme.CI[badge[0]][:2])] if badge[0] else []
                top = spread(label(name), *signs, self.age(age, s["pane"]), spacing=6)
                place = "" if s["pane"] else tr("Arrière-plan") if s.get("jobId") else tr("Autre terminal")
                r = row(box(False, 8, Emblem(s["state"])), sid=s["sessionId"], pane=s["pane"],
                        action=lambda s=s: self.open_session(s))
                low = spread(label(where, "dim"), label(ctx, "dim"), label(cost, "dim"))
                r.get_child().pack_start(box(True, 2, top, low), True, True, 0)
                if s.get("jobId") and s.get("kind") != "interactive":
                    r.get_child().pack_start(button("", lambda s=s: self.stop_session(s), "flat", tip=tr("Arrêter cette session"),
                                                    icon_name="media-playback-stop-symbolic"), False, False, 0)
                r.set_tooltip_text("\n".join(filter(None, [name, meta, tilde(s.get("cwd") or ""), place,
                                                           *map(tr, over), badge[1]])))
                rows.append(r)
        for title, want in (("DÉMARRAGE", lambda p: p.args is not None and not p.exited), ("SHELLS", lambda p: p.args is None),
                            ("TERMINÉES", lambda p: p.args is not None and p.exited)):
            found = [(p, name, state) for p, name, state in others if want(p)]
            if found:
                rows.append(row(label(f"{tr(title)} ({len(found)})"), "head"))
            for p, name, state in found:
                sign = Emblem(state) if state else icon("utilities-terminal-symbolic", "mfg")
                r = row(box(False, 8, sign), sid=p.sid or f"pane-{id(p)}", pane=p, action=lambda p=p: self.focus(p))
                r.get_child().pack_start(label(name), True, True, 0)
                r.get_child().pack_start(self.age("", p), False, False, 0)
                r.set_tooltip_text(name)
                rows.append(r)
        self.side.refill(rows)
        self.select_side()
        self.side.empty(tr("Aucune session en cours."), tr("Nouvelle session"), self.new_session)

    def age(self, text, pane):
        """Âge d'une ligne. Le bouton Fermer le recouvre au survol : sa place n'est pas prise au titre."""
        o, lb = Gtk.Overlay(valign=Gtk.Align.CENTER), label(text, "dim")
        lb.set_size_request(20, -1)
        lb.set_xalign(1)
        o.add(lb)
        if pane:
            b = self.close_button(pane)
            b.set_halign(Gtk.Align.FILL)
            o.add_overlay(b)
        return o

    def close_button(self, pane):
        keeps = pane.attached and not pane.exited
        return button("", lambda: self.close_pane(pane), "flat", "close", icon_name="window-close-symbolic",
                      tip=tr("Fermer ce panneau, la session continue") if keeps else tr("Fermer"))

    def refresh_panes(self):
        """À appeler quand un terminal s'ouvre, se renomme ou change d'état."""
        self.refresh_side()
        self.refresh_bar()

    def select_side(self):
        """La ligne choisie est toujours celle du terminal affiché, ou aucune sur les autres pages."""
        self.side_pane = self.shown_pane()
        r = next((r for r in self.side.get_children() if self.side_pane and getattr(r, "pane", None) is self.side_pane), None)
        if r:
            self.side.select_row(r)
        else:
            self.side.unselect_all()

    def refresh_bar(self):
        """Titre de la fenêtre, et état du panneau courant dans la barre du bas."""
        pane, state = self.shown_pane(), ""
        if pane is not self.side_pane:
            self.select_side()
        if pane:
            s = next((s for s in self.live if s.get("pane") is pane), None)
            title, state = pane.name(), pane.state()
            text = " · ".join(filter(None, [tilde(self.pane_cwd(pane)), self.meta(s) if s else "", self.cost_of(s) if s else ""]))
        else:
            title = next(tr(t) for n, t in PAGES if n == self.stack.get_visible_child_name())
            text = tr("{n} session(s) en cours", n=len(self.live))
        if (title, state, text) == self.bar_sig:
            return
        self.bar_sig = title, state, text
        self.heading.set_text(title)
        self.set_title(f"{title} – Debussy")
        self.bar_text.set_text(text)
        for c in self.bar_sign.get_children():
            c.destroy()
        if state:
            self.bar_sign.add(status_icon(state))
        self.bar_sign.show_all()

    def refresh_budget(self):
        u, head = self.usage, []
        if self.to_handle() and not self.side_box.get_visible():
            head.append(tr("{n} à traiter", n=len(self.to_handle())))

        def card(key, text, pct, note):
            big, bar, sub = self.cards[key]
            big.set_text(text)
            bar.set_value(min(pct, 100))
            set_class(bar, level(pct), "warn", "danger")
            sub.set_text(note)
        for k, short in (("five_hour", "5 h"), ("seven_day", "7 j")):
            w = u["limits"].get(k)
            if not w:
                card(k, "—", 0, tr("Connue après un message envoyé ici."))
                continue
            pct = float(w.get("used_percentage") or 0)
            card(k, percent(pct), pct, tr("Réinitialisée dans {time}.\nRelevé {age}.",
                                        time=duration(w["resets_at"] - time.time()), age=ago(u["limits_at"])))
            head.append(tr(short) + tr(" : ") + percent(pct))
        day, week, budget = u["today"], u["week"], self.cfg["daily_budget_usd"]
        for k, v, limit, note in (("today", day, budget, tr("Aucun budget défini.")),
                                  ("week", week, budget * 7, tr("Moyenne {cost} par jour.", cost=usd(week / 7)))):
            pct = 100 * v / limit if limit else 0
            card(k, usd(v), pct, tr("{p} % de {cost}.", p=f"{pct:.0f}", cost=usd(limit)) if limit else note)
        self.days.show(list(u["days"].items()), budget)
        head.append(usd(day))
        self.head.set_text("   ".join(head))
        self.head.set_tooltip_text(tr("Limites du forfait et coût estimé du jour"))
        if budget and day >= budget:
            self.alert("day" + time.strftime("%F"), tr("Budget du jour dépassé"),
                       tr("{cost} sur {limit}", cost=usd(day), limit=usd(budget)))
        for s in self.live:
            over = self.over_limit(s)
            for text, tip in (("Budget de session dépassé", ""), ("Contexte presque plein", "Tu peux lancer /compact.")):
                key = f"{s['sessionId']} {text}"
                if text in over:
                    self.alert(key, tr(text), " ".join(filter(None, [f"{self.name_of(s)}.", tr(tip)])))
                else:
                    self.alerted.discard(key)  # repasse sous le seuil : l'alerte pourra repartir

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

    # ── Clavier ──────────────────────────────────────────────────────────────
    def on_key(self, _, ev):
        if ev.state & LINE_MASK and self.on_line(ev):
            return True
        if ev.state & Gdk.ModifierType.MOD1_MASK:
            return False
        key = (Gdk.keyval_name(Gdk.keyval_to_lower(ev.keyval)) or "").lower()
        key = {"equal": "plus", "kp_add": "plus", "kp_subtract": "minus", "prior": "page_up", "next": "page_down"}.get(key, key)
        ctrl, shift = ev.state & Gdk.ModifierType.CONTROL_MASK, ev.state & Gdk.ModifierType.SHIFT_MASK
        if system.MAC and ev.state & LINE_MASK:  # Cmd vaut Ctrl+Maj
            if isinstance(self.get_focus(), (Gtk.Entry, Gtk.TextView)) and key in "acvxz":
                return False
            ctrl = shift = True
            key = {"comma": "s", "q": "quit"}.get(key, key)
            if key == "quit":
                self.close()
        if key in ("plus", "minus"):
            shift = False  # selon le clavier, + demande Maj
        act = self.keymap.get("+".join([*(["ctrl"] if ctrl else []), *(["shift"] if shift else []), key]))
        if act:
            act()
        return bool(act) or bool(system.MAC and ev.state & LINE_MASK)  # le terminal écrirait la lettre

    def on_line(self, ev):
        """Alt (ou Cmd) + 1 à 9 : ligne de ce rang dans la liste. Lu par la position : en AZERTY, un chiffre demande Maj."""
        n = DIGITS.index(ev.hardware_keycode) if ev.hardware_keycode in DIGITS else -1
        extra = ev.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.SHIFT_MASK)
        rows = [r for r in self.side.get_children() if r.action]
        if extra or not 0 <= n < min(9, len(rows)):
            return False
        rows[n].action()
        return True

    def palette(self):
        ranked = [s for g in self.grouped().values() for s in g]
        items = dialogs.session_items(ranked, self.name_of, self.open_session)
        items += [(tr(t), "", "", k, f) for t, k, f in self.commands if f != self.palette]
        items += [(t["title"], tr("Préréglage"), "", "", lambda t=t: self.launch_template(t))
                  for t in self.cfg["templates"]]
        items += [(basename(w["path"]), f"Worktree · {w['branch'] or tr('HEAD détachée')}", "", "",
                   lambda p=w["path"]: self.new_session(p)) for ws in self.wt_known.values() for w in ws if not w["main"]]
        items += dialogs.past_items(self.past(), self.resume)
        def look(text):
            self.show_page("home")
            self.filter.set_text(text)
            self.filter.grab_focus_without_selecting()
        dialogs.Palette(self, items, look).run_choice()

    def next_session(self):
        """La première de la file dans cette fenêtre, sinon la prochaine session prête."""
        here, queue = self.shown_pane(), [s["pane"] for s in self.to_handle() if s["pane"] in self.panes]
        for state in ("waiting", "unread", "idle"):
            found = [p for p in (queue if state != "idle" else self.panes) if p.state() == state]
            i = found.index(here) if here in found else -1
            found = [p for p in found[i + 1:] + found[:i + 1] if p is not here]  # après la courante, puis au début
            if found:
                return self.focus(found[0])
        self.say(tr("Aucune autre session à traiter dans cette fenêtre."))

    def apply_theme(self, name):
        """Le thème GTK du bureau dessine le reste : il passe en clair ou en sombre avec celui de Debussy."""
        light, gtk = theme.is_light(name), Gtk.Settings.get_default()
        gtk.set_property("gtk-application-prefer-dark-theme", not light)
        gtk.set_property("gtk-theme-name", self.gtk_theme.removesuffix("-dark") if light else self.gtk_theme)
        self.css.load_from_data(theme.apply(name).encode())

    def set_palette(self, name):
        self.set_cfg("palette", name)
        self.apply_theme(name)
        self.queue_draw()  # les emblèmes sont dessinés sans CSS
        for p in self.panes:
            p.set_palette(name)

    def zoom(self, step):
        self.set_cfg("font_scale", round(min(3, max(0.5, self.cfg["font_scale"] + step)), 1))
        for p in self.panes:
            p.term.set_font_scale(self.cfg["font_scale"])

    def on_close(self, *_):
        stops = [p for p in self.panes if p.would_stop()]
        return bool(stops) and not self.confirm(
            tr("Quitter Debussy ?"),
            tr("Sessions Claude qui s'arrêtent : {n}. L'accueil proposera de les rouvrir.", n=len(stops)),
            tr("Quitter"))


def main():
    system.prepare()
    if os.environ.get("CLAUDECODE"):  # lancé depuis une session Claude : ne pas transmettre son identité aux nouvelles
        for k in [k for k in os.environ if k.startswith(("CLAUDE_CODE_", "CLAUDE_PID", "CLAUDE_EFFORT")) or k == "CLAUDECODE"]:
            del os.environ[k]
    if not shutil.which(SHELL):
        lang.use(core.load_config()["language"])
        sys.exit(tr("debussy : shell introuvable ({shell})", shell=SHELL))
    GLib.set_prgname(APP_ID)
    Gtk.Window.set_default_icon_name(APP_ID)
    app = Gtk.Application(application_id=APP_ID)

    def activate(a):
        if a.get_active_window():
            return a.get_active_window().present()
        if system.MAC:  # ailleurs, les boutons de fenêtre sont ceux du bureau
            Gtk.Settings.get_default().set_property("gtk-decoration-layout", "close,minimize,maximize:")
        a.win = Window(a)
        if system.MAC:  # « Quitter » dans la barre de menus et le Dock
            leave = Gio.SimpleAction.new("quit", None)
            leave.connect("activate", lambda *_: a.win.close())
            a.add_action(leave)
        a.win.present()
        system.clean()
    app.connect("activate", activate)
    return app.run([])


if __name__ == "__main__":
    sys.exit(main())
