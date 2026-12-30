import subprocess
import unittest
from unittest import mock

import plugins

LIST = """Checking MCP server health…

claude.ai Canva: https://mcp.canva.com/mcp - ! Needs authentication
plugin:mcp-x:grafana: uvx mcp-grafana@1.6.1 --token SECRET - ✔ Connected
outil: /bin/echo a b - - Not checked (folder not trusted; run `claude` here)
essai: https://h.example/mcp?key=SECRET (HTTP) - ✘ Failed to connect — ECONNREFUSED https://h.example/mcp?key=SECRET
neuf: https://n.example/mcp (HTTP) - ? Something new
"""


class Servers(unittest.TestCase):
    def test_parse(self):
        got = plugins.servers(LIST)
        self.assertEqual([(s["name"], s["state"], s["where"], s["manual"]) for s in got], [
            ("essai", "failed", "h.example", True), ("Canva", "login", "mcp.canva.com", False),
            ("neuf", "other", "n.example", True), ("outil", "other", "local, echo", True),
            ("grafana", "ok", "local, uvx", False)])
        self.assertEqual((got[2]["word"], got[4]["source"], got[4]["id"]),
                         ("Something new", "plugin mcp-x", "plugin:mcp-x:grafana"))
        self.assertNotIn("SECRET", str(got))

    def test_add(self):
        self.assertEqual(plugins.server_args(" a ", "https://x/mcp")[-5:], ["-t", "http", "--", "a", "https://x/mcp"])
        self.assertEqual(plugins.server_args("a", "npx 'b c' -y")[-5:], ["--", "a", "npx", "b c", "-y"])
        with self.assertRaises(ValueError):
            plugins.server_args("a", "npx 'b")


class Plugins(unittest.TestCase):
    def test_one_row_per_plugin(self):
        def p(pid, scope, **more):
            return {"id": pid, "scope": scope, "version": "1", "enabled": True, **more}
        got = plugins.installed([p("a@m", "project", enabled=False), p("a@m", "user", mcpServers={"x": {"env": {"K": "SECRET"}}}),
                                 p("b@m", "managed"), p("c@m", "local"), p("d@builtin", "user", version="unknown", summary="S"),
                                 p("e@builtin", "user", lock="on")])
        self.assertEqual([(x["name"], x["fixed"], x["builtin"]) for x in got], [
            ("a", False, False), ("b", True, False), ("c", True, False), ("d", False, True), ("e", True, True)])
        self.assertEqual((got[0]["enabled"], got[0]["note"]), (True, "m · 1 · 1 serveur MCP · aussi dans 1 projet"))
        self.assertEqual(got[3]["note"], "S · intégré")
        self.assertNotIn("SECRET", str(got))

    def test_list_after_shell_noise(self):
        with mock.patch("core.run_claude", return_value='[ok] bonjour\n[\n {"id": "a@m", "scope": "user"}\n]\n'):
            with self.assertRaises(ValueError):
                plugins.list_plugins()
        with mock.patch("core.run_claude", return_value='bonjour\n[\n {"id": "a@m", "scope": "user"}\n]\nfin'):
            self.assertEqual(plugins.list_plugins()[0]["name"], "a")

    def test_update_goes_on_after_a_failure(self):
        with mock.patch("core.run_claude", side_effect=["", RuntimeError("non"), '{"updateOutcome":"updated"}',
                                                        '{"updateOutcome":"up_to_date"}']):
            self.assertEqual(plugins.update(["a@m", "b@m", "c@m"]), (["b"], ["a : non"]))

    def test_tokens(self):
        self.assertEqual(plugins.tokens("  Always-on:   ~1,578 tok   added"), 1578)
        self.assertIsNone(plugins.tokens("rien"))

    def test_timeout_hides_arguments(self):
        with mock.patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["SECRET"], 60)):
            with self.assertRaises(RuntimeError) as e:
                plugins.change("mcp", "add", "SECRET")
        self.assertNotIn("SECRET", str(e.exception))


if __name__ == "__main__":
    unittest.main()
