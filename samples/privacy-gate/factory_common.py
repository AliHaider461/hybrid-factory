"""Shared helpers for the factory scripts."""
import os, re, sys
from pathlib import Path

# Single definition of the lane's allowed tools (mirrors templates/lane.md).
ALLOWED_TOOLS = ("Read,Write,Edit,Glob,Grep,Bash(python3:*),Bash(pytest:*),Bash(npm:*),"
                 "Bash(git status),Bash(git diff:*)")

KINDS = ("feature", "bugfix", "refactor", "docs", "infra", "automation", "agentic", "ship", "other")

DRIVER_MODELS = {"main": "factory-fast", "specialist": "factory-specialist", "native": "factory-agent"}

_DATA_CLIENT = re.compile(r"^\s*[-*]?\s*data\s*:\s*[\"']?client\b", re.I | re.M)


def client_reason(repo, text=""):
    """Why this work is client data, or None. Explicit rules only, no keyword guessing:
    'tag' ([client-data] in text), 'agents-md' (data: client), 'path' (repo or a parent is
    listed in $CLIENT_PATHS_FILE, default ~/factory/client-paths.txt)."""
    if "[client-data]" in text.lower():
        return "tag"
    repo = Path(repo).resolve()
    agents = repo / "AGENTS.md"
    if agents.exists() and _DATA_CLIENT.search(agents.read_text()):
        return "agents-md"
    listing = Path(os.environ.get("CLIENT_PATHS_FILE") or Path.home() / "factory/client-paths.txt")
    if listing.exists():
        for line in listing.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                p = Path(line).expanduser().resolve()
                if repo == p or p in repo.parents:
                    return "path"
    return None


def is_client_data(repo, text):
    return client_reason(repo, text) is not None


def paths_overlap(a, b):
    """True if path a equals b or one contains the other (component compare, ./ and trailing / ignored)."""
    pa, pb = [[c for c in x.split("/") if c not in ("", ".")] for x in (a, b)]
    n = min(len(pa), len(pb))
    return pa[:n] == pb[:n]


def slug(text):
    return re.sub(r"[^a-z0-9]", "-", text.lower())[:40].strip("-")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--is-client":
        sys.exit(0 if client_reason(sys.argv[2]) else 1)
    sys.exit("usage: factory_common.py --is-client DIR")


def read_index(path):
    """skills/INDEX.md -> {name: {"pack": ..., "when": ...}}; lines are `name · pack · when to use`."""
    path = Path(path)
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        parts = [p.strip() for p in line.split("·", 2)]
        if len(parts) == 3 and parts[0]:
            out[parts[0]] = {"pack": parts[1], "when": parts[2]}
    return out
