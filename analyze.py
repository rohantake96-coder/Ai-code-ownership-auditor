from pathlib import Path
from git import Repo
import db, ingest, parser, ownership, risk

def analyze(url):
    folder = ingest.clone(url)
    repo = Repo(folder)
    rows = []
    for file in ingest.python_files(folder):
        for fn in parser.get_functions(Path(folder) / file):
            hist = ownership.history(repo, file, fn["start"], fn["end"])
            rows.append({**fn, **hist, "file": file, "risk": risk.risk(fn, hist)})
    return db.save_analysis(url, rows)