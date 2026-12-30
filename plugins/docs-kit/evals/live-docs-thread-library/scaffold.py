''''exec python3 -I "$0" "$@" # '''
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(sys.argv[0]).resolve().parent
plugin = here.parent.parent
apps = plugin / "tests" / "fixtures"
shutil.copytree(apps / "node_modules", "node_modules", dirs_exist_ok=True)
shutil.copytree(apps / "docs-library", ".", dirs_exist_ok=True)
Path("ui_docs").symlink_to(plugin / "src" / "ui_docs")
subprocess.run(["git", "init", "-q", "."], check=True)
subprocess.run(["git", "add", "."], check=True)
who = ["-c", "user.name=eval", "-c", "user.email=eval@localhost", "-c", "commit.gpgsign=false"]
subprocess.run(["git", *who, "commit", "-q", "-m", "chore: start"], check=True)
