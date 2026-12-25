"""Check local secret values and high-confidence patterns in every reachable commit."""

from pathlib import Path
import re, subprocess, sys


def git(*args):
    return subprocess.check_output(["git", *args])


private = []
for path in [Path(".env"), Path(".local/dbpw"), *Path(".local").glob("*-access.txt")]:
    if path.exists():
        for line in path.read_bytes().splitlines():
            if path.name == ".env" and line.partition(b"=")[0] in {
                b"GEMINI_MODEL",
                b"GEMINI_BACKUP_MODEL",
                b"GROQ_MODEL",
                b"OPENAI_MODEL",
                b"OPENROUTER_MODEL",
                b"OPENROUTER_BASE_URL",
                b"LLM_PROFILES",
            }:
                continue
            value = line.split(b"=", 1)[-1].strip()
            if len(value) > 15:
                private.append(value)
patterns = rb"(?:-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|gsk_[A-Za-z0-9]{30,}|gh[pousr]_[a-zA-Z0-9]{30,}|sk-[A-Za-z0-9_-]{35,}|AQ\.[A-Za-z0-9_-]{40,}|AIza[0-9A-Za-z_-]{35}|postgres(?:ql)?(?:\+psycopg)?://[^:/\s]+:[^@\s]+@)"
files = {}
for line in git("rev-list", "--objects", "--all").splitlines():
    if b" " in line:
        sha, file = line.split(b" ", 1)
        if file.endswith(
            (b".db", b".jsonl", b".env", b".env.local")
        ) or file.startswith(b".local/"):
            sys.exit("Review required for " + str(file))
        files[sha] = file
import io

stream = io.BytesIO(
    subprocess.check_output(
        ["git", "cat-file", "--batch"], input=b"".join(k + b"\n" for k in files)
    )
)
count = 0
for sha, file in files.items():
    key, kind, size = stream.readline().split()
    content = stream.read(int(size))
    if key != sha or stream.read(1) != b"\n":
        sys.exit("Incomplete history scan")
    if kind == b"blob":
        count += 1
        if re.search(patterns, content) or any(v in content for v in private):
            sys.exit("Review required for " + str(file))
print("Secret check passed", count, "blobs")
