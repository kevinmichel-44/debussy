"""Icônes dessinées de Debussy, sur une grille de 24. Pastille colorée pour les pages, simple trait dans la barre de titre."""
import math

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_foreign("cairo")
from gi.repository import Gtk  # noqa: E402

import theme  # noqa: E402
from widgets import rgba  # noqa: E402

# « M x y », « L x y », « C x1 y1 x2 y2 x y », « Z » : comme en SVG. « O x y rayon » : cercle. « R x y l h rayon » : rectangle
# arrondi. « D x y rayon » : point plein.
SHAPES = {
    "queue": "M 3.5 13 L 8 13 L 9.8 16 L 14.2 16 L 16 13 L 20.5 13 "
             "M 6.6 5 L 17.4 5 L 20.5 13 L 20.5 17 C 20.5 18.4 19.6 19 18.5 19 L 5.5 19 C 4.4 19 3.5 18.4 3.5 17 L 3.5 13 Z",
    "home": "M 3.5 11.5 L 12 4 L 20.5 11.5 M 5.8 9.8 L 5.8 19.5 L 18.2 19.5 L 18.2 9.8 M 9.8 19.5 L 9.8 14 L 14.2 14 L 14.2 19.5",
    "worktrees": "O 7 5.5 2.3 O 7 18.5 2.3 O 17 8.5 2.3 M 7 7.8 L 7 16.2 M 17 10.8 C 17 14.5 7 12 7 16.2",
    "extensions": "R 4 4 6.6 6.6 1.6 R 4 13.4 6.6 6.6 1.6 R 13.4 13.4 6.6 6.6 1.6 M 16.7 3.8 L 16.7 10.8 M 13.2 7.3 L 20.2 7.3",
    "settings": "M 4 7 L 12.6 7 M 17.4 7 L 20 7 O 15 7 2.4 M 4 17 L 6.6 17 M 11.4 17 L 20 17 O 9 17 2.4",
    "help": "M 8.3 9 C 8.3 3.8 15.7 3.8 15.7 9 C 15.7 12 12 11.8 12 14.8 D 12 18.8 1.3",
    "sidebar": "R 3.5 5 17 14 2.6 M 9.5 5 L 9.5 19",
    "plus": "M 12 5 L 12 19 M 5 12 L 19 12",
    "terminal": "R 3.5 5 17 14 2.6 M 7.5 9.5 L 10.3 12 L 7.5 14.5 M 12.8 14.7 L 16.5 14.7",
    "search": "O 10.7 10.7 6 M 15.2 15.2 L 20 20",
}
HUES = {"queue": "warn", "home": "blue", "worktrees": "ok", "extensions": "violet", "settings": "mfg", "help": "mfg"}


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    for i, (cx, cy) in enumerate(((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))):
        c.arc(cx, cy, r, (i - 1) * math.pi / 2, i * math.pi / 2)
    c.close_path()


def trace(c, shape):
    words = shape.split()
    sizes = {"M": 2, "L": 2, "C": 6, "Z": 0, "O": 3, "R": 5, "D": 3}
    i = 0
    while i < len(words):
        op, n = words[i], sizes[words[i]]
        v = [float(x) for x in words[i + 1:i + 1 + n]]
        i += 1 + n
        if op == "M":
            c.move_to(*v)
        elif op == "L":
            c.line_to(*v)
        elif op == "C":
            c.curve_to(*v)
        elif op == "Z":
            c.close_path()
        elif op == "R":
            rounded(c, *v)
        else:
            c.new_sub_path()
            c.arc(*v, 0, 2 * math.pi)
            if op == "D":
                c.fill_preserve()
                c.new_path()


def paint(c, name, size, tile):
    def use(colour):
        c.set_source_rgb(*list(rgba(colour))[:3])
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if tile:
        back = theme.T[HUES[name]]
        light = cairo.LinearGradient(0, 0, 0, size)
        for at, colour in ((0, theme.mix(back, "#ffffff", 0.18)), (1, theme.mix(back, "#000000", 0.08))):
            light.add_color_stop_rgb(at, *list(rgba(colour))[:3])
        rounded(c, 0, 0, size, size, size * 0.27)
        c.set_source(light)
        c.fill()
        use(theme.T["ink"])
        c.translate(size * 0.15, size * 0.15)
        c.scale(size * 0.7 / 24, size * 0.7 / 24)
        c.set_line_width(2.5)
    else:
        use(theme.T["fg"])
        c.scale(size / 24, size / 24)
        c.set_line_width(1.8)
    trace(c, SHAPES[name])
    c.stroke()


class Glyph(Gtk.DrawingArea):
    """Suit le thème : les couleurs sont lues à chaque dessin."""

    def __init__(self, name, tile=True):
        size = 22 if tile else 18
        super().__init__(valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        self.set_size_request(size, size)
        self.connect("draw", lambda _, c: paint(c, name, size, tile))


def tool(name, tip, cb):
    """Bouton de la barre de titre."""
    b = Gtk.Button(valign=Gtk.Align.CENTER, tooltip_text=tip)
    b.add(Glyph(name, tile=False))
    b.connect("clicked", lambda *_: cb())
    b.get_style_context().add_class("flat")
    b.get_accessible().set_name(tip)
    return b
