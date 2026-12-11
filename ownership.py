import time
from collections import Counter

AI_TOOLS = ("claude", "copilot", "cursor", "chatgpt")

def history(repo, file, start, end):
    owners, total, recent, ai = Counter(), 0, 0, 0
    for commit, lines in repo.blame("HEAD", file, L=f"{start},{end}"):
        n = len(lines)
        total += n
        owners[commit.author.email] += n
        if time.time() - commit.committed_date < 90 * 86400:
            recent += n
        msg = commit.message.lower()
        if any("co-authored-by" in l and any(t in l for t in AI_TOOLS)
               for l in msg.splitlines()):
            ai += n
    email, count = owners.most_common(1)[0]
    return {"owner": email, "share": count / total,
            "recent": recent / total, "ai": ai / total}