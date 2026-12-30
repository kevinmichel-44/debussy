"""Petites briques GTK partagées par les pages."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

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
