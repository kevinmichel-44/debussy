import json
import os
import tempfile
import unittest

import prs

U = "https://github.com/o/r/pull/%d"


def pr(n, state="open", ci="pending", head="a"):
    return {"url": U % n, "number": n, "title": "t", "repo": "o/r", "state": state, "ci": ci, "head": head,
            "failing": [], "threads": 0}


class Links(unittest.TestCase):
    def test_incremental_and_partial_line(self):
        path = os.path.join(tempfile.mkdtemp(), "s.jsonl")

        def line(n):
            return json.dumps({"type": "pr-link", "prUrl": U % n}, separators=(",", ":"))
        with open(path, "w") as f:
            f.write(line(1) + "\n" + line(2) + "\n" + line(1) + "\n" + line(3)[:20])
        self.assertEqual(prs.links(path), [U % 1, U % 2])
        with open(path, "a") as f:
            f.write(line(3)[20:] + "\n" + '{"type":"pr-link","prUrl":"https://evil/\\"x"}\n')
        self.assertEqual(prs.links(path), [U % 3, U % 1, U % 2])


class Parse(unittest.TestCase):
    def node(self, roll):
        return {"number": 1, "title": "t", "state": "OPEN", "isDraft": False, "url": U % 1, "headRefOid": "a",
                "repository": {"nameWithOwner": "o/r"}, "reviewThreads": {"nodes": [{"isResolved": False}, {"isResolved": True}]},
                "commits": {"nodes": [{"commit": {"statusCheckRollup": roll}}]}}

    def test_failed_check_named(self):
        got = prs.parse(self.node({"state": "FAILURE", "contexts": {"nodes": [
            {"name": "tests", "status": "COMPLETED", "conclusion": "FAILURE"}, {"name": "lint", "conclusion": "SUCCESS"},
            {"context": "sonar", "state": "ERROR"}]}}))
        self.assertEqual((got["ci"], got["failing"], got["threads"]), ("failed", ["tests", "sonar"], 1))

    def test_no_ci(self):
        self.assertEqual(prs.parse(self.node(None))["ci"], "")


class Track(unittest.TestCase):
    def setUp(self):
        self.answers = {}
        self.t = prs.Tracker(lambda urls: {u: self.answers[u] for u in urls if u in self.answers})

    def test_notifies_each_run_once(self):
        def poll(now, **k):
            self.answers = {U % 1: pr(1, **k)}
            return len(self.t.poll([U % 1], now))
        self.assertEqual([poll(1, ci="passed"), poll(2, head="b"), poll(3, head="b", ci="failed"), poll(4, head="b", ci="failed"),
                          poll(5, head="c", ci="failed")], [0, 0, 1, 0, 1])

    def test_closed_asked_once_and_missing_retried_later(self):
        self.answers = {U % 1: pr(1, "merged"), U % 2: pr(2)}
        urls = [U % n for n in (1, 2, 3)]
        self.assertEqual(self.t.due(urls, 1), urls)
        self.t.poll(urls, 1)
        self.assertEqual(self.t.due(urls, 30), [])
        self.assertEqual(self.t.due(urls, 62), [U % 2])
        self.assertEqual(self.t.due(urls, 902), [U % 3])

    def test_back_off_keeps_last_state(self):
        self.answers = {U % 1: pr(1)}
        self.t.poll([U % 1], 0.1)

        def broken(urls):
            raise RuntimeError("hors ligne")
        self.t.get = broken
        waits = []
        for _ in range(6):
            now = self.t.next + 1
            self.assertTrue(self.t.due([U % 1], now))
            self.t.poll([U % 1], now)
            waits.append(round(self.t.next - now))
            self.assertEqual(self.t.due([U % 1, U % 9], now + 1), [])
        self.assertEqual(waits, [120, 240, 480, 900, 900, 900])
        self.assertEqual((self.t.data[U % 1]["ci"], self.t.at, self.t.error), ("pending", 0.1, "hors ligne"))

    def test_open_first(self):
        self.answers = {U % 1: pr(1, "merged"), U % 2: pr(2)}
        self.t.poll([U % 1, U % 2], 1)
        self.assertEqual([p["number"] for p in self.t.view([U % 1, U % 2, U % 3])], [2, 3, 1])


if __name__ == "__main__":
    unittest.main()
