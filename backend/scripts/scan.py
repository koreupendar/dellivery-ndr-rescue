"""Check local secret values and high-confidence patterns in every reachable commit."""

from pathlib import Path
import re, subprocess, sys


def git(*args):
    return subprocess.check_output(["git", *args])


private = []
for path in [Path(".env"), Path(".local/dbpw"), Path(".local/Judge-access.txt")]:
    if path.exists():
        for line in path.read_bytes().splitlines():
            value = line.split(b"=", 1)[-1].strip()
            if len(value) > 15:
                private.append(value)
patterns = rb"(?:-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{30,}|sk-[A-Za-z0-9_-]{35,}|AIza[0-9A-Za-z_-]{35}|postgres(?:ql)?(?:\+psycopg)?://[^:/\s]+:[^@\s]+@)"
seen = set()
for line in git("rev-list", "--objects", "--all").splitlines():
    if b" " not in line:
        continue
    sha, file = line.split(b" ", 1)
    if sha in seen or git("cat-file", "-t", sha).strip() != b"blob":
        continue
    seen.add(sha)
    content = git("cat-file", "blob", sha)
    if (
        re.search(patterns, content)
        or any(v in content for v in private)
        or file.endswith((b".db", b".jsonl", b".env", b".env.local"))
    ):
        sys.exit("Review required for " + str(file))
print("Secret check passed", len(seen), "blobs")
