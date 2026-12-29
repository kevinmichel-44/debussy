import os, subprocess, sys, tempfile, time, unittest
from datetime import date

T = tempfile.mkdtemp()
os.environ.update(CLAUDE_CONFIG_DIR=f"{T}/claude", CC_HOME_STATE=f"{T}/state", CC_HOME_CONFIG=f"{T}/c.json")
import core


def sh(cwd, *a):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


class Usage(unittest.TestCase):
    def rec(self, sid, cost, **k):
        core.record_usage({"session_id": sid, "cost": {"total_cost_usd": cost}, **k.pop("data", {})}, **k)

    def test_costs(self):
        self.rec("a", 1.0, today="2026-01-01"); self.rec("a", 1.5, today="2026-01-02")
        self.rec("b", 50, resumed=True, today="2026-01-02"); self.rec("b", 51, resumed=True, today="2026-01-02")
        s = core.usage_summary(date(2026, 1, 2))
        self.assertAlmostEqual(s["today"], 1.5)
        self.assertAlmostEqual(s["week"], 2.5)

    def test_reset_and_limits(self):
        self.rec("c", 3, today="2025-01-01"); self.rec("c", 0.5, today="2025-01-01")
        self.assertAlmostEqual(core.usage_summary(date(2025, 1, 1))["today"], 3.5)
        now = time.time()
        self.rec("c", 0.5, data={"rate_limits": {"five_hour": {"used_percentage": 9, "resets_at": now - 1},
                                                 "seven_day": {"used_percentage": 8, "resets_at": now + 99}}})
        self.assertEqual(list(core.usage_summary()["limits"]), ["seven_day"])


class Sessions(unittest.TestCase):
    def test_live_ignores_dead_and_reused(self):
        d = f"{T}/claude/sessions"; os.makedirs(d, exist_ok=True)
        me = os.getpid()
        for n, pid, start in (("ok", me, core._proc_start(me)), ("reused", me, "1"), ("dead", 2**22 + 5, "1")):
            core.write_json(f"{d}/{n}.json", {"pid": pid, "procStart": start, "sessionId": n})
        self.assertEqual([s["sessionId"] for s in core.live_sessions()], ["ok"])

    def test_model_names(self):
        self.assertEqual(core.short_model("claude-opus-5-6"), "Opus 5.6")
        self.assertEqual(core.short_model("claude-haiku-4-5-20251001"), "Haiku 4.5")
        self.assertEqual(core.short_model(""), "")


class Worktrees(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(dir=T)
        sh(self.d, "git", "init", "-q", "--bare", "origin")
        sh(self.d, "git", "clone", "-q", "origin", "r")
        self.r = f"{self.d}/r"
        sh(self.r, "git", "config", "user.email", "t@example.com"); sh(self.r, "git", "config", "user.name", "t")
        self.write(f"{self.r}/.gitignore", "local.cfg\n")
        sh(self.r, "git", "add", "."); sh(self.r, "git", "commit", "-qm", "x"); sh(self.r, "git", "push", "-q", "origin", "HEAD")
        sh(self.r, "git", "worktree", "add", "-qb", "f", f"{self.d}/w")
        self.main, self.w = core.list_worktrees(self.r)
        self.p = self.w["path"]

    @staticmethod
    def write(path, text="x"):
        with open(path, "w") as f:
            f.write(text)

    def blocked(self, word):
        with self.assertRaisesRegex(RuntimeError, word):
            core.remove_worktree(self.w)
        self.assertTrue(os.path.isdir(self.p))

    def test_clean_removed_branch_kept(self):
        self.write(f"{self.p}/local.cfg")
        self.assertEqual(core.ignored_files(self.p), ["local.cfg"])
        core.remove_worktree(self.w)
        self.assertFalse(os.path.exists(self.p))
        self.assertIn("f", core.git(self.r, "branch"))

    def test_dirty(self):
        self.write(f"{self.p}/new"); self.blocked("non commité")

    def test_unpushed(self):
        sh(self.p, "git", "commit", "-qm", "y", "--allow-empty"); self.blocked("non poussé")

    def test_in_use(self):
        p = subprocess.Popen(["sleep", "30"], cwd=self.p)
        try: self.blocked("processus")
        finally: p.kill(); p.wait()

    def test_locked_and_main(self):
        with self.assertRaisesRegex(RuntimeError, "principal"): core.remove_worktree(self.main)
        sh(self.r, "git", "worktree", "lock", self.p)
        self.w = core.list_worktrees(self.r)[1]; self.blocked("verrouillé")


if __name__ == "__main__":
    unittest.main()
