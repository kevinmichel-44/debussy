"""Règles d'interface vérifiables sans écran."""
import unittest

import cairo

import test_core  # noqa: F401  en premier : il éloigne core des vraies données de l'utilisateur
import emblem
import theme


class Theme(unittest.TestCase):
    def test_text_contrast(self):
        for token in ("fg", "mfg", "ring", "link", "ok", "warn", "danger"):
            for surface in theme.SURFACES:
                with self.subTest(token=token, surface=surface):
                    self.assertGreaterEqual(theme.contrast(theme.T[token], theme.T[surface]), 4.5)
        self.assertGreaterEqual(theme.contrast(theme.T["white"], theme.T["select"]), 4.5)
        self.assertGreaterEqual(theme.contrast(theme.T["ink"], theme.T["fg"]), 4.5)

    def test_selected_tab_line(self):
        self.assertGreaterEqual(theme.contrast(theme.T["primary"], theme.T["bg"]), 3)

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
        for unknown in ("nouvelle", None, []):
            self.assertIs(theme.palette(unknown), theme.PALETTES["Padam"])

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
