from fnmatch import fnmatch
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]


def test_vercelignore_ships_every_app_file():
    # A pattern with no inner "/" matches that name at any depth (gitignore rules), so
    # "storage/" also dropped app/storage/ and production failed on import.
    # shortcut: anchored patterns ("/x/", "a/b") are not checked; they cannot reach app/ unless they name it.
    patterns = [line.strip() for line in (BACKEND / ".vercelignore").read_text().splitlines()]
    dropped = []
    for path in (BACKEND / "app").rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        parts = path.relative_to(BACKEND).parts
        for pattern in patterns:
            name = pattern.rstrip("/")
            if not name or name.startswith("#") or "/" in name:
                continue
            names = parts[:-1] if pattern.endswith("/") else parts
            if any(fnmatch(part, name) for part in names):
                dropped.append(f"{'/'.join(parts)} (by {pattern})")
    assert dropped == []
