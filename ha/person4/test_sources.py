"""Check the flat checkout without modifying the developer's source tree."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import lab


class SourceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
             "-c", "commit.gpgsign=false", *args], cwd=self.root, text=True,
        ).strip()

    def test_source_commit_is_distinct_from_project_and_tree(self):
        src = self.root / "NFs/amf"
        src.mkdir(parents=True)
        (src / "go.mod").write_text("module amf\n")
        (src / ".gitignore").write_text("ignored\n")
        self.git("add", "NFs")
        tree = self.git("write-tree", "--prefix=NFs/amf/")
        pin = "a" * 40
        (self.root / "SOURCES.lock").write_text(f"NFs/amf {pin} {tree} https://example.org/amf.git\n")
        self.git("add", "SOURCES.lock")
        self.git("commit", "-qm", "source")
        with patch.object(lab, "NF", ("amf",)):
            self.assertEqual(lab.project_pins(self.root), {"amf": pin})
            (src / "ignored").touch()
            with self.assertRaisesRegex(RuntimeError, "Modified"):
                lab.project_pins(self.root)
            (src / "ignored").unlink()
            (src / "go.mod").write_text("module other\n")
            with self.assertRaisesRegex(RuntimeError, "Modified"):
                lab.project_pins(self.root)
            self.git("commit", "-qam", "changed without updating source record")
            with self.assertRaisesRegex(RuntimeError, "Unexpected NF tree"):
                lab.project_pins(self.root)

    def test_chf_patch_applies_and_reverts_in_project(self):
        for directory in ("NFs/chf", "ha/contributions"):
            shutil.copytree(lab.ROOT / directory, self.root / directory)
        self.git("add", "-f", "NFs/chf")
        self.git("commit", "-qm", "CHF")
        target = self.root / "NFs/chf/internal/cgf/cgf.go"
        original = target.read_bytes()
        with patch.object(lab, "ROOT", self.root):
            lab.apply_chf()
            self.assertNotEqual(original, target.read_bytes())
            lab.apply_chf(reverse=True)
        self.assertEqual(self.git("status", "--porcelain", "--", "NFs/chf"), "")
