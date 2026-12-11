import tempfile
from pathlib import Path
from git import Repo

SKIP = {"venv", ".venv", "tests", "migrations", "node_modules"}

def clone(url):
    if not url.startswith("https://github.com/"):
        raise ValueError("Use an https://github.com/ link")
    folder = tempfile.mkdtemp()
    Repo.clone_from(url, folder)   # full history, needed for blame
    return folder

def python_files(folder):
    for path in Path(folder).rglob("*.py"):
        rel = path.relative_to(folder)
        if not path.is_symlink() and not SKIP.intersection(rel.parts):
            yield rel.as_posix()