"""Dialogues : lancement, réglages, palette de commandes, raccourcis."""
import os

from gi.repository import Gdk, Gtk

import core
import lang
import system
import theme
from lang import tr
from widgets import List, add_classes, basename, box, button, label, row, scrolled, spread, status_icon, tilde

MODELS = ["Par défaut", "opus", "sonnet", "haiku", "fable"]
EFFORTS = ["Par défaut", "low", "medium", "high", "xhigh", "max"]
# (clé de config, titre, aide, pas)
NUMBERS = [
    ("daily_budget_usd", "Alerte par jour ($)", "0 = pas d'alerte", 5),
    ("session_budget_usd", "Alerte par session ($)", "0 = pas d'alerte", 5),
    ("context_pct", "Alerte de contexte (%)", "Sessions lancées depuis Debussy. 0 = pas d'alerte", 5),
    ("context_tokens", "Alerte de contexte (tokens)", "Autres sessions, dont la fenêtre est inconnue. 0 = pas d'alerte", 10_000),
]


def dialog(win, title, verb=None, width=520, look="primary"):
    d = Gtk.Dialog(title=title, transient_for=win, modal=True)
    d.add_button(tr("Annuler") if verb else tr("Fermer"), Gtk.ResponseType.CANCEL)
    if verb:
        add_classes(d.add_button(verb, Gtk.ResponseType.OK), look)
        d.set_default_response(Gtk.ResponseType.OK)
    d.set_default_size(width, -1)
    d.get_content_area().set_border_width(12)
    return d


def confirm(win, title, body, verb):
    """Question avant une action qui supprime ou arrête quelque chose."""
    d = Gtk.MessageDialog(transient_for=win, modal=True, text=title, secondary_text=body)
    d.add_buttons(tr("Annuler"), Gtk.ResponseType.CANCEL, verb, Gtk.ResponseType.OK)
    add_classes(d.get_widget_for_response(Gtk.ResponseType.OK), "destroy")
    d.set_default_response(Gtk.ResponseType.CANCEL)
    ok = d.run() == Gtk.ResponseType.OK
    d.destroy()
    return ok


def confirm_list(win, title, intro, lines, verb):
    """Même question, avec une liste, parfois longue, qui défile."""
    d = dialog(win, title, verb, width=640, look="destroy")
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
    c, values = Gtk.ComboBoxText(), list(values)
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


def ask(win, title, fields, verb, preview=None):
    """Demande une valeur par champ. Rend {champ: valeur} ou None."""
    d = dialog(win, title, verb)
    entries = {f: Gtk.Entry(activates_default=True) for f in fields}
    area = d.get_content_area()
    area.set_spacing(8)
    area.add(grid(entries.items()))
    values = {}

    def update(*_):
        values.update({f: e.get_text() for f, e in entries.items()})
        d.set_response_sensitive(Gtk.ResponseType.OK, all(v.strip() for v in values.values()))
        if preview:
            shown.set_text(preview(values))
    if preview:
        shown = label("", wrap=True, lines=8)
        area.add(label(tr("Message envoyé"), "dim"))
        area.add(shown)
    for e in entries.values():
        e.connect("changed", update)
    update()
    d.show_all()
    ok = d.run() == Gtk.ResponseType.OK
    d.destroy()
    return values if ok else None


class Launch:
    """Dialogue de lancement. run() rend {cwd, model, effort, name, worktree, prompt} ou None."""

    def __init__(self, win, cwd, template=None):
        self.win = win
        self.d = dialog(win, tr("Nouvelle session Claude"), tr("Lancer"), width=600)
        self.reuse_cb = None
        self.story = Gtk.Entry(placeholder_text=tr("facultatif : sc-123 ou URL Shortcut"), activates_default=True)
        self.story.connect("changed", lambda *_: self.apply_story())
        self.auto = {}  # valeurs écrites par le champ Story, remplacées tant que l'utilisateur ne les change pas
        self.reuse = box(False, 8)
        self.reuse_text, self.reuse_go = label("", "warn", wrap=True), button("", lambda: self.reuse_cb())
        self.reuse.pack_start(self.reuse_text, True, True, 0)
        self.reuse.pack_start(self.reuse_go, False, False, 0)
        self.reuse.show_all()
        self.reuse.set_no_show_all(True)
        self.reuse.hide()
        self.saved = Gtk.ComboBoxText()
        self.saved.connect("changed", lambda *_: self.apply(self.chosen()))
        self.forget = button(tr("Supprimer"), self.delete, "delete", tip=tr("Supprimer ce préréglage"))
        self.folder = Gtk.FileChooserButton(title=tr("Dossier"), action=Gtk.FileChooserAction.SELECT_FOLDER)
        self.folder.set_filename(cwd)
        self.cwd = cwd
        self.folder.connect("file-set", lambda *_: self.set_cwd(self.folder.get_filename()))
        self.model, self.effort = combo(map(tr, MODELS)), combo(map(tr, EFFORTS))
        self.name = Gtk.Entry(placeholder_text=tr("facultatif"), activates_default=True)
        self.worktree = Gtk.Entry(placeholder_text=tr("facultatif : crée un worktree isolé"), activates_default=True)
        self.worktree.connect("changed", lambda *_: self.check())
        self.prompt = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, accepts_tab=False, left_margin=8, right_margin=8,
                                   top_margin=8, bottom_margin=8)
        area = scrolled(self.prompt)
        area.set_min_content_height(80)
        self.error = label("", "danger", wrap=True)
        body = self.d.get_content_area()
        body.set_spacing(8)
        preset = spread(self.saved, self.forget)
        first = grid([(tr("Préréglage"), preset), (tr("Story"), self.story), (tr("Dossier"), self.folder),
                      (tr("Premier message"), area)])
        self.preset_row = [first.get_child_at(0, 0), preset]
        body.add(first)
        body.add(label(tr("Un champ {nom} dans le message est demandé au lancement."), "dim", wrap=True))
        self.more = Gtk.Expander()
        self.more.add(grid([(tr("Modèle Claude"), self.model), (tr("Effort"), self.effort), (tr("Nom"), self.name),
                            (tr("Worktree"), self.worktree)]))
        for w in (self.model, self.effort, self.name, self.worktree):
            w.connect("changed", lambda *_: self.sum_up())
        self.sum_up()
        body.add(self.more)
        body.add(self.reuse)
        body.add(self.error)
        keep = button(tr("Enregistrer comme préréglage…"), self.save)
        self.d.get_action_area().pack_start(keep, False, False, 0)
        self.d.get_action_area().set_child_secondary(keep, True)  # à gauche, loin de « Lancer »
        self.fill_saved(template)

    def sum_up(self):
        """Les options choisies se lisent sans ouvrir la partie repliée : une story en remplit deux."""
        v = self.values()
        tree = v["worktree"] and f"worktree {v['worktree']}"
        self.more.set_label(tr("Options") + tr(" : ") + (" · ".join(filter(None, [v["model"], v["effort"], v["name"], tree]))
                                                         or tr("par défaut")))

    # Story
    def fill_auto(self, field, value):
        buf = field.get_buffer() if isinstance(field, Gtk.TextView) else field
        old = buf.get_text(*buf.get_bounds(), False) if isinstance(field, Gtk.TextView) else buf.get_text()
        if old == self.auto.get(field, ""):
            self.auto[field] = value
            buf.set_text(value)

    def apply_story(self):
        text = self.story.get_text()
        n = core.story_number(text)
        if n and not core.in_repo(self.cwd) and core.in_repo(self.win.cfg["story_repo"] or "/"):
            self.set_cwd(self.win.cfg["story_repo"])  # la story ne nomme pas son dépôt : le dernier utilisé
        self.fill_auto(self.worktree, f"sc-{n}" if n else "")
        self.fill_auto(self.name, f"sc-{n}" if n else "")
        self.fill_auto(self.prompt, core.story_prompt(text) if n else "")
        self.check()

    def offer_reuse(self):
        """Signale le travail déjà commencé sur la story : une session vivante, sinon un worktree du dépôt."""
        n = core.story_number(self.story.get_text())
        live = next((s for s in self.win.live if core.names_story(n, self.win.name_of(s), s.get("cwd"))), None) if n else None
        trees = core.list_worktrees(self.cwd) if n and not live and core.in_repo(self.cwd) else []
        tree = next((w for w in trees if core.names_story(n, w["branch"], basename(w["path"]))
                     and not w["missing"] and w["path"] != self.cwd), None)
        if live:
            self.reuse_text.set_text(tr("La session « {name} » travaille déjà sur sc-{number}.", name=self.win.name_of(live),
                                       number=n))
            self.reuse_go.set_label(tr("Ouvrir la session"))
            self.reuse_cb = lambda: self.leave(live)
        elif tree:
            self.reuse_text.set_text(tr("Un worktree existe déjà pour sc-{number} : {path}", number=n, path=tilde(tree["path"])))
            self.reuse_go.set_label(tr("Travailler dedans"))
            self.reuse_cb = lambda: self.use_tree(tree["path"])
        self.reuse.set_visible(bool(live or tree))

    def leave(self, session):
        self.d.response(Gtk.ResponseType.CANCEL)
        self.win.open_session(session)

    def use_tree(self, path):
        self.worktree.set_text("")
        self.set_cwd(path)

    # Préréglages
    def fill_saved(self, current=None):
        self.saved.remove_all()
        self.saved.append_text(tr("Aucun"))
        titles = [t["title"] for t in self.win.cfg["templates"]]
        for t in titles:
            self.saved.append_text(t)
        self.saved.set_active(titles.index(current) + 1 if current in titles else 0)
        for w in self.preset_row:
            w.set_no_show_all(not titles)
            w.set_visible(bool(titles))
            if titles:
                w.show_all()

    def chosen(self):
        n = self.saved.get_active()
        return self.win.cfg["templates"][n - 1] if n > 0 else None

    def apply(self, t):
        self.forget.set_sensitive(bool(t))
        if not t:
            return
        if t.get("cwd"):
            self.set_cwd(t["cwd"])
        self.model.set_active(MODELS.index(t["model"]) if t.get("model") in MODELS else 0)
        self.effort.set_active(EFFORTS.index(t["effort"]) if t.get("effort") in EFFORTS else 0)
        self.name.set_text(t.get("name", ""))
        self.worktree.set_text(t.get("worktree", ""))
        self.prompt.get_buffer().set_text(t.get("prompt", ""))

    def save(self):
        cur = self.chosen()
        field = tr("Nom du préréglage")
        got = ask(self.d, tr("Enregistrer comme préréglage"), [field], tr("Enregistrer"))
        if got:
            title = got[field].strip()
            if any(t["title"] == title for t in self.win.cfg["templates"]) and (not cur or cur["title"] != title) and not confirm(
                    self.d, tr("Remplacer ce préréglage ?"), tr("« {name} » existe déjà.", name=title), tr("Remplacer")):
                return
            self.win.set_cfg("templates", core.save_template(self.win.cfg["templates"], title, self.values()))
            self.fill_saved(title)

    def delete(self):
        t = self.chosen()
        if t and confirm(self.d, tr("Supprimer ce préréglage ?"),
                         tr("« {name} » disparaît de la liste.", name=t["title"]), tr("Supprimer")):
            self.win.set_cfg("templates", [x for x in self.win.cfg["templates"] if x is not t])
            self.fill_saved()

    # Valeurs
    def set_cwd(self, path):
        self.cwd = path or core.HOME
        if os.path.isdir(self.cwd):
            self.folder.set_filename(self.cwd)
        self.check()

    def problem(self):
        if self.story.get_text().strip() and not core.story_number(self.story.get_text()):
            return tr("Ce n'est pas une story. Écris sc-123, 123 ou l'URL Shortcut.")
        if not os.path.isdir(self.cwd):
            return tr("Le dossier {path} n'existe plus. Choisis-en un autre.", path=tilde(self.cwd))
        if self.worktree.get_text().strip() and not core.in_repo(self.cwd):
            return tr("Un worktree demande un dossier qui est dans un dépôt git.")
        return ""

    def check(self):
        text = self.problem()
        self.error.set_text(text)
        self.offer_reuse()
        self.d.set_response_sensitive(Gtk.ResponseType.OK, not text)

    def values(self):
        def pick(c):
            return c.get_active_text() if c.get_active() > 0 else ""
        buf = self.prompt.get_buffer()
        return {"cwd": self.cwd, "model": pick(self.model), "effort": pick(self.effort), "name": self.name.get_text().strip(),
                "worktree": self.worktree.get_text().strip(), "prompt": buf.get_text(*buf.get_bounds(), False).strip()}

    def run(self):
        self.check()
        self.d.show_all()
        self.story.grab_focus()
        ok = self.d.run() == Gtk.ResponseType.OK
        out = self.values() if ok else None
        story = self.story.get_text().strip()
        self.d.destroy()
        if out and story and core.in_repo(self.cwd):
            self.win.set_cfg("story_repo", core.main_repo(self.cwd))
        return out


def settings(win):
    """Réglages, enregistrés à chaque changement. Rend True si la langue a changé."""
    d = dialog(win, tr("Réglages"))
    alerts, look = [], []
    for key, text, tip, step in NUMBERS:
        s = Gtk.SpinButton.new_with_range(0, 1_000_000, step)
        s.set_value(win.cfg[key])
        s.set_tooltip_text(tr(tip))
        # La molette ne change un nombre que s'il a le focus.
        s.connect("scroll-event", lambda w, _: not w.has_focus())
        s.connect("value-changed", lambda w, k=key: win.set_cfg(k, w.get_value()))
        alerts.append((tr(text), s))
    codes = list(lang.NAMES)
    speak = combo(map(tr, lang.NAMES.values()), tr(lang.NAMES.get(win.cfg["language"], lang.NAMES[""])))
    speak.connect("changed", lambda *_: d.response(Gtk.ResponseType.APPLY))
    look.append((tr("Langue"), speak))
    names = list(theme.PALETTES)
    colors, sample = combo(names, theme.known(win.cfg["palette"])), Gtk.Label()

    def show_palette():
        bg, fg, _, ansi = theme.palette(colors.get_active_text())
        spans = "".join(f'<span foreground="{c}">██</span>' for c in ansi[1:7] + ansi[9:15])
        sample.set_markup(f'<span font_family="monospace" background="{bg}" foreground="{fg}">  Aa 123  {spans}  </span>')
    show_palette()
    colors.connect("changed", lambda w: (win.set_palette(w.get_active_text()), show_palette()))
    look += [(tr("Thème"), colors), (tr("Aperçu"), sample)]
    github = Gtk.CheckButton(label=tr("Lire l'état des PR avec gh (lecture seule)"))
    github.set_active(win.cfg["github"])
    github.connect("toggled", lambda w: win.set_cfg("github", w.get_active()))
    keep = Gtk.CheckButton(label=tr("Garder les nouvelles sessions actives quand la fenêtre se ferme"))
    keep.set_tooltip_text(tr("Utilise le service d'arrière-plan de Claude Code (claude --bg), encore expérimental."))
    keep.set_active(win.cfg["persistent"])
    keep.connect("toggled", lambda w: win.set_cfg("persistent", w.get_active()))
    roots = Gtk.TextView(accepts_tab=False, left_margin=8, top_margin=8, bottom_margin=8)
    buf = roots.get_buffer()
    buf.set_text("\n".join(win.cfg["roots"]))
    note = label("", "dim", wrap=True)

    def show_roots():
        lines = [x.strip() for x in buf.get_text(*buf.get_bounds(), False).split("\n") if x.strip()]
        missing = [x for x in lines if not os.path.isdir(os.path.expanduser(x))]
        note.set_text(tr("Introuvable : ") + ", ".join(missing) if missing else
                      tr("Un dossier par ligne, exploré sur deux niveaux."))
        return lines
    show_roots()
    buf.connect("changed", lambda *_: win.set_cfg("roots", show_roots()))
    area = d.get_content_area()
    folders = label(tr("Dossiers des dépôts git"), "dim")
    folders.set_mnemonic_widget(roots)
    cost = label(tr("Le coût est une estimation, relevée pour les sessions lancées depuis Debussy."), "dim", wrap=True)
    parts = [(tr("Apparence"), [grid(look)]), (tr("Alertes"), [grid(alerts), cost]),
             (tr("Sessions"), [github, keep, folders, roots, note])]
    area.add(box(True, 20, *(box(True, 6, label(title, "h2"), *inside) for title, inside in parts)))
    d.show_all()
    changed = d.run() == Gtk.ResponseType.APPLY
    for _, s in alerts:
        s.update()  # un nombre tapé puis Échap compte aussi
    code = codes[speak.get_active()]
    d.destroy()
    if changed:
        win.set_language(code)
    return changed


def keys_label(keys):
    if system.MAC and keys.startswith("ctrl+shift+") and keys != "ctrl+shift+h":  # Cmd+H masque l'application
        keys = keys.replace("ctrl+shift", "cmd")
    names = {"cmd": "Cmd", "ctrl": "Ctrl", "shift": tr("Maj"), "page_up": tr("PgPréc"), "page_down": tr("PgSuiv"),
             "plus": "+", "minus": "-"}
    return "+".join(names.get(k, k.upper()) for k in keys.split("+"))


def shortcuts(win, groups):
    """Fiche des raccourcis : un bloc par groupe, sur deux colonnes."""
    d = dialog(win, tr("Raccourcis"), width=840)
    more = {"Sessions": [(tr("Ligne 1 à 9 de la liste"), tr("{key}+1 à 9", key="Cmd" if system.MAC else "Alt"))],
            "Terminal": [(tr("Ouvrir un lien"), tr("{key}+clic", key="Cmd" if system.MAC else "Ctrl"))]}
    columns = [box(True, 20), box(True, 20)]
    for n, (title, commands) in enumerate(groups.items()):
        g = Gtk.Grid(row_spacing=6, column_spacing=24)
        for i, (text, keys) in enumerate([(tr(c[0]), keys_label(c[1])) for c in commands if c[1]] + more.get(title, [])):
            text = label(text)
            text.set_hexpand(True)
            g.attach(text, 0, i, 1, 1)
            g.attach(add_classes(Gtk.Label(label=keys, halign=Gtk.Align.END), "key"), 1, i, 1, 1)
        columns[n % 2].add(box(True, 8, label(tr(title), "h2"), g))
    both = Gtk.Box(spacing=40, homogeneous=True, border_width=8)
    for c in columns:
        both.pack_start(c, True, True, 0)
    d.get_content_area().add(both)
    d.show_all()
    d.run()
    d.destroy()


class Palette(Gtk.Dialog):
    """Un champ pour tout trouver : commandes, sessions, worktrees. Entrée lance, Échap ferme."""

    LIMIT = 40

    def __init__(self, win, items, look):
        """items : [(texte, détail, icône de statut ou "", raccourci, action)], par ordre de priorité.
        look(texte) : cherche dans les conversations."""
        super().__init__(title=tr("Rechercher ou lancer"), transient_for=win, modal=True)
        self.items, self.look, self.chosen = items, look, None
        self.set_default_size(640, 460)
        self.set_titlebar(Gtk.Box(no_show_all=True))  # sans barre de titre, avec les coins ronds et l'ombre
        self.entry = Gtk.SearchEntry(placeholder_text=tr("Commande, session ou worktree"))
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
        ask = tr("Chercher « {text} » dans les conversations", text=typed)
        last = [(ask, "", "", "", lambda: self.look(typed))] if len(typed) >= 3 else []
        for text, detail, state, keys, action in self.matches()[:self.LIMIT] + last:
            left = spread(label(text), label(detail, "dim"))
            if state:
                left = box(False, 8, status_icon(state), left)
                left.set_child_packing(left.get_children()[1], True, True, 0, Gtk.PackType.START)
            extra = [add_classes(Gtk.Label(label=keys_label(keys)), "key")] if keys else []
            rows.append(row(spread(left, *extra), pick=True, run=action))
        self.list.fill(rows)
        self.list.empty(tr("Aucun résultat"))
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
    return [(name(s), theme.word(s["state"]), s["state"], "", lambda s=s: open_session(s)) for s in sessions]


def past_items(recent, resume):
    return [(i["title"], tr("Reprendre · {path}", path=tilde(i["cwd"])), "", "", lambda i=i: resume(i)) for i in recent]
