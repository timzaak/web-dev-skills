from __future__ import annotations

import importlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


class RepoRootResolutionTests(unittest.TestCase):
    """Resolution priority of scripts/lib/paths.py must stay client-neutral."""

    def test_claude_project_dir_is_ignored(self):
        from lib import paths

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": temp_dir}):
                module = importlib.reload(paths)
                self.assertNotEqual(
                    Path(temp_dir).resolve(),
                    module.REPO_ROOT,
                    "CLAUDE_PROJECT_DIR must not drive repo-root resolution",
                )

    def test_ai_project_root_override_is_honored(self):
        from lib import paths

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.dict(os.environ, {"AI_PROJECT_ROOT": temp_dir}):
                module = importlib.reload(paths)
                self.assertEqual(Path(temp_dir).resolve(), module.REPO_ROOT)

        importlib.reload(paths)  # restore module-level state for other tests


if __name__ == "__main__":
    unittest.main()
