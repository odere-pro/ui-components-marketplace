''''exec python3 -I "$0" "$@" # '''
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(sys.argv[0]).resolve().parent
plugin = here.parent.parent
apps = plugin / "tests" / "fixtures"
shutil.copytree(apps / "node_modules", "node_modules", dirs_exist_ok=True)
skip = shutil.ignore_patterns("dist", "data", "live-docs.toml")
shutil.copytree(apps / "docs-orders", ".", dirs_exist_ok=True, ignore=skip)
kit = Path("node_modules/@odere-pro")
for other in ("svelte", "react"):
    shutil.rmtree(kit / f"ui-components-kit-{other}")
facts = kit / "ui-components-kit-astro/dist/facts"
shutil.copy(here / "old" / "index.md", facts / "index.md")
index = (facts / "index.md").read_text(encoding="utf-8")
for path in [*facts.glob("*.md"), *facts.glob("patterns/*.md")]:
    if path.name != "index.md" and path.name not in index:
        path.unlink()
for path in [*kit.glob("*/package.json"), Path("web/package.json")]:
    path.write_text(path.read_text(encoding="utf-8").replace("1.0.0", "0.6.0"), encoding="utf-8")
Path("ui_docs").symlink_to(plugin / "src" / "ui_docs")
subprocess.run(["git", "init", "-q", "."], check=True)
subprocess.run(["git", "add", "."], check=True)
who = ["-c", "user.name=eval", "-c", "user.email=eval@localhost", "-c", "commit.gpgsign=false"]
subprocess.run(["git", *who, "commit", "-q", "-m", "chore: start"], check=True)
