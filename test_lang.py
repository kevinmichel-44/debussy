"""La traduction : aucun texte oublié, aucun champ perdu."""
import ast
import os
import re
import unittest
from unittest import mock

import lang

DIR = os.path.dirname(os.path.abspath(__file__))
MODULES = [f for f in sorted(os.listdir(DIR)) if f.endswith(".py") and not f.startswith("test_") and f != "lang.py"]
FRENCH = re.compile(r"[à-ÿÀ-Ý«»]| [:?!](?: |$)")


def texts(name):
    """(chaînes passées à tr, autres chaînes hors documentation) d'un module."""
    with open(os.path.join(DIR, name)) as f:
        tree = ast.parse(f.read())
    given, docs = set(), set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            docs.add(id(n.value))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "tr" and n.args:
            parts = [n.args[0].body, n.args[0].orelse] if isinstance(n.args[0], ast.IfExp) else [n.args[0]]
            given |= {id(p) for p in parts if isinstance(p, ast.Constant)}
    strings = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs]
    return {n.value for n in strings if id(n) in given}, {n.value for n in strings if id(n) not in given}


class Lang(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lang.use, "fr")

    def test_every_text_is_translated(self):
        used = set()
        for name in MODULES:
            given, others = texts(name)
            used |= given | others
            with self.subTest(module=name):
                self.assertEqual({t for t in given if t not in lang.EN}, set())
                forgotten = {t for t in others if FRENCH.search(t) and t not in lang.EN and t.strip() and "%(" not in t}
                self.assertEqual(forgotten, set())
        self.assertEqual(set(lang.EN) - used - set(lang.NAMES.values()), set())  # rien d'inutile

    def test_translations_keep_the_fields(self):
        for fr, en in lang.EN.items():
            if fr.startswith("Un champ {nom}"):  # montre un exemple, sans valeur à remplir
                continue
            with self.subTest(text=fr):
                fields = [sorted(re.findall(r"\{\w+\}", t)) for t in (fr, en)]
                self.assertEqual(*fields)
                self.assertTrue(fr == "Français" or not re.search(r"[à-ÿÀ-Ý«»]| [:?!]", en))

    def test_plural(self):
        for name, wanted in (("fr", ["0 session en cours", "1 session en cours", "2 sessions en cours"]),
                             ("en", ["0 sessions running", "1 session running", "2 sessions running"])):
            lang.use(name)
            self.assertEqual([lang.tr("{n} session(s) en cours", n=n) for n in range(3)], wanted)

    def test_every_call_gives_its_fields(self):
        """« {text} » portait le nom du paramètre de tr : la palette ne s'ouvrait plus."""
        for name in MODULES:
            with open(os.path.join(DIR, name)) as f:
                tree = ast.parse(f.read())
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "tr" and n.keywords:
                    given = {k.arg: 2 for k in n.keywords}
                    for t in (t for t in ast.walk(n.args[0]) if isinstance(t, ast.Constant) and t.value in lang.EN):
                        with self.subTest(module=name, line=n.lineno):
                            self.assertLessEqual(set(re.findall(r"\{(\w+)\}", t.value)), set(given))
                            lang.tr(t.value, **given)

    def test_a_value_is_never_rewritten(self):
        self.assertEqual(lang.tr("{name} : {n} worktree(s)", name="a(s) {n}", n=1), "a(s) {n} : 1 worktree")

    def test_follows_the_system(self):
        for env, wanted in (({"LANG": "fr_CA.UTF-8"}, "fr"), ({"LANG": "de_DE.UTF-8"}, "en"), ({}, "en"),
                            ({"LANG": "fr_FR.UTF-8", "LC_ALL": "en_GB.UTF-8"}, "en")):
            with self.subTest(env=env), mock.patch.dict(os.environ, env, clear=True):
                for name in ("", "xx", None):
                    lang.use(name)
                    self.assertEqual(lang.current, wanted)


if __name__ == "__main__":
    unittest.main()
