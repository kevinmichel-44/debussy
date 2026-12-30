import json
import os
import subprocess
import tempfile
import time
import unittest
from datetime import date
from unittest import mock

T = tempfile.mkdtemp()
os.environ.update(CLAUDE_CONFIG_DIR=f"{T}/claude", DEBUSSY_STATE=f"{T}/state", DEBUSSY_CONFIG=f"{T}/c.json")
import core
import system
import theme
if not core.STATE.startswith(T):
    raise RuntimeError("core est déjà chargé avec les vraies données : importer test_core en premier")


def sh(cwd, *a):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


class TakeOver(unittest.TestCase):
    def test_moves_once_and_keeps_the_old_path(self):
        d = tempfile.mkdtemp(dir=T)
        old, new = f"{d}/cc-home", f"{d}/debussy"
        core.take_over(old, new)  # rien à reprendre
        self.assertEqual(os.listdir(d), [])
        core.write_json(f"{old}/a.json", 1)
        core.take_over(old, new)
        core.write_json(f"{old}/a.json", 2)  # une ancienne version écrit encore
        core.take_over(old, new)
        self.assertEqual((core.read_json(f"{new}/a.json"), os.listdir(new)), (2, ["a.json"]))

    def test_never_overwrites(self):
        d = tempfile.mkdtemp(dir=T)
        core.write_json(f"{d}/cc-home/a.json", 1)
        core.write_json(f"{d}/debussy/a.json", 2)
        core.take_over(f"{d}/cc-home", f"{d}/debussy")
        self.assertEqual([core.read_json(f"{d}/{n}/a.json") for n in ("cc-home", "debussy")], [1, 2])


class Config(unittest.TestCase):
    def setUp(self):
        patch = mock.patch("core.CONFIG", f"{tempfile.mkdtemp(dir=T)}/config.json")
        patch.start()
        self.addCleanup(patch.stop)

    def test_keeps_manual_edits(self):
        core.write_json(core.CONFIG, {"templates": [{"title": "a"}], "autre": 1})
        self.assertEqual(core.save_config("github", False)["templates"], [{"title": "a"}])
        self.assertEqual(core.read_json(core.CONFIG)["autre"], 1)

    def test_broken_file_untouched(self):
        with open(core.CONFIG, "w") as f:
            f.write('{"templates": [1],}')
        self.assertEqual(core.load_config(), core.DEFAULTS)
        self.assertEqual(core.DEFAULTS["palette"], theme.DEFAULT)
        with self.assertRaisesRegex(ValueError, "illisible"):
            core.save_config("github", False)
        with open(core.CONFIG) as f:
            self.assertEqual(f.read(), '{"templates": [1],}')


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


class Launch(unittest.TestCase):
    def test_fields(self):
        self.assertEqual(core.prompt_fields("PR {pr} de {repo}, puis {pr}"), ["pr", "repo"])
        self.assertEqual(core.fill_prompt("Relis {pr} {x}", {"pr": "$(id) \\1 {x}", "x": "'\""}), "Relis $(id) \\1 {x} '\"")

    def test_args_stay_text(self):
        out = subprocess.check_output(["bash", "-c", 'printf "%s\\n" "$@"', "x", *core.launch_args(
            {"cwd": "/", "name": "-n $HOME", "prompt": "--help `id` \"a\""})], text=True)
        self.assertEqual(out, '--name=-n $HOME\n--\n--help `id` "a"\n')

    def test_save_replaces_by_title(self):
        one = core.save_template([], "Revue", {"cwd": "/a", "model": "", "prompt": "x"})
        self.assertEqual(one, [{"title": "Revue", "cwd": "/a", "prompt": "x"}])
        self.assertEqual(len(core.save_template(one, "Revue", {"cwd": "/b"})), 1)
        self.assertEqual([t["title"] for t in core.save_template(one, "État", {})], ["État", "Revue"])


class Story(unittest.TestCase):
    def test_forms(self):
        for text in ("4242", "sc-4242", " SC-4242 ", "https://app.shortcut.com/acme/story/4242",
                     "https://app.shortcut.com/acme/story/4242/un-titre?x=1"):
            self.assertEqual(core.story_number(text), "4242", text)
        for text in ("", "bonjour", "sc-", "sc-12 et sc-13", "https://exemple.fr/story/12", "https://app.shortcut.com/x/epic/12"):
            self.assertEqual(core.story_number(text), "", text)

    def test_prompt_keeps_url(self):
        url = "https://app.shortcut.com/acme/story/12/titre"
        self.assertIn(url, core.story_prompt(url))
        self.assertIn(" sc-12 ", core.story_prompt("12"))

    def test_no_partial_number(self):
        self.assertTrue(core.names_story("123", "", "fix/sc-123/titre"))
        self.assertTrue(core.names_story("123", "api-sc123"))
        self.assertFalse(core.names_story("123", "sc-1234", "misc-123", None))


class Limits(unittest.TestCase):
    CFG = {"session_budget_usd": 5, "context_pct": 80, "context_tokens": 300_000}

    def test_each_threshold(self):
        def over(tokens=0, **usage):
            return core.over_limits({"context": tokens}, usage, self.CFG)
        self.assertEqual(over(299_999), set())
        self.assertEqual(over(300_000), {"context"})
        self.assertEqual(over(400_000, context_pct=40), set())  # fenêtre connue : le pourcentage décide
        self.assertEqual(over(400_000, context_pct=None), set())  # fenêtre inconnue pour l'instant : pas de fausse alerte
        self.assertEqual(over(0, context_pct=80, last=5), {"context", "budget"})

    def test_zero_turns_off(self):
        self.assertEqual(core.over_limits({"context": 9e9}, {"last": 9e9}, dict.fromkeys(self.CFG, 0)), set())


class Sessions(unittest.TestCase):
    def test_live_ignores_dead_and_reused(self):
        d = f"{T}/claude/sessions"; os.makedirs(d, exist_ok=True)
        me = os.getpid()
        start = "" if system.MAC else system._stat(me)[19]
        for n, pid, start, at in (("ok", me, start, time.time()), ("reused", me, "1", 1), ("dead", 2**22 + 5, "1", 1)):
            core.write_json(f"{d}/{n}.json", {"pid": pid, "procStart": start, "startedAt": at * 1000, "sessionId": n})
        self.assertEqual([s["sessionId"] for s in core.live_sessions()], ["ok"])

    def test_model_names(self):
        self.assertEqual(core.short_model("claude-opus-5-6"), "Opus 5.6")
        self.assertEqual(core.short_model("claude-haiku-4-5-20251001"), "Haiku 4.5")
        self.assertEqual(core.short_model(""), "")


class Reason(unittest.TestCase):
    def info(self, *blocks):
        os.makedirs(f"{T}/claude/projects/p", exist_ok=True)
        path = f"{T}/claude/projects/p/{self.id()}.jsonl"
        with open(path, "w") as f:
            for role, b in blocks:
                f.write(json.dumps({"type": role, "message": {"content": [b]}}) + "\n")
        core._cache.clear()
        return core.transcript_info(path)

    ASK = {"type": "tool_use", "id": "1", "name": "AskUserQuestion",
           "input": {"questions": [{"question": "Quel choix ?", "options": [{"label": "A"}, {"label": "B"}]}]}}
    BASH = {"type": "tool_use", "id": "2", "name": "Bash", "input": {"command": "touch x"}}

    def test_question(self):
        self.assertEqual(core.reason("waiting", None, self.info(("assistant", self.ASK))), "Quel choix ? (A / B)")

    def test_permission(self):
        self.assertEqual(core.reason("waiting", "permission prompt", self.info(("assistant", self.BASH))),
                         "Autorisation demandée : Bash touch x")

    def test_permission_with_list_argument(self):
        ask = {**self.BASH, "input": {"command": ["ls", "-l"]}}
        self.assertEqual(core.reason("waiting", "permission prompt", self.info(("assistant", ask))),
                         "Autorisation demandée : Bash ls -l")

    def test_two_pending_calls_name_neither(self):
        info = self.info(("assistant", self.BASH), ("assistant", {**self.BASH, "id": "3", "input": {"command": "rm y"}}))
        self.assertEqual(core.reason("waiting", "permission prompt", info), "Autorisation demandée")

    def test_nothing_invented(self):
        done = self.info(("assistant", self.BASH), ("user", {"type": "tool_result", "tool_use_id": "2"}))
        self.assertEqual(core.reason("waiting", None, done), "")
        self.assertEqual(core.reason("waiting", "permission prompt", {}), "Autorisation demandée")

    def test_last_answer(self):
        info = self.info(("assistant", {"type": "text", "text": "un"}), ("assistant", {"type": "text", "text": "deux"}))
        self.assertEqual(core.reason("unread", None, info), "deux")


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

    def test_merged_head_only(self):
        sh(self.p, "git", "commit", "-qm", "y", "--allow-empty")
        head = core.git(self.p, "rev-parse", "HEAD").strip()
        state = core.worktree_state(self.w, busy=(), merged={head: 7})
        self.assertEqual((state["blocks"], state["merged"]), ([], True))
        sh(self.p, "git", "commit", "-qm", "z", "--allow-empty")
        with self.assertRaisesRegex(RuntimeError, "2 commit"):
            core.remove_worktree(self.w, {head: 7})

    def test_size(self):
        # Blocs simulés : ZFS ne les compte que quelques secondes après l'écriture.
        with mock.patch("core.os.lstat", return_value=mock.Mock(st_blocks=4)):
            self.assertEqual(core.folder_size(self.p), 2 * 4 * 512)  # .git et .gitignore
        self.assertIsNone(core.folder_size(self.p, lambda: True))

    def test_untracked_seen_despite_git_config(self):
        sh(self.r, "git", "config", "status.showUntrackedFiles", "no")
        self.write(f"{self.p}/new")
        self.blocked("1 fichier")

    def test_nested_worktree(self):
        self.write(f"{self.r}/.git/info/exclude", "sub/\n")
        sh(self.r, "git", "worktree", "add", "-qb", "g", f"{self.p}/sub/g")
        self.write(f"{self.p}/sub/g/new")
        self.blocked("contient 1 autre")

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
