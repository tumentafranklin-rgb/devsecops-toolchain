"""Record the fingerprint of every file in a folder, and find changes later."""

import hashlib
from pathlib import Path


def fingerprint(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def record(folder):
    """Return {file name: fingerprint} for every file in the folder."""
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")
    return {
        path.relative_to(folder).as_posix(): fingerprint(path)
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def compare(before, after):
    """Return a list of problems. An empty list means nothing changed."""
    problems = []
    for name in sorted(before.keys() | after.keys()):
        if name not in after:
            problems.append(f"REMOVED {name}")
        elif name not in before:
            problems.append(f"ADDED {name}")
        elif before[name] != after[name]:
            problems.append(f"CHANGED {name}")
    return problems
