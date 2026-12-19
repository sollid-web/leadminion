"""App-owned memory of listings already seen (SQLite). OpenMinion owns sessions; we own state."""
from __future__ import annotations

import sqlite3
from pathlib import Path


class SeenStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._c() as c:
            c.execute("CREATE TABLE IF NOT EXISTS seen (id TEXT PRIMARY KEY, poster_type TEXT NOT NULL)")

    def _c(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def new_ids(self, ids: list[str]) -> list[str]:
        with self._c() as c:
            known = {r[0] for r in c.execute("SELECT id FROM seen")}
        return [i for i in ids if i not in known]

    def mark(self, verdicts: dict[str, str]) -> None:
        with self._c() as c:
            c.executemany("INSERT OR REPLACE INTO seen VALUES (?, ?)", list(verdicts.items()))
