"""Page Extensions : plugins et serveurs MCP de l'utilisateur."""
from gi.repository import Gtk

import dialogs
import plugins
from terminal import Pane
from widgets import List, add_classes, background, box, button, icon, label, row, scrolled, spread

SIGNS = {"ok": ("object-select-symbolic", "ok"), "login": ("dialog-password-symbolic", "warn"),
         "failed": ("dialog-error-symbolic", "danger"), "other": ("radio-symbolic", "mfg")}


def thousands(n):
    return f"{n:,}".replace(",", " ")


class Extensions(Gtk.Box):
    def __init__(self, win):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12, border_width=24)
        self.win, self.found, self.costs, self.loaded, self.checking, self.again = win, [], {}, False, False, False
        self.filter = Gtk.SearchEntry(placeholder_text="Filtrer")
        self.filter.connect("search-changed", lambda *_: (self.mcp.invalidate_filter(), self.plug.invalidate_filter()))
        self.mcp, self.plug = List(selection_mode=Gtk.SelectionMode.NONE), List(selection_mode=Gtk.SelectionMode.NONE)
        for li in (self.mcp, self.plug):
            li.set_filter_func(lambda r: self.filter.get_text().strip().lower() in r.text)
        self.mcp_title, self.plug_title = label("Serveurs MCP", "h1"), label("Plugins", "h1")
        self.cost = button("Coût", self.load_costs, tip="Calculer les tokens que chaque plugin ajoute à une session")
        self.up = button("Mettre à jour", self.update, tip="Mettre à jour tous tes plugins")
        self.tabs = Gtk.Stack()
        for name, text, head, li in (
                ("mcp", "Serveurs MCP", spread(self.mcp_title, button("Ajouter…", self.add_server, tip="Ajouter un serveur MCP")),
                 self.mcp),
                ("plugins", "Plugins", spread(self.plug_title, self.cost, self.up,
                                              button("Installer…", self.install, tip="Ouvrir le gestionnaire de plugins")),
                 self.plug)):
            page = box(True, 12, head)
            page.pack_start(scrolled(li), True, True, 0)
            self.tabs.add_titled(page, name, text)
        top = box(False, 12, Gtk.StackSwitcher(stack=self.tabs, valign=Gtk.Align.CENTER))
        top.pack_start(self.filter, True, True, 0)
        top.pack_start(button("Actualiser", self.reload), False, False, 0)
        self.pack_start(top, False, False, 0)
        self.pack_start(self.tabs, True, True, 0)
        self.pack_start(label("Un changement vaut pour les prochaines sessions. Dans une session ouverte, lance /reload-plugins.",
                              "dim", wrap=True), False, False, 0)
        add_classes(self, "page")

    def open(self):
        """La vérification lance les serveurs locaux : seulement à la première ouverture, puis à la demande."""
        if not self.loaded:
            self.loaded = True
            self.reload()

    def reload(self):
        self.load_plugins()
        self.load_servers()

    # ── Serveurs MCP ─────────────────────────────────────────────────────────
    def load_servers(self):
        if self.checking:
            self.again = True
            return
        self.checking = True
        self.mcp_title.set_text("Serveurs MCP : vérification…")
        if not self.mcp.get_children():
            self.mcp.state("Claude contacte chaque serveur, environ 10 secondes…")

        def done(found, err):
            self.checking = False
            if self.again:
                self.again = False
                return self.load_servers()
            self.mcp_title.set_text("Serveurs MCP")
            if err:
                return self.mcp.state(f"Serveurs illisibles : {err}", "Réessayer", self.load_servers)
            ok = sum(s["state"] == "ok" for s in found)
            self.mcp_title.set_text(f"Serveurs MCP : {ok} connecté(s) sur {len(found)}")
            self.mcp.fill(self.server_row(s) for s in found)
            self.mcp.empty("Aucun serveur MCP." if not found else "Aucun serveur ne correspond.")
        background(plugins.list_servers, done)

    def server_row(self, s):
        name, colour = SIGNS[s["state"]]
        words = " : ".join(filter(None, [s["word"], s["reason"]]))
        line = box(False, 12, icon(name, colour))
        line.pack_start(box(True, 2, label(s["name"]), label(" · ".join(filter(None, [words, s["source"], s["where"]])), "dim")),
                        True, True, 0)
        if s["state"] == "login":
            line.pack_start(button("Connecter", lambda: self.login(s)), False, False, 0)
        if s["manual"]:
            line.pack_start(button("Supprimer", lambda: self.remove(s)), False, False, 0)
        line.set_tooltip_text(s["reason"] or None)
        return row(line, "plain", text=f"{s['name']} {s['source']}".lower())

    def login(self, s):
        """Dans un terminal : Claude y affiche l'adresse si le navigateur ne s'ouvre pas."""
        self.win.add_tab(Pane(self.win, self.win.cwd(), ["mcp", "login", s["id"]], title=f"Connexion à {s['name']}"))

    def add_server(self):
        v = dialogs.ask(self.win, "Ajouter un serveur MCP", ["Nom", "Adresse https ou commande"], "Ajouter")
        if not v:
            return
        try:
            args = plugins.server_args(*v.values())
        except ValueError as e:
            return self.win.say(f"Serveur non ajouté : {e}.", error=True)
        self.run(lambda: plugins.change(*args), f"« {v['Nom'].strip()} » est ajouté.", self.load_servers)

    def remove(self, s):
        if self.win.confirm("Supprimer ce serveur MCP ?", f"« {s['name']} » et ses réglages sont retirés de Claude Code. "
                            "Pour le retrouver, il faudra l'ajouter de nouveau.", "Supprimer"):
            self.run(lambda: plugins.change("mcp", "remove", "--", s["id"]), f"« {s['name']} » est supprimé.", self.load_servers)

    def run(self, work, text, after):
        def done(_, err):
            self.win.say(f"Commande refusée : {err}" if err else text, error=bool(err))
            after()
        background(work, done)

    # ── Plugins ──────────────────────────────────────────────────────────────
    def load_plugins(self):
        if not self.found:
            self.plug.state("Lecture des plugins…")

        def done(found, err):
            if err:
                self.found = []
                return self.plug.state(f"Plugins illisibles : {err}", "Réessayer", self.load_plugins)
            self.found = found
            self.show_plugins()
        background(plugins.list_plugins, done)

    def show_plugins(self):
        on = [p for p in self.found if p["enabled"]]
        total = sum(self.costs.get(p["id"]) or 0 for p in on)
        self.plug_title.set_text(f"Plugins : {len(on)} actif(s) sur {len(self.found)}"
                                 + (f", {thousands(total)} tokens par session" if total else ""))
        self.plug.fill(self.plugin_row(p) for p in sorted(self.found, key=lambda p: -(self.costs.get(p["id"]) or 0)))
        self.plug.empty("Aucun plugin." if not self.found else "Aucun plugin ne correspond.")

    def plugin_row(self, p):
        n = self.costs.get(p["id"])
        line = box(False, 12)
        line.pack_start(box(True, 2, label(p["name"]), label(p["note"], "dim")), True, True, 0)
        if n:
            line.pack_start(label(f"{thousands(n)} tokens", "dim"), False, False, 0)
        sw = Gtk.Switch(active=p["enabled"], sensitive=not p["fixed"], valign=Gtk.Align.CENTER)
        sw.get_accessible().set_name(f"Activer {p['name']}")
        sw.connect("notify::active", lambda w, _: self.toggle(p, w))
        line.pack_start(sw, False, False, 0)
        line.set_tooltip_text(p["note"])
        return row(line, "plain", text=f"{p['name']} {p['id']}".lower())

    def toggle(self, p, sw):
        on = sw.get_active()
        sw.set_sensitive(False)

        def done(_, err):
            self.win.say(f"« {p['name']} » n'a pas changé : {err}" if err else
                         f"« {p['name']} » est {'activé' if on else 'désactivé'} pour les prochaines sessions.", error=bool(err))
            self.load_plugins()
            if p["servers"] and not err:
                self.load_servers()
        background(lambda: plugins.enable(p["id"], on), done)

    def mine(self):
        return [p["id"] for p in self.found if not p["fixed"] and not p["builtin"]]

    def update(self):
        ids = self.mine()
        self.up.set_sensitive(False)
        self.win.say(f"Mise à jour de {len(ids)} plugin(s)…")

        def done(res, err):
            self.up.set_sensitive(True)
            new, failed = res or ([], [str(err)])
            text = f"{len(new)} plugin(s) mis à jour : {', '.join(new)}." if new else "Aucune nouvelle version."
            if failed:
                text = "\n".join([*([text] if new else []), "Échec de mise à jour.", *failed])
            self.win.say(text, error=bool(failed))
            if new:
                self.costs = {}
                self.reload()
        background(lambda: plugins.update(ids), done)

    def load_costs(self):
        self.cost.set_sensitive(False)
        self.win.say("Calcul du coût de chaque plugin…")

        def done(res, err):
            self.cost.set_sensitive(True)
            if err or not any(res.values()):
                return self.win.say(f"Coût indisponible. {err or ''}".strip(), error=True)
            self.costs = res
            self.show_plugins()
        ids = [p["id"] for p in self.found if p["enabled"] and not p["builtin"]]
        background(lambda: plugins.costs(ids), done)

    def install(self):
        """Le gestionnaire de Claude montre la source d'un plugin et demande confirmation."""
        self.win.add_tab(Pane(self.win, self.win.cwd(), ["/plugin"], title="Installer un plugin"))
