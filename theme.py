"""Couleurs, signes de statut et CSS."""
import sys

from lang import tr

DEFAULT = "Debussy"
T = {}  # couleurs en cours, remplies par apply()
SURFACES = ("bg", "subtle", "card", "muted", "soft")
# Thèmes : (fond, texte, curseur, les 16 couleurs ANSI). colors() en tire les couleurs du reste de la fenêtre.
# Écarts avec les originaux, illisibles sur leur fond : le bleu d'iTerm, le gris de Solarized, le jaune et le blanc de GitHub,
# le curseur et les blancs de Catppuccin Latte.
PALETTES = {name: (bg, fg, cursor, ansi.split()) for name, bg, fg, cursor, ansi in (
    # Les couleurs du logo. L'ambre tient la place du bleu : il devient la couleur d'accent de la fenêtre.
    ("Debussy", "#241b17", "#f6e7ce", "#e18a2f",
     "#4a3a31 #dc6145 #a9b665 #f0c36c #e18a2f #d58a86 #8fb8a4 #ddc7a3 "
     "#7a6557 #ec7a5e #bfcb80 #f7d68f #f0a552 #e5a5a0 #abd0bd #fff4e2"),
    ("iTerm", "#000000", "#c7c7c7", "#c7c7c7",
     "#000000 #c91b00 #00c200 #c7c400 #6871ff #ca30c7 #00c5c7 #c7c7c7 "
     "#686868 #ff6e67 #5ffa68 #fffc67 #6871ff #ff77ff #60fdff #ffffff"),
    ("Catppuccin Mocha", "#1e1e2e", "#cdd6f4", "#f5e0dc",
     "#45475a #f38ba8 #a6e3a1 #f9e2af #89b4fa #f5c2e7 #94e2d5 #bac2de "
     "#585b70 #f38ba8 #a6e3a1 #f9e2af #89b4fa #f5c2e7 #94e2d5 #a6adc8"),
    ("Dracula", "#282a36", "#f8f8f2", "#f8f8f2",
     "#21222c #ff5555 #50fa7b #f1fa8c #bd93f9 #ff79c6 #8be9fd #f8f8f2 "
     "#6272a4 #ff6e6e #69ff94 #ffffa5 #d6acff #ff92df #a4ffff #ffffff"),
    ("Gruvbox", "#282828", "#ebdbb2", "#ebdbb2",
     "#282828 #cc241d #98971a #d79921 #458588 #b16286 #689d6a #a89984 "
     "#928374 #fb4934 #b8bb26 #fabd2f #83a598 #d3869b #8ec07c #ebdbb2"),
    ("Nord", "#2e3440", "#d8dee9", "#d8dee9",
     "#3b4252 #bf616a #a3be8c #ebcb8b #81a1c1 #b48ead #88c0d0 #e5e9f0 "
     "#4c566a #bf616a #a3be8c #ebcb8b #81a1c1 #b48ead #8fbcbb #eceff4"),
    ("One Dark", "#282c34", "#abb2bf", "#528bff",
     "#282c34 #e06c75 #98c379 #e5c07b #61afef #c678dd #56b6c2 #abb2bf "
     "#5c6370 #e06c75 #98c379 #e5c07b #61afef #c678dd #56b6c2 #ffffff"),
    ("Solarized", "#002b36", "#839496", "#93a1a1",
     "#073642 #dc322f #859900 #b58900 #268bd2 #d33682 #2aa198 #eee8d5 "
     "#586e75 #cb4b16 #586e75 #657b83 #839496 #6c71c4 #93a1a1 #fdf6e3"),
    ("Tokyo Night", "#1a1b26", "#c0caf5", "#c0caf5",
     "#15161e #f7768e #9ece6a #e0af68 #7aa2f7 #bb9af7 #7dcfff #a9b1d6 "
     "#414868 #f7768e #9ece6a #e0af68 #7aa2f7 #bb9af7 #7dcfff #c0caf5"),
    ("GitHub Light", "#ffffff", "#1f2328", "#0969da",
     "#24292f #cf222e #116329 #9a6700 #0969da #8250df #1b7c83 #6e7781 "
     "#57606a #a40e26 #1a7f37 #7d4e00 #218bff #a475f9 #3192aa #8c959f"),
    ("Catppuccin Latte", "#eff1f5", "#4c4f69", "#1e66f5",
     "#5c5f77 #d20f39 #40a02b #df8e1d #1e66f5 #ea76cb #179299 #8c8fa1 "
     "#6c6f85 #d20f39 #40a02b #df8e1d #1e66f5 #ea76cb #179299 #7c7f93"),
)}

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


def word(name):
    return tr(status(name)[2])


def group(name):
    return next((g for g, names in GROUPS if name in names), "PRÊTES")


def known(name):
    """Un nom inconnu, écrit à la main dans config.json ou retiré depuis, rend le thème par défaut."""
    name = "GitHub Light" if name == "GitHub clair" else name  # son nom dans la version 1.2.0
    return name if name in list(PALETTES) else DEFAULT


def palette(name):
    return PALETTES[known(name)]


def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def mix(a, b, part):
    """a, avec une part de b entre 0 et 1."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - part) + int(b[i:i + 2], 16) * part):02x}" for i in (1, 3, 5))


def shift(colour, toward, backs, ratio):
    """colour, poussée vers toward juste assez pour se lire sur chaque fond."""
    for step in range(21):
        c = mix(colour, toward, step / 20)
        if all(contrast(c, b) >= ratio for b in backs):
            return c
    return toward


def is_light(name):
    bg = palette(name)[0]
    return contrast(bg, "#000000") > contrast(bg, "#ffffff")


def colors(name):
    """Couleurs de la fenêtre, déduites de celles du terminal."""
    bg, fg, _, ansi = palette(name)
    white, black, accent = "#ffffff", "#000000", ansi[4]
    light = is_light(name)
    away = black if light else white  # là où pousser une couleur pour qu'elle se lise
    c = {"bg": bg, "subtle": mix(bg, black, 0.03 if light else 0.2), "card": mix(bg, fg, 0.05), "muted": mix(bg, fg, 0.1),
         "soft": mix(bg, accent, 0.16 if light else 0.22), "white": white, "strong": away,
         "ink": white if light else mix(bg, black, 0.5), "border": mix(bg, fg, 0.16),
         "primary": shift(accent, away, [bg], 3), "select": shift(accent, black, [white], 4.5)}
    backs = [c[s] for s in SURFACES]
    for token, colour in (("fg", fg), ("mfg", mix(fg, bg, 0.3)), ("ring", ansi[6]), ("link", ansi[14]), ("ok", ansi[2]),
                          ("warn", ansi[3]), ("danger", ansi[9])):
        c[token] = shift(colour, away, backs, 4.5)
    return c


def apply(name):
    """Change les couleurs en cours et rend le CSS qui va avec."""
    T.update(colors(name))
    return (CSS + MAC_CSS if sys.platform == "darwin" else CSS) % T


CSS = """
window, dialog, .dialog-vbox, .page { background: %(bg)s; color: %(fg)s; }
* { outline: 2px solid transparent; outline-offset: -2px; }
*:focus { outline-color: %(ring)s; }
selection, entry selection { background: %(select)s; color: %(white)s; }
/* Sans les boutons de fenêtre, qui gardent le thème du bureau. En tête : ces règles priment sur « button ». */
button:not(.titlebutton) { background: %(muted)s; color: %(fg)s; border: 1px solid %(border)s; border-radius: 6px;
  box-shadow: none; text-shadow: none; -gtk-icon-shadow: none; padding: 4px 12px; min-height: 20px;
  transition: background 120ms; }
button:not(.titlebutton):hover { background: %(soft)s; }
button:not(.titlebutton):disabled { color: %(mfg)s; background: transparent; }
decoration, window.csd, dialog.csd, .csd .dialog-vbox { border-radius: 10px; }
.csd .status { border-radius: 0 0 10px 10px; }
.maximized decoration, .fullscreen decoration, .tiled decoration, window.maximized, window.fullscreen, window.tiled,
.maximized .status, .fullscreen .status, .tiled .status { border-radius: 0; }
headerbar { background: %(subtle)s; color: %(fg)s; border: none; border-bottom: 1px solid %(border)s;
  border-radius: 10px 10px 0 0; box-shadow: none; padding: 0 8px; min-height: 38px; }
.maximized headerbar, .fullscreen headerbar, .tiled headerbar { border-radius: 0; }
headerbar .title { font-weight: 600; }
headerbar:backdrop .title { color: %(mfg)s; }
headerbar button.titlebutton { color: %(fg)s; -gtk-icon-shadow: none; }  /* lisible même si le bureau a un thème clair */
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
row button.close:not(.titlebutton) { opacity: 0; padding: 0 2px; margin: 0; min-width: 16px; min-height: 18px;
  background: %(muted)s; }
row:selected button.close:not(.titlebutton) { background: %(soft)s; }
row:hover button.close:not(.titlebutton), row button.close:not(.titlebutton):focus { opacity: 1; }
.dim { color: %(mfg)s; font-size: 0.88em; }
.head label { color: %(mfg)s; font-size: 0.82em; font-weight: 700; }
.h2 { font-weight: 700; }
.h1 { font-family: Epilogue, sans-serif; font-size: 1.4em; font-weight: 700; }
.big { font-family: Epilogue, sans-serif; font-size: 1.7em; font-weight: 700; }
.card { background: %(card)s; border: 1px solid %(border)s; border-radius: 10px; padding: 12px 16px; }
.key { background: %(muted)s; border: 1px solid %(border)s; border-radius: 4px; padding: 1px 6px; font-size: 0.85em; }
.ring { color: %(ring)s; } .ok { color: %(ok)s; } .warn { color: %(warn)s; }
.link { color: %(link)s; } .danger { color: %(danger)s; } .mfg { color: %(mfg)s; }
button.primary { background: %(fg)s; color: %(ink)s; }
button.primary:hover { background: %(strong)s; }
button.primary:disabled { background: transparent; color: %(mfg)s; }
button.destroy:not(.titlebutton) { background: %(danger)s; color: %(ink)s; border-color: %(danger)s; }
button.destroy:not(.titlebutton):hover { background: mix(%(danger)s, %(strong)s, 0.2); }
button.delete:not(.titlebutton):not(:disabled) { color: %(danger)s; }
button.flat { background: transparent; border-color: transparent; padding: 2px 6px; }
button.job { font-weight: 400; }
button.job:disabled { color: %(fg)s; }
button.search { color: %(mfg)s; border-color: %(mfg)s; background: %(card)s; }
entry, spinbutton, textview, textview text { background: %(card)s; color: %(fg)s; }
entry, spinbutton { border: 1px solid %(mfg)s; border-radius: 6px; box-shadow: none; }
entry:focus, spinbutton:focus { border-color: %(ring)s; }
entry.error { border-color: %(danger)s; }
spinbutton button:not(.titlebutton) { border: none; border-radius: 0; }
check { background: %(card)s; border: 1px solid %(mfg)s; box-shadow: none; color: %(white)s; }
check:checked { background: %(select)s; border-color: %(link)s; }
stackswitcher button { margin: 0; }
stackswitcher button:checked { background: %(soft)s; border-color: %(ring)s; }
switch { background: %(muted)s; border: 1px solid %(mfg)s; border-radius: 12px; color: transparent; box-shadow: none; }
switch:checked { background: %(select)s; border-color: %(link)s; }
switch slider { background: %(fg)s; border: none; border-radius: 50%%; box-shadow: none; min-width: 18px; min-height: 18px; }
switch:disabled { opacity: 0.5; }
switch image { color: transparent; }
notebook, notebook stack { background: %(bg)s; }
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
.toast { background: %(card)s; border: 1px solid %(ok)s; border-left-width: 4px; border-radius: 8px; padding: 8px 8px 8px 16px;
  margin: 12px; box-shadow: 0 2px 8px alpha(black, 0.35); }
.toast.error { border-color: %(danger)s; }
menu { background: %(card)s; color: %(fg)s; }
"""

MAC_CSS = """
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
"""

apply(DEFAULT)
