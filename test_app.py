"""Règles d'interface vérifiables sans écran."""
import unittest
from unittest import mock

import cairo

import test_core  # noqa: F401  en premier : il éloigne core des vraies données de l'utilisateur
import emblem
import glyphs
import theme


class Theme(unittest.TestCase):
    def test_every_theme_is_readable(self):
        for name in theme.PALETTES:
            t = theme.colors(name)
            for token in ("fg", "mfg", "ring", "link", "ok", "warn", "danger"):
                for surface in theme.SURFACES:
                    with self.subTest(theme=name, token=token, surface=surface):
                        self.assertGreaterEqual(theme.contrast(t[token], t[surface]), 4.5)
            with self.subTest(theme=name):
                self.assertEqual(t.keys(), theme.T.keys())
                self.assertGreaterEqual(theme.contrast(t["white"], t["select"]), 4.5)
                for back in ("fg", "strong", "warn", "link", "ring", "danger"):  # boutons pleins, pastilles
                    self.assertGreaterEqual(theme.contrast(t["ink"], t[back]), 4.5)
                self.assertGreaterEqual(theme.contrast(t["primary"], t["bg"]), 3)
                self.assertGreaterEqual(theme.contrast(t["primary"], t["card"]), 3)  # colonnes de coût

    def test_window_buttons_follow_the_system(self):
        for platform, ours in (("linux", False), ("darwin", True)):
            with self.subTest(platform=platform), mock.patch("sys.platform", platform):
                self.assertEqual("button.titlebutton.close" in theme.apply(theme.DEFAULT), ours)

    def test_apply_and_return_to_the_default(self):
        self.addCleanup(theme.apply, theme.DEFAULT)
        self.assertIn("#282a36", theme.apply("Dracula"))
        self.assertEqual(theme.T["bg"], "#282a36")
        self.assertNotIn("#282a36", theme.apply(theme.DEFAULT))
        self.assertEqual(theme.T, theme.colors(theme.DEFAULT))

    def test_terminal_palettes(self):
        for name, (bg, fg, cursor, ansi) in theme.PALETTES.items():
            with self.subTest(palette=name):
                self.assertGreaterEqual(theme.contrast(fg, bg), 4.5)
                self.assertGreaterEqual(theme.contrast(cursor, bg), 3)
                self.assertEqual(len(ansi), 16)
                for colour in ansi[1:]:  # le noir peut se confondre avec le fond, pas les autres
                    self.assertGreaterEqual(theme.contrast(colour, bg), 1.5)
                for colour in (bg, fg, cursor, *ansi):
                    self.assertRegex(colour, "^#[0-9a-f]{6}$")
        for unknown in ("nouvelle", "Padam", None, []):  # Padam a été retiré
            self.assertIs(theme.palette(unknown), theme.PALETTES[theme.DEFAULT])

    def test_two_light_themes(self):
        self.assertEqual([n for n in theme.PALETTES if theme.is_light(n)], ["GitHub Light", "Catppuccin Latte"])

    def test_glyphs_draw_in_every_theme(self):
        """Un tracé mal écrit, ou un nom sans couleur, échoue ici et pas à l'écran."""
        self.addCleanup(theme.apply, theme.DEFAULT)
        for name in theme.PALETTES:
            theme.apply(name)
            for shape in glyphs.SHAPES:
                with self.subTest(theme=name, shape=shape):
                    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 22, 22)
                    glyphs.paint(cairo.Context(s), shape, 22)
                    self.assertGreater(len(set(bytes(s.get_data()))), 2)

    @staticmethod
    def grey(state, now, still=False):
        """Pixels de l'emblème, sans couleur."""
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 30, 30)
        emblem.draw(cairo.Context(s), 30, state, now, still)
        d = bytes(s.get_data())
        return [sum(d[i:i + 3]) for i in range(0, len(d), 4)]

    def differ(self, a, b):
        self.assertGreater(sum(abs(x - y) > 90 for x, y in zip(a, b)), 25)  # au moins 25 pixels nettement différents

    def test_emblem_moves_only_at_work(self):
        self.differ(self.grey("busy", 0), self.grey("busy", 1))
        self.assertEqual(self.grey("busy", 0, still=True), self.grey("busy", 1, still=True))
        self.assertNotEqual(self.grey("waiting", 0), self.grey("waiting", 1))
        for state in ("idle", "unread", "ended", "nouveau"):
            self.assertEqual(self.grey(state, 0), self.grey(state, 1))

    def test_emblem_readable_without_colour_or_motion(self):
        shown = [self.grey(s, 0, still=True) for s in ("waiting", "unread", "busy", "idle", "ended")]
        for i, a in enumerate(shown):
            for b in shown[i + 1:]:
                self.differ(a, b)

    def test_status_readable_without_colour(self):
        signs = {(shape, word) for shape, _, word in theme.STATUS.values()}
        self.assertEqual(len(signs), len(theme.STATUS))
        self.assertEqual(theme.status("nouveau")[2], "nouveau")
        self.assertEqual([theme.group(s) for s in ("waiting", "unread", "shell", "idle", "nouveau")],
                         ["À TRAITER", "À TRAITER", "EN COURS", "PRÊTES", "PRÊTES"])


if __name__ == "__main__":
    unittest.main()
