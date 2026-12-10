import os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import factory_common as fc  # noqa: E402


class ClientRulesTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.repo = self.d / "proj"
        self.repo.mkdir()
        self.paths = self.d / "client-paths.txt"
        os.environ["CLIENT_PATHS_FILE"] = str(self.paths)
        self.addCleanup(os.environ.pop, "CLIENT_PATHS_FILE", None)

    def test_agents_md_rule(self):
        (self.repo / "AGENTS.md").write_text("# p\n\ndata: client\n")
        self.assertEqual(fc.client_reason(self.repo), "agents-md")

    def test_tag_rule(self):
        self.assertEqual(fc.client_reason(self.repo, "do it [Client-Data]"), "tag")

    def test_path_file_rule(self):
        self.paths.write_text("# comment\n%s\n" % self.d)  # a parent of the repo
        self.assertEqual(fc.client_reason(self.repo), "path")

    def test_no_keyword_guessing(self):
        (self.repo / "AGENTS.md").write_text("data: synthetic\n")
        self.assertIsNone(fc.client_reason(self.repo, "build a report with client data for Acme"))

    def test_missing_path_file_is_fine(self):
        self.assertFalse(self.paths.exists())
        self.assertIsNone(fc.client_reason(self.repo))

    def test_cli_is_client(self):
        (self.repo / "AGENTS.md").write_text("data: client\n")
        run = lambda: subprocess.run([sys.executable, str(ROOT / "factory_common.py"),
                                      "--is-client", str(self.repo)]).returncode
        self.assertEqual(run(), 0)
        (self.repo / "AGENTS.md").write_text("data: synthetic\n")
        self.assertEqual(run(), 1)


if __name__ == "__main__":
    unittest.main()
