''''exec python3 -I "$0" "$@" # '''
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(sys.argv[0]).resolve().parent
plugin = here.parent.parent
apps = plugin / "tests" / "fixtures"
shutil.copytree(apps / "node_modules", "node_modules", dirs_exist_ok=True)
shutil.copytree(apps / "docs-orders", ".", dirs_exist_ok=True)
shutil.copytree(apps / "pages-other-use", ".", dirs_exist_ok=True)
shutil.copytree(apps / "docs-site-source", ".", dirs_exist_ok=True)
Path("ui_docs").symlink_to(plugin / "src" / "ui_docs")
Path(".gitignore").write_text("node_modules/\nweb/dist/\n", encoding="utf-8")
subprocess.run(["git", "init", "-q", "."], check=True)
subprocess.run(["git", "add", "."], check=True)
who = ["-c", "user.name=eval", "-c", "user.email=eval@localhost", "-c", "commit.gpgsign=false"]
subprocess.run(["git", *who, "commit", "-q", "-m", "chore: start"], check=True)
remote = (apps / "git-remotes.txt").read_text(encoding="utf-8").split()[0]
subprocess.run(["git", "remote", "add", "origin", remote], check=True)
done = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], check=True, capture_output=True, text=True)
head = done.stdout.strip()
for page in Path("web/dist").rglob("*.html"):
    page.write_text(page.read_text(encoding="utf-8").replace("a1b2c3d", head), encoding="utf-8")
