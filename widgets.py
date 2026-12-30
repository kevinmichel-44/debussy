"""Petites briques GTK partagées par les pages."""
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("PangoCairo", "1.0")
gi.require_foreign("cairo")
from gi.repository import Gdk, GLib, Gtk, Pango, PangoCairo  # noqa: E402

import core  # noqa: E402
import lang  # noqa: E402
import system  # noqa: E402
import theme  # noqa: E402
from lang import tr  # noqa: E402

POOL = ThreadPoolExecutor(4)


def rgba(h):
    c = Gdk.RGBA()
    c.parse(h)
    return c


def add_classes(w, *classes):
    for c in filter(None, classes):
        w.get_style_context().add_class(c)
    return w


def set_class(w, on, *classes):
    """Garde une seule classe parmi classes : on, ou aucune."""
    for c in classes:
        w.get_style_context().remove_class(c)
    return add_classes(w, on)


def label(text="", *classes, wrap=False, lines=0):
    lb = Gtk.Label(label=text, xalign=0)
    lb.set_ellipsize(Pango.EllipsizeMode.END if not wrap or lines else Pango.EllipsizeMode.NONE)
    lb.set_line_wrap(wrap)
    lb.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    if lines:
        lb.set_lines(lines)
    return add_classes(lb, *classes)


def icon(name, *classes):
    return add_classes(Gtk.Image.new_from_icon_name(name, Gtk.IconSize.MENU), *classes)


def status_icon(name):
    ic, color, _ = theme.status(name)
    w = icon(ic, color)
    w.get_accessible().set_name(theme.word(name))
    return w


def box(vertical=True, spacing=0, *children):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL, spacing=spacing)
    for c in children:
        b.pack_start(c, False, False, 0)
    return b


def spread(left, *right, spacing=8):
    """left prend la place libre, right reste à droite, dans l'ordre de lecture."""
    b = box(False, spacing)
    b.pack_start(left, True, True, 0)
    for w in right:
        b.pack_start(w, False, False, 0)
    return b


def button(text, cb, *classes, tip=None, icon_name=None):
    b = Gtk.Button.new_from_icon_name(icon_name, Gtk.IconSize.MENU) if icon_name else Gtk.Button(label=text)
    b.connect("clicked", lambda *_: cb())
    b.set_tooltip_text(tip)
    b.set_valign(Gtk.Align.CENTER)
    if icon_name:
        b.get_accessible().set_name(tip or text)
    return add_classes(b, *classes)


def scrolled(child):
    s = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
    s.add(child)
    return s


def row(child, *classes, action=None, **attrs):
    """action est lancée par la liste. Sans action, la ligne ne se choisit pas, sauf si pick=True."""
    r = Gtk.ListBoxRow(activatable=bool(action or attrs.get("pick")), selectable=bool(action or attrs.get("pick")))
    r.action = action
    for k, v in attrs.items():
        setattr(r, k, v)
    r.add(child)
    return add_classes(r, *classes)


class List(Gtk.ListBox):
    """Liste dont l'état vide, en chargement ou en erreur s'explique toujours."""

    def __init__(self, **props):
        super().__init__(**props)
        self.text = label("", "dim", wrap=True)
        self.text.set_justify(Gtk.Justification.CENTER)
        self.text.set_xalign(0.5)
        self.act = Gtk.Button(halign=Gtk.Align.CENTER, no_show_all=True)
        self.act.connect("clicked", lambda *_: self.cb and self.cb())
        self.cb = None
        ph = box(True, 12, self.text, self.act)
        ph.set_border_width(24)
        ph.show_all()
        self.set_placeholder(ph)
        self.connect("row-activated", lambda _, r: r.action and r.action())

    def clear(self):
        for c in self.get_children():
            c.destroy()

    def state(self, text, action="", cb=None):
        """Vide la liste et affiche text, avec un bouton facultatif."""
        self.clear()
        self.empty(text, action, cb)

    def empty(self, text, action="", cb=None):
        self.text.set_text(text)
        self.act.set_label(action)
        self.act.set_visible(bool(action))
        self.cb = cb

    def fill(self, rows):
        self.clear()
        for r in rows:
            self.add(r)
        self.show_all()

    def refill(self, rows):
        """Remplace les lignes en gardant la sélection et le focus sur la même session (attribut sid)."""
        held = getattr(self.get_focus_child(), "sid", None)
        selected = getattr(self.get_selected_row(), "sid", None)
        rows = list(rows)
        self.fill(rows)
        for r in rows:
            sid = getattr(r, "sid", None)
            if sid and sid == selected:
                self.select_row(r)
            if sid and sid == held:
                r.grab_focus()


class Days(Gtk.DrawingArea):
    """Coût par jour, en colonnes. Le trait est l'alerte par jour. Chaque colonne donne sa valeur au survol."""

    STEP, WIDE, FOOT = 18, 12, 16

    def __init__(self):
        super().__init__(has_tooltip=True, valign=Gtk.Align.END, halign=Gtk.Align.END)
        self.set_size_request(7 * self.STEP, 76)
        self.days, self.limit = [], 0
        self.connect("draw", self.draw_days)
        self.connect("query-tooltip", self.tell)

    def show(self, days, limit):
        """days : [(date ISO, coût)], du plus ancien au plus récent."""
        if (days, limit) != (self.days, self.limit):
            self.days, self.limit = days, limit
            self.get_accessible().set_name(tr("Coût par jour") + tr(" : ") + ", ".join(self.text(*d) for d in days))
            self.queue_draw()

    @staticmethod
    def text(day, cost):
        d = date.fromisoformat(day)
        return f"{tr('lun mar mer jeu ven sam dim').split()[d.weekday()]} {d.day}{tr(' : ')}{usd(cost)}"

    def tell(self, _, x, y, keyboard, tip):
        i = int(x // self.STEP)
        if keyboard or not 0 <= i < len(self.days):
            return False
        tip.set_text(self.text(*self.days[i]))
        return True

    def draw_days(self, _, c):
        def use(token):
            c.set_source_rgb(*list(rgba(theme.T[token]))[:3])
        room = self.get_allocated_height() - self.FOOT
        most = max((v for _, v in self.days), default=0)
        limit = self.limit if self.limit <= 2 * most else 0  # trop haut, le trait écraserait les colonnes
        scale = (room - 2) / (max(most, limit) or 1)
        for i, (day, cost) in enumerate(self.days):
            x, h, last = i * self.STEP + (self.STEP - self.WIDE) / 2, max(cost * scale, 1), i == len(self.days) - 1
            r = min(3, h)
            use("primary" if cost else "border")
            c.move_to(x, room)
            c.arc(x + r, room - h + r, r, math.pi, 1.5 * math.pi)
            c.arc(x + self.WIDE - r, room - h + r, r, 1.5 * math.pi, 2 * math.pi)
            c.line_to(x + self.WIDE, room)
            c.fill()
            use("fg" if last else "mfg")
            text = self.create_pango_layout(tr("L M M J V S D").split()[date.fromisoformat(day).weekday()])
            text.set_font_description(Pango.FontDescription("bold 8" if last else "8"))
            c.move_to(x + (self.WIDE - text.get_pixel_size()[0]) / 2, room + 2)
            PangoCairo.show_layout(c, text)
        if limit:
            use("mfg")
            c.set_line_width(1)
            c.set_dash([3, 3])
            c.move_to(0, round(room - limit * scale) + 0.5)
            c.rel_line_to(len(self.days) * self.STEP, 0)
            c.stroke()


def background(work, done):
    """Exécute work dans un thread, puis done(résultat, erreur) dans le thread GTK."""
    def finish(r, e):
        done(r, e)
        return False

    def run():
        try:
            r, e = work(), None
        except Exception as ex:
            r, e = None, ex
            print(f"debussy: {ex!r}", file=sys.stderr)
        GLib.idle_add(finish, r, e)
    POOL.submit(run)


def open_url(win, url):
    if system.MAC:
        subprocess.Popen(["open", url])
    else:
        Gtk.show_uri_on_window(win, url, Gdk.CURRENT_TIME)


def level(pct):
    return "danger" if pct >= 80 else "warn" if pct >= 50 else ""


def usd(v):
    return f"${v:.2f}" if lang.current == "en" else f"{v:.2f} $".replace(".", ",")


def percent(v):
    return tr("{p} %", p=f"{v:.0f}")


def size(n):
    if n < 1e8:
        return tr("{v} Mo", v=f"{n / 1e6:.0f}")
    v = f"{n / 1e9:.1f}"
    return tr("{v} Go", v=v if lang.current == "en" else v.replace(".", ","))


def duration(s):
    s = max(0, int(s))
    return tr("{d} j {h} h", d=s // 86400, h=s % 86400 // 3600) if s >= 86400 else f"{s // 3600} h {s % 3600 // 60:02d}"


def clock(s):
    """Durée qui défile, à la seconde."""
    s = max(0, int(s))
    return f"{s} s" if s < 60 else f"{s // 60} min {s % 60:02d} s" if s < 3600 else f"{s // 3600} h {s % 3600 // 60:02d}"


def short_age(ts):
    s = max(0, time.time() - ts)
    if s >= 86400:
        return tr("{d} j", d=int(s // 86400))
    return "" if s < 60 else f"{int(s // 60)} min" if s < 3600 else f"{int(s // 3600)} h"


def ago(ts):
    a = short_age(ts)
    return tr("il y a {age}", age=a) if a else tr("à l'instant")


def tilde(p):
    return "~" + p[len(core.HOME):] if core.inside(p, core.HOME) else p


def basename(p):
    return os.path.basename(p.rstrip("/")) or p
