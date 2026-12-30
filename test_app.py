"""Règles d'interface vérifiables sans écran."""
import unittest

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

    def test_status_readable_without_colour(self):
        signs = {(shape, word) for shape, _, word in theme.STATUS.values()}
        self.assertEqual(len(signs), len(theme.STATUS))
        self.assertEqual(theme.status("nouveau")[2], "nouveau")
        self.assertEqual([theme.group(s) for s in ("waiting", "unread", "shell", "idle", "nouveau")],
                         ["À TRAITER", "À TRAITER", "EN COURS", "PRÊTES", "PRÊTES"])


if __name__ == "__main__":
    unittest.main()
