"""Icônes de Debussy : collection Lucide, au trait, sur une grille de 24. Licence dans icons/LICENSE-lucide.txt."""
import math

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_foreign("cairo")
from gi.repository import Gtk  # noqa: E402

import theme  # noqa: E402
from widgets import rgba  # noqa: E402

# « M x y », « L x y », « C x1 y1 x2 y2 x y », « Z » : comme en SVG, arcs convertis en courbes. « O x y rayon » : cercle.
# « R x y l h rayon » : rectangle arrondi.
SHAPES = {
    "queue": (  # inbox
        "M 22 12 L 16 12 L 14 15 L 10 15 L 8 12 L 2 12 M 5.45 5.11 L 2 12 L 2 18 C 2 19.1 2.9 20 4 20 L 20 20 C 21.1 20 "
        "22 19.1 22 18 L 22 12 L 18.55 5.11 C 18.21 4.43 17.52 4 16.76 4 L 7.24 4 C 6.48 4 5.79 4.43 5.45 5.11"),
    "home": (  # house
        "M 15 21 L 15 13 C 15 12.45 14.55 12 14 12 L 10 12 C 9.45 12 9 12.45 9 13 L 9 21 M 3 10 C 3 9.41 3.26 8.85 3.71 "
        "8.47 L 10.71 2.47 C 11.45 1.84 12.55 1.84 13.29 2.47 L 20.29 8.47 C 20.74 8.85 21 9.41 21 10 L 21 19 C 21 20.1 "
        "20.1 21 19 21 L 5 21 C 3.9 21 3 20.1 3 19 Z"),
    "worktrees": (  # git-branch
        "M 15 6 C 10.03 6 6 10.03 6 15 L 6 3 O 18 6 3 O 6 18 3"),
    "extensions": (  # puzzle
        "M 15.39 4.39 C 15.65 4.65 16.02 4.74 16.37 4.65 C 16.72 4.55 16.99 4.27 17.07 3.92 C 17.36 2.72 18.47 1.91 19.7 "
        "2.01 C 20.92 2.1 21.9 3.08 21.99 4.3 C 22.09 5.53 21.28 6.64 20.08 6.93 C 19.73 7.02 19.45 7.28 19.35 7.63 C "
        "19.26 7.98 19.35 8.36 19.61 8.61 L 21.29 10.29 C 21.75 10.75 22 11.36 22 12 C 22 12.64 21.75 13.25 21.29 13.71 L "
        "19.61 15.39 C 19.35 15.65 18.98 15.74 18.63 15.65 C 18.28 15.55 18.01 15.27 17.93 14.92 C 17.64 13.72 16.53 "
        "12.91 15.3 13.01 C 14.08 13.1 13.1 14.08 13.01 15.3 C 12.91 16.53 13.72 17.64 14.92 17.93 C 15.27 18.02 15.55 "
        "18.28 15.65 18.63 C 15.74 18.98 15.65 19.36 15.39 19.61 L 13.71 21.29 C 13.25 21.75 12.64 22 12 22 C 11.36 22 "
        "10.75 21.75 10.29 21.29 L 8.61 19.61 C 8.35 19.35 7.98 19.26 7.63 19.35 C 7.28 19.45 7.01 19.73 6.93 20.08 C "
        "6.64 21.28 5.53 22.09 4.3 21.99 C 3.08 21.9 2.1 20.92 2.01 19.7 C 1.91 18.47 2.72 17.36 3.92 17.07 C 4.27 16.98 "
        "4.55 16.72 4.65 16.37 C 4.74 16.02 4.65 15.64 4.39 15.39 L 2.71 13.71 C 2.25 13.25 2 12.64 2 12 C 2 11.36 2.25 "
        "10.75 2.71 10.29 L 4.39 8.61 C 4.65 8.35 5.02 8.26 5.37 8.35 C 5.72 8.45 5.99 8.73 6.07 9.08 C 6.36 10.28 7.47 "
        "11.09 8.7 10.99 C 9.92 10.9 10.9 9.92 10.99 8.7 C 11.09 7.47 10.28 6.36 9.08 6.07 C 8.73 5.98 8.45 5.72 8.35 "
        "5.37 C 8.26 5.02 8.35 4.64 8.61 4.39 L 10.29 2.71 C 10.75 2.25 11.36 2 12 2 C 12.64 2 13.25 2.25 13.71 2.71 Z"),
    "settings": (  # settings
        "M 9.67 4.14 C 9.79 2.93 10.79 2.02 12 2.02 C 13.21 2.02 14.22 2.93 14.33 4.14 C 14.4 4.9 14.83 5.58 15.49 5.96 C "
        "16.15 6.34 16.96 6.37 17.65 6.05 C 18.75 5.55 20.04 5.97 20.64 7.01 C 21.24 8.05 20.96 9.38 19.98 10.08 C 19.35 "
        "10.52 18.98 11.24 18.98 12 C 18.98 12.76 19.35 13.48 19.98 13.91 C 20.96 14.62 21.24 15.95 20.64 16.99 C 20.04 "
        "18.03 18.75 18.45 17.65 17.95 C 16.96 17.63 16.15 17.66 15.49 18.04 C 14.83 18.42 14.4 19.1 14.33 19.86 C 14.22 "
        "21.06 13.21 21.98 12 21.98 C 10.79 21.98 9.79 21.06 9.67 19.86 C 9.6 19.1 9.17 18.42 8.51 18.04 C 7.85 17.66 "
        "7.04 17.63 6.35 17.95 C 5.25 18.45 3.96 18.03 3.36 16.99 C 2.76 15.95 3.04 14.62 4.02 13.92 C 4.65 13.48 5.02 "
        "12.76 5.02 12 C 5.02 11.24 4.65 10.52 4.02 10.08 C 3.04 9.38 2.76 8.05 3.36 7.01 C 3.96 5.97 5.25 5.56 6.35 6.05 "
        "C 7.04 6.37 7.85 6.34 8.51 5.96 C 9.17 5.58 9.6 4.9 9.67 4.14 O 12 12 3"),
    "help": (  # circle-question-mark
        "O 12 12 10 M 9 9.5 C 9 8.12 10.34 7 12 7 C 13.66 7 15 8.12 15 9.5 C 15 11.5 13 11.5 12 13 M 12 17 L 12.01 17"),
    "sidebar": (  # panel-left
        "R 3 3 18 18 2 M 9 3 L 9 21"),
    "plus": (  # plus
        "M 5 12 L 19 12 M 12 5 L 12 19"),
    "terminal": (  # square-terminal
        "M 7 11 L 9 9 L 7 7 M 11 13 L 15 13 R 3 3 18 18 2"),
    "search": (  # search
        "M 21 21 L 16.66 16.66 O 11 11 8"),
}


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    for i, (cx, cy) in enumerate(((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))):
        c.arc(cx, cy, r, (i - 1) * math.pi / 2, i * math.pi / 2)
    c.close_path()


def trace(c, shape):
    words = shape.split()
    sizes = {"M": 2, "L": 2, "C": 6, "Z": 0, "O": 3, "R": 5}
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


def paint(c, name, size):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*list(rgba(theme.T["fg"]))[:3])
    c.scale(size / 24, size / 24)
    c.set_line_width(2)
    trace(c, SHAPES[name])
    c.stroke()


class Glyph(Gtk.DrawingArea):
    """Suit le thème : la couleur est lue à chaque dessin."""

    def __init__(self, name, size=18):
        super().__init__(valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        self.set_size_request(size, size)
        self.connect("draw", lambda _, c: paint(c, name, size))


def tool(name, tip, cb):
    """Bouton de la barre de titre."""
    b = Gtk.Button(valign=Gtk.Align.CENTER, tooltip_text=tip)
    b.add(Glyph(name, 16))
    b.connect("clicked", lambda *_: cb())
    b.get_style_context().add_class("flat")
    b.get_accessible().set_name(tip)
    return b
