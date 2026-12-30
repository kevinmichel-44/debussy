import os
import subprocess
import tempfile
import unittest

import system


class Process(unittest.TestCase):
    def test_parent_and_folder(self):
        folder = os.path.realpath(tempfile.mkdtemp(suffix="é"))
        p = subprocess.Popen(["sleep", "30"], cwd=folder)
        self.addCleanup(lambda: (p.kill(), p.wait()))
        self.assertEqual(system.parent_pid(p.pid), os.getpid())
        self.assertEqual(system.cwd(p.pid), folder)
        self.assertIn(folder, system.cwds())

    def test_dead(self):
        p = subprocess.Popen(["true"])
        p.wait()
        for pid in (p.pid, None, 2**22 + 5):
            self.assertEqual((system.parent_pid(pid), system.cwd(pid), system.alive({"pid": pid})), (0, "", False))


if __name__ == "__main__":
    unittest.main()
