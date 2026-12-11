"""Task 7: read-only file tools, limited to folders listed in config."""
from pathlib import Path


class FileAccessError(Exception):
    pass


class Files:
    def __init__(self, allowed_folders, max_chars=4000, max_entries=50):
        self.roots = [Path(p).resolve() for p in allowed_folders]
        self.max_chars, self.max_entries = max_chars, max_entries

    def _safe(self, path):
        p = Path(path).resolve()  # resolves '..' and symlinks
        for r in self.roots:
            if p == r or r in p.parents:
                return p
        raise FileAccessError("That path is outside the folders Jarvis is allowed to use.")

    def list_dir(self, path):
        p = self._safe(path)
        if not p.is_dir():
            raise FileAccessError("Not a folder.")
        names = sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir())
        return names[: self.max_entries]

    def read_text(self, path):
        p = self._safe(path)
        if not p.is_file():
            raise FileAccessError("Not a file.")
        data = p.read_text(encoding="utf-8", errors="replace")
        return data[: self.max_chars] + ("\n[truncated]" if len(data) > self.max_chars else "")
