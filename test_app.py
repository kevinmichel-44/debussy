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

    def test_status_readable_without_colour(self):
        signs = {(shape, word) for shape, _, word in theme.STATUS.values()}
        self.assertEqual(len(signs), len(theme.STATUS))
        self.assertEqual(theme.status("nouveau")[2], "nouveau")
        self.assertEqual([theme.group(s) for s in ("waiting", "unread", "shell", "idle", "nouveau")],
                         ["À TRAITER", "À TRAITER", "EN COURS", "PRÊTES", "PRÊTES"])


if __name__ == "__main__":
    unittest.main()
