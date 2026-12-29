"""Dialogues : lancement, réglages, palette de commandes, raccourcis."""
import os

from gi.repository import Gdk, Gtk

import core
import theme
from widgets import List, add_classes, box, label, row, scrolled, spread, status_icon, tilde

MODELS = ["Par défaut", "opus", "sonnet", "haiku", "fable"]
EFFORTS = ["Par défaut", "low", "medium", "high", "xhigh", "max"]
# (clé de config, titre, aide, pas)
NUMBERS = [
    ("daily_budget_usd", "Alerte par jour ($)", "0 = pas d'alerte", 5),
    ("session_budget_usd", "Alerte par session ($)", "0 = pas d'alerte", 5),
    ("context_pct", "Alerte de contexte (%)", "Sessions lancées depuis cc-home. 0 = pas d'alerte", 5),
    ("context_tokens", "Alerte de contexte (tokens)", "Autres sessions, dont la fenêtre est inconnue. 0 = pas d'alerte", 10_000),
]


def dialog(win, title, verb=None, width=520):
    d = Gtk.Dialog(title=title, transient_for=win, modal=True)
    d.add_button("Annuler" if verb else "Fermer", Gtk.ResponseType.CANCEL)
    if verb:
        add_classes(d.add_button(verb, Gtk.ResponseType.OK), "primary")
        d.set_default_response(Gtk.ResponseType.OK)
    d.set_default_size(width, -1)
    d.get_content_area().set_border_width(12)
    return d


def confirm(win, title, body, verb):
    d = Gtk.MessageDialog(transient_for=win, modal=True, text=title, secondary_text=body)
    d.add_buttons("Annuler", Gtk.ResponseType.CANCEL, verb, Gtk.ResponseType.OK)
    d.set_default_response(Gtk.ResponseType.CANCEL)
    ok = d.run() == Gtk.ResponseType.OK
    d.destroy()
    return ok


def confirm_list(win, title, intro, lines, verb):
    """Confirmation dont la liste, parfois longue, défile."""
    d = dialog(win, title, verb, width=640)
    d.set_default_response(Gtk.ResponseType.CANCEL)
    area = d.get_content_area()
    area.set_spacing(12)
    area.pack_start(label(title, "h1", wrap=True), False, False, 0)
    area.pack_start(label(intro, wrap=True), False, False, 0)
    text = label("\n".join(lines), "dim", wrap=True)
    text.set_selectable(True)
    text.set_can_focus(False)
    s = scrolled(text)
    s.set_propagate_natural_height(True)
    s.set_max_content_height(360)
    area.pack_start(s, True, True, 0)
    d.show_all()
    ok = d.run() == Gtk.ResponseType.OK
    d.destroy()
    return ok


def combo(values, current=""):
    c = Gtk.ComboBoxText()
    for v in values:
        c.append_text(v)
    c.set_active(values.index(current) if current in values else 0)
    return c


def grid(rows):
    g = Gtk.Grid(row_spacing=8, column_spacing=12, border_width=8)
    for i, (text, w) in enumerate(rows):
        w.set_hexpand(True)
        lb = label(text, "dim")
        lb.set_mnemonic_widget(w)
        g.attach(lb, 0, i, 1, 1)
        g.attach(w, 1, i, 1, 1)
    return g


class Launch:
    """Dialogue de lancement. run() rend {cwd, model, effort, name, worktree} ou None."""

    def __init__(self, win, cwd):
        self.win = win
        self.d = dialog(win, "Nouvelle session Claude", "Lancer")
        self.folder = Gtk.FileChooserButton(title="Dossier", action=Gtk.FileChooserAction.SELECT_FOLDER)
        self.folder.set_filename(cwd)
        self.model, self.effort = combo(MODELS), combo(EFFORTS)
        self.name = Gtk.Entry(placeholder_text="facultatif", activates_default=True)
        self.worktree = Gtk.Entry(placeholder_text="facultatif : crée un worktree isolé", activates_default=True)
        self.body = self.d.get_content_area()
        self.body.add(grid((("Dossier", self.folder), ("Modèle", self.model), ("Effort", self.effort),
                            ("Nom", self.name), ("Worktree", self.worktree))))

    def values(self):
        def pick(c):
            return c.get_active_text() if c.get_active() > 0 else ""
        return {"cwd": self.folder.get_filename() or core.HOME, "model": pick(self.model), "effort": pick(self.effort),
                "name": self.name.get_text().strip(), "worktree": self.worktree.get_text().strip()}

    def run(self):
        self.d.show_all()
        ok = self.d.run() == Gtk.ResponseType.OK
        out = self.values() if ok else None
        self.d.destroy()
        return out


def settings(win):
    """Réglages, enregistrés à chaque changement."""
    d = dialog(win, "Réglages")
    rows = []
    for key, text, tip, step in NUMBERS:
        s = Gtk.SpinButton.new_with_range(0, 1_000_000, step)
        s.set_value(win.cfg[key])
        s.set_tooltip_text(tip)
        # La molette ne change un nombre que s'il a le focus.
        s.connect("scroll-event", lambda w, _: not w.has_focus())
        s.connect("value-changed", lambda w, k=key: win.set_cfg(k, w.get_value()))
        rows.append((text, s))
    github = Gtk.CheckButton(label="Lire l'état des PR avec gh (lecture seule)")
    github.set_active(win.cfg["github"])
    github.connect("toggled", lambda w: win.set_cfg("github", w.get_active()))
    roots = Gtk.TextView(accepts_tab=False, left_margin=8, top_margin=8, bottom_margin=8)
    buf = roots.get_buffer()
    buf.set_text("\n".join(win.cfg["roots"]))
    note = label("", "dim", wrap=True)

    def save_roots(*_):
        lines = [x.strip() for x in buf.get_text(*buf.get_bounds(), False).split("\n") if x.strip()]
        missing = [x for x in lines if not os.path.isdir(os.path.expanduser(x))]
        note.set_text("Introuvable : " + ", ".join(missing) if missing else "Un dossier par ligne, exploré sur deux niveaux.")
        win.set_cfg("roots", lines)
    save_roots()
    buf.connect("changed", save_roots)
    area = d.get_content_area()
    area.add(box(True, 8, grid(rows), github, label("Dossiers des dépôts git"), roots, note,
                 label("Le coût est une estimation, relevée pour les sessions lancées depuis cc-home.", "dim", wrap=True)))
    d.show_all()
    d.run()
    for _, s in rows:
        s.update()  # un nombre tapé puis Échap compte aussi
    d.destroy()


def keys_label(keys):
    names = {"ctrl": "Ctrl", "shift": "Maj", "page_up": "PgPréc", "page_down": "PgSuiv", "plus": "+", "minus": "-"}
    return "+".join(names.get(k, k.upper()) for k in keys.split("+"))


def shortcuts(win, commands):
    d = dialog(win, "Raccourcis", width=460)
    g = Gtk.Grid(row_spacing=6, column_spacing=24, border_width=8)
    items = [(c[0], keys_label(c[1])) for c in commands if c[1]] + [("Ouvrir un lien", "Ctrl+clic")]
    for i, (text, keys) in enumerate(items):
        g.attach(label(text), 0, i, 1, 1)
        g.attach(add_classes(Gtk.Label(label=keys, halign=Gtk.Align.START), "key"), 1, i, 1, 1)
    d.get_content_area().add(g)
    d.show_all()
    d.run()
    d.destroy()


class Palette(Gtk.Dialog):
    """Un champ pour tout trouver : commandes, sessions, worktrees. Entrée lance, Échap ferme."""

    LIMIT = 40

    def __init__(self, win, items, look):
        """items : [(texte, détail, icône de statut ou "", raccourci, action)], par ordre de priorité.
        look(texte) : cherche dans les conversations."""
        super().__init__(title="Rechercher ou lancer", transient_for=win, modal=True)
        self.items, self.look, self.chosen = items, look, None
        self.set_default_size(640, 460)
        self.entry = Gtk.SearchEntry(placeholder_text="Commande, session ou worktree")
        self.list = List()
        self.list.connect("row-activated", lambda _, r: self.pick(r))
        self.entry.connect("changed", lambda *_: self.refill())
        self.entry.connect("activate", lambda *_: self.pick(self.list.get_selected_row()))
        self.entry.connect("stop-search", lambda *_: self.response(Gtk.ResponseType.CANCEL))
        self.entry.connect("key-press-event", self.on_key)
        area = self.get_content_area()
        area.set_border_width(12)
        area.set_spacing(8)
        area.pack_start(self.entry, False, False, 0)
        area.pack_start(scrolled(self.list), True, True, 0)
        self.refill()
        self.show_all()

    def matches(self):
        words = core.fold(self.entry.get_text()).split()
        return [i for i in self.items if all(w in core.fold(f"{i[0]} {i[1]}") for w in words)]

    def refill(self):
        rows, typed = [], self.entry.get_text().strip()
        last = [(f"Chercher « {typed} » dans les conversations", "", "", "", lambda: self.look(typed))] if len(typed) >= 3 else []
        for text, detail, state, keys, action in self.matches()[:self.LIMIT] + last:
            left = spread(label(text), label(detail, "dim"))
            if state:
                left = box(False, 8, status_icon(state), left)
                left.set_child_packing(left.get_children()[1], True, True, 0, Gtk.PackType.START)
            extra = [add_classes(Gtk.Label(label=keys_label(keys)), "key")] if keys else []
            rows.append(row(spread(left, *extra), pick=True, run=action))
        self.list.fill(rows)
        self.list.empty("Aucun résultat")
        self.list.select_row(self.list.get_row_at_index(0))

    def on_key(self, _, ev):
        step = {Gdk.KEY_Down: 1, Gdk.KEY_Up: -1}.get(ev.keyval)
        if not step:
            return False
        cur = self.list.get_selected_row()
        nxt = self.list.get_row_at_index(max(0, (cur.get_index() if cur else -1) + step))
        if nxt:
            self.list.select_row(nxt)
            nxt.grab_focus()  # fait défiler la liste
            self.entry.grab_focus_without_selecting()
        return True

    def pick(self, r):
        if r:
            self.chosen = r.run
            self.response(Gtk.ResponseType.OK)

    def run_choice(self):
        self.run()
        chosen = self.chosen
        self.destroy()
        if chosen:
            chosen()


def session_items(sessions, name, open_session):
    return [(name(s), theme.status(s["state"])[2], s["state"], "", lambda s=s: open_session(s)) for s in sessions]


def past_items(recent, resume):
    return [(i["title"], "Reprendre · " + tilde(i["cwd"]), "", "", lambda i=i: resume(i)) for i in recent]
