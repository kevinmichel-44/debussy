"""Emblème d'une session : le « D_ » du logo au centre, trois cercles autour. Ils tournent quand la session travaille."""
import math
import time

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_foreign("cairo")
from gi.repository import GLib, Gtk  # noqa: E402

from theme import T, contrast, status  # noqa: E402
from widgets import rgba as parse  # noqa: E402

RINGS = ("#c05533", "#e18a2f")  # couleurs des rubans de l'icône. Le troisième suit le fond
CREAM, BROWN = "#efdfc4", "#8a6242"
SIZE = 30
TURN = 6  # secondes par tour
FPS = 12
MOVING = ("busy", "shell", "waiting")


def rgb(colour):
    c = parse(colour)
    return c.red, c.green, c.blue


def draw(c, size, state, now, still=False):
    """still : animations coupées dans GNOME. Un triangle remplace alors le mouvement."""
    busy, waiting, ended = state in ("busy", "shell"), state == "waiting", state == "ended"
    c.scale(size / 30, size / 30)
    c.translate(15, 15)
    if waiting:  # un halo qui respire, une fois toutes les deux secondes
        beat = 0.5 if still else 0.5 - 0.5 * math.cos(now * math.pi)
        c.arc(0, 0, 11 + 3.5 * beat, 0, 2 * math.pi)
        c.set_source_rgba(*rgb(T["warn"]), 0.35 - 0.15 * beat)
        c.fill()
    c.save()
    c.rotate(0 if still or not busy else now % TURN / TURN * 2 * math.pi)
    third = CREAM if contrast(CREAM, T["subtle"]) >= 3 else BROWN  # crème sur fond clair : invisible
    for i, colour in enumerate(() if ended else (*RINGS, third)):
        c.save()
        c.rotate(i * math.pi / 3)
        c.scale(1, 0.74)
        c.arc(0, 0, 12.6, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(*rgb(T["warn"] if waiting else colour), 1 if busy or waiting else 0.5)
        c.set_line_width(1.7)
        c.stroke()
    c.restore()
    letter(c, T["mfg"] if ended else third)
    if waiting:
        badge(c, T["warn"], "?")
    elif state == "unread":
        badge(c, T["link"], "stop")
    elif busy and still:
        badge(c, T["ring"], "play")


def letter(c, colour):
    """« D_ » de l'icône, sans la fente du D : elle ne se voit pas à cette taille."""
    c.set_source_rgb(*rgb(colour))
    for x, w, h in ((-6, 7.6, 9), (-3.7, 3.1, 5)):  # le contour, puis le creux
        r = h / 2
        c.move_to(x, -r)
        c.arc(x + w - r, 0, r, -math.pi / 2, math.pi / 2)
        c.line_to(x, r)
        c.close_path()
    c.rectangle(2.3, 2.9, 4, 1.6)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)


def badge(c, colour, sign):
    """Pastille en bas à droite, détourée du reste par un liseré sombre."""
    x = y = 9
    for r, fill in ((6.5, T["subtle"]), (5.3, colour)):
        c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source_rgb(*rgb(fill))
        c.fill()
    c.set_source_rgb(*rgb(T["ink"]))
    if sign == "?":
        c.select_font_face("sans-serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(9)
        e = c.text_extents("?")
        c.move_to(x - e.width / 2 - e.x_bearing, y - e.height / 2 - e.y_bearing)
        c.show_text("?")
        c.new_path()
    elif sign == "stop":
        c.rectangle(x - 2, y - 2, 4, 4)
        c.fill()
    else:
        for p in ((x - 1.8, y - 2.8), (x - 1.8, y + 2.8), (x + 3, y)):
            c.line_to(*p)
        c.fill()


class Emblem(Gtk.DrawingArea):
    """Statut d'une session. Ne se redessine en continu que s'il bouge et qu'il est affiché."""

    moving = set()  # emblèmes animés à l'écran. Un seul minuteur, donc une seule image pour tous.
    ticking = False

    def __init__(self, state):
        super().__init__(valign=Gtk.Align.CENTER)
        still = not Gtk.Settings.get_default().get_property("gtk-enable-animations")
        self.set_size_request(SIZE, SIZE)
        self.get_accessible().set_name(status(state)[2])
        self.connect("draw", lambda _, c: draw(c, SIZE, state, time.monotonic(), still))
        if state in MOVING and not still:
            self.connect("map", lambda *_: self.start())
            self.connect("unmap", lambda *_: self.moving.discard(self))

    def start(self):
        self.moving.add(self)
        if not Emblem.ticking:  # la liste se reconstruit souvent : ne pas empiler les minuteurs
            Emblem.ticking = True
            GLib.timeout_add(1000 // FPS, self.tick)

    @classmethod
    def tick(cls):
        for e in cls.moving:
            e.queue_draw()
        cls.ticking = bool(cls.moving)
        return cls.ticking
