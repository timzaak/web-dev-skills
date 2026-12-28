"""Run exported helpers from the target project root or set AI_PROJECT_ROOT."""
import os
from pathlib import Path

REPO_ROOT = Path(os.environ.get("AI_PROJECT_ROOT") or Path.cwd()).resolve()
SCRIPTS_DIR = Path(__file__).resolve().parents[1]
LOG_DIR = REPO_ROOT / "log"
BACKEND_TEST_LOG = LOG_DIR / "backend-test.log"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
