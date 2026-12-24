''''exec python3 -I "$0" "$@" # '''
import shutil
import subprocess
import sys
from pathlib import Path

BASE = "shop-faults"
here = Path(sys.argv[0]).resolve().parent
plugin = here.parent.parent / "astro-kit"
apps = plugin / "tests" / "fixtures"
shutil.copytree(apps / "node_modules", "node_modules", dirs_exist_ok=True)
if BASE:
    shutil.copytree(apps / BASE, ".", dirs_exist_ok=True, ignore=shutil.ignore_patterns("tests", "stores.astro"))
if (here / "fixture").is_dir():
    shutil.copytree(here / "fixture", ".", dirs_exist_ok=True)
Path("ui_astro").symlink_to(plugin / "src" / "ui_astro")
subprocess.run(["git", "init", "-q", "."], check=True)
subprocess.run(["git", "add", "."], check=True)
subprocess.run(
    ["git", "-c", "user.name=eval", "-c", "user.email=eval@localhost", "commit", "-q", "-m", "chore: start"],
    check=True,
)
