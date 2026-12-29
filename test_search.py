import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

import search


class Search(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.makedirs(f"{self.dir}/projects/p")
        patch = mock.patch("core.CLAUDE", self.dir)
        patch.start()
        self.addCleanup(patch.stop)

    def add(self, name, *entries, ascii=False):
        with open(f"{self.dir}/projects/p/{name}.jsonl", "w") as f:
            for role, content in entries:
                f.write(json.dumps({"type": role, "message": {"content": content}}, ensure_ascii=ascii) + "\n")

    def names(self, text):
        return sorted(i["sid"] for i, _ in search.Search(text).run())

    def test_case_and_accents(self):
        self.add("a", ("user", "Une RÉUNION d'été"))
        self.add("b", ("assistant", [{"type": "text", "text": "la reunion"}]))
        self.add("c", ("user", "autre chose"))
        for text in ("reunion", "Réunion", "RÉUNION"):
            self.assertEqual(self.names(text), ["a", "b"])
        self.assertEqual(self.names("d'ete"), ["a"])

    def test_tool_output_ignored(self):
        self.add("a", ("user", [{"type": "tool_result", "tool_use_id": "1", "content": "keydb"}]),
                 ("assistant", [{"type": "tool_use", "name": "Bash", "input": {"command": "keydb"}}]))
        self.assertEqual(self.names("keydb"), [])

    def test_special_characters(self):
        self.add("a", ("user", 'il a dit "a.b*(c)" [x] {y} \\d $z\nsuite -e'))
        for text in ('"a.b*(c)"', "[x] {y}", "\\d $z suite", "-e"):
            self.assertEqual(self.names(text), ["a"], text)
        self.assertEqual(self.names("aXb"), [])

    def test_all_words_in_one_message(self):
        self.add("a", ("user", "rotation de la clé KeyDB"))
        self.add("b", ("user", "keydb"), ("user", "rotation"))
        self.assertEqual(self.names("keydb rotation"), ["a"])

    def test_extract_around_match(self):
        self.add("a", ("user", "x " * 200 + "la clé KeyDB est ici " + "y " * 200))
        (_, text), = search.Search("cle keydb").run()
        self.assertIn("clé KeyDB", text)
        self.assertLess(len(text), 180)

    def test_cancel(self):
        self.add("a", ("user", "keydb"))
        s = search.Search("keydb")
        s.cancel()
        self.assertEqual(s.run(), [])

    def test_writes_nothing(self):
        self.add("a", ("user", "motsecret"))
        before = subprocess.check_output(["find", self.dir, "-type", "f"])
        self.assertEqual(self.names("motsecret"), ["a"])
        self.assertEqual(subprocess.check_output(["find", self.dir, "-type", "f"]), before)


if __name__ == "__main__":
    unittest.main()
