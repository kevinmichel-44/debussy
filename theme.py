"""Couleurs, signes de statut et CSS. Jeu sombre du Padam Mobility Design System (docker-images/shared/design/tokens-app.css)."""

T = {
    "bg": "#0b0f2a", "subtle": "#080b22", "card": "#12173a", "muted": "#171d44", "soft": "#17265a",
    "fg": "#eceef7", "mfg": "#a4aac8", "white": "#ffffff", "ink": "#1d1a3f",
    "border": "#252b52",  # séparateurs décoratifs seulement
    "primary": "#156ffb",  # fonds et onglet courant, jamais du texte
    "select": "#0c5bd8",  # fond d'un texte sélectionné
    "ring": "#40c5ee", "link": "#90e5ff", "ok": "#3cd37c", "warn": "#fcbc06", "danger": "#ff8fa9",
}
SURFACES = ("bg", "subtle", "card", "muted", "soft")
ANSI_COLORS = ["#171d44", "#ff8fa9", "#3cd37c", "#fcbc06", "#5b9bff", "#c4a5ff", "#40c5ee", "#d5d9ec",
           "#7d86b5", "#ffb3c4", "#7ee5a8", "#ffde77", "#8fbcff", "#dcc8ff", "#90e5ff", "#ffffff"]

# état : (icône symbolique, couleur, mot). La forme et le mot suffisent sans la couleur.
STATUS = {
    "waiting": ("dialog-question-symbolic", "warn", "Attend ta réponse"),
    "unread": ("media-playback-stop-symbolic", "link", "À lire"),
    "busy": ("media-playback-start-symbolic", "ring", "Travaille"),
    "shell": ("media-playback-start-symbolic", "ring", "Commande en cours"),
    "idle": ("radio-symbolic", "ok", "Prête"),
    "ended": ("list-remove-symbolic", "mfg", "Terminée"),
}
CI = {
    "passed": ("object-select-symbolic", "ok", "CI réussie"),
    "failed": ("dialog-error-symbolic", "danger", "CI échouée"),
    "pending": ("content-loading-symbolic", "ring", "CI en cours"),
}
PR_STATES = {"open": "Ouverte", "draft": "Brouillon", "merged": "Mergée", "closed": "Fermée"}
GROUPS = (("À TRAITER", ("waiting", "unread")), ("EN COURS", ("busy", "shell")), ("PRÊTES", ("idle",)))


def status(name):
    """Un statut inconnu de cette version est montré tel quel."""
    return STATUS.get(name) or ("radio-symbolic", "mfg", name or "Statut inconnu")


def group(name):
    return next((g for g, names in GROUPS if name in names), "PRÊTES")


def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


CSS = """
window, dialog, .dialog-vbox, .page { background: %(bg)s; color: %(fg)s; }
* { outline: 2px solid transparent; outline-offset: -2px; }
*:focus { outline-color: %(ring)s; }
selection, entry selection { background: %(select)s; color: %(white)s; }
decoration, window.csd, dialog.csd, .csd .dialog-vbox { border-radius: 10px; }
.csd .status { border-radius: 0 0 10px 10px; }
.maximized decoration, .fullscreen decoration, .tiled decoration, window.maximized, window.fullscreen, window.tiled,
.maximized .status, .fullscreen .status, .tiled .status { border-radius: 0; }
headerbar { background: %(subtle)s; color: %(fg)s; border: none; border-bottom: 1px solid %(border)s;
  border-radius: 10px 10px 0 0; box-shadow: none; padding: 0 8px; min-height: 38px; }
.maximized headerbar, .fullscreen headerbar, .tiled headerbar { border-radius: 0; }
headerbar .title { font-weight: 600; }
headerbar:backdrop .title { color: %(mfg)s; }
/* Boutons de fenêtre ronds, à gauche. Le signe apparaît au survol. */
headerbar button.titlebutton { background: none; border: none; box-shadow: none; color: transparent;
  min-width: 14px; min-height: 14px; padding: 5px 3px; margin: 0; }
headerbar button.titlebutton image { border-radius: 50%%; padding: 0; min-width: 14px; min-height: 14px;
  -gtk-icon-transform: scale(0.7); }
headerbar button.titlebutton.close image { background: %(danger)s; }
headerbar button.titlebutton.minimize image { background: %(warn)s; }
headerbar button.titlebutton.maximize image { background: %(ok)s; }
headerbar button.titlebutton:backdrop:not(:hover) image { background: %(border)s; }
headerbar button.titlebutton:hover, headerbar button.titlebutton:focus { color: %(ink)s; }
.pages { padding: 8px; }
.pages button { background: transparent; border: none; color: %(fg)s; padding: 4px 8px; font-weight: 400; }
.pages button:hover { background: %(muted)s; }
.pages button:checked { background: %(soft)s; }
.pages button image { color: %(ring)s; }
.side { background: %(subtle)s; }
list, row { background: transparent; color: %(fg)s; }
row { border-radius: 6px; margin: 1px 8px; padding: 6px 8px; }
row.head { margin-top: 8px; padding-bottom: 2px; }
row:hover { background: %(muted)s; }
row.head:hover, row.plain:hover { background: transparent; }
row:selected { background: %(soft)s; color: %(fg)s; }
.dim { color: %(mfg)s; font-size: 0.88em; }
.head label { color: %(mfg)s; font-size: 0.82em; font-weight: 700; }
.h1 { font-family: Epilogue, sans-serif; font-size: 1.4em; font-weight: 700; }
.big { font-family: Epilogue, sans-serif; font-size: 1.7em; font-weight: 700; }
.card { background: %(card)s; border: 1px solid %(border)s; border-radius: 10px; padding: 12px 16px; }
.key { background: %(muted)s; border: 1px solid %(border)s; border-radius: 4px; padding: 1px 6px; font-size: 0.85em; }
.ring { color: %(ring)s; } .ok { color: %(ok)s; } .warn { color: %(warn)s; }
.link { color: %(link)s; } .danger { color: %(danger)s; } .mfg { color: %(mfg)s; }
button { background: %(muted)s; color: %(fg)s; border: 1px solid %(border)s; border-radius: 6px;
  box-shadow: none; text-shadow: none; -gtk-icon-shadow: none; padding: 4px 12px; min-height: 20px;
  transition: background 120ms; }
button:hover { background: %(soft)s; }
button:disabled { color: %(mfg)s; background: transparent; }
button.primary { background: %(fg)s; color: %(ink)s; }
button.primary:hover { background: %(white)s; }
button.primary:disabled { background: transparent; color: %(mfg)s; }
button.flat { background: transparent; border-color: transparent; padding: 2px 6px; }
button.search { color: %(mfg)s; border-color: %(mfg)s; background: %(card)s; }
entry, spinbutton, textview, textview text { background: %(card)s; color: %(fg)s; }
entry, spinbutton { border: 1px solid %(mfg)s; border-radius: 6px; box-shadow: none; }
entry:focus, spinbutton:focus { border-color: %(ring)s; }
entry.error { border-color: %(danger)s; }
spinbutton button { border: none; border-radius: 0; }
check { background: %(card)s; border: 1px solid %(mfg)s; box-shadow: none; color: %(white)s; }
check:checked { background: %(select)s; border-color: %(link)s; }
notebook, notebook stack { background: %(bg)s; }
notebook header { background: %(subtle)s; border-color: %(border)s; padding: 0; }
notebook header tabs { margin: 0; }
notebook tab { background: transparent; color: %(mfg)s; padding: 2px 8px; margin: 0; min-height: 0; border: none;
  border-right: 1px solid %(border)s; border-radius: 0; }
notebook tab:hover { background: %(muted)s; }
notebook tab:checked { background: %(bg)s; color: %(fg)s; box-shadow: inset 0 2px %(primary)s; }
notebook tab button { opacity: 0; padding: 0 4px; }
notebook tab:hover button, notebook tab button:focus { opacity: 1; }
paned > separator { background: %(border)s; background-image: none; min-width: 1px; min-height: 1px; padding: 0; margin: 0; }
.term { background: %(bg)s; }
.split .term { opacity: 0.6; } .split .term.active { opacity: 1; }
scrollbar, scrollbar trough { background: transparent; border: none; }
scrollbar slider { background: alpha(%(mfg)s, 0.5); border: 3px solid transparent; border-radius: 8px;
  background-clip: padding-box;
  min-width: 5px; min-height: 32px; }
scrollbar slider:hover { background: %(mfg)s; }
.status { background: %(subtle)s; border-top: 1px solid %(border)s; padding: 4px 12px; }
levelbar trough { background: %(muted)s; border: none; border-radius: 3px; padding: 0; }
levelbar block { border: none; border-radius: 3px; min-height: 6px; }
levelbar block.filled { background: %(primary)s; } levelbar block.empty { background: transparent; }
levelbar.warn block.filled { background: %(warn)s; } levelbar.danger block.filled { background: %(danger)s; }
.badge { background: %(warn)s; color: %(ink)s; border-radius: 8px; padding: 0 6px; font-weight: 700; }
.toast { background: %(card)s; border-top: 2px solid %(ok)s; padding: 8px 16px; }
.toast.error { border-color: %(danger)s; }
menu { background: %(card)s; color: %(fg)s; }
""" % T
