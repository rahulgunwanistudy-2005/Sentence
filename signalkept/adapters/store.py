import json
import sqlite3
import time
from dataclasses import asdict, replace
from pathlib import Path

from signalkept.application.rescue import Row, Snapshot
from signalkept.engine.rank import Judgment

TTL = 86_400.0


class SQLiteRescues:
    def __init__(self, path: str) -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode=WAL;
            PRAGMA secure_delete=ON;
            PRAGMA busy_timeout=3000;
            CREATE TABLE IF NOT EXISTS rescue (
                id TEXT PRIMARY KEY, until REAL NOT NULL, snapshot TEXT NOT NULL,
                rows TEXT DEFAULT '[]', version INTEGER DEFAULT 1, inbox TEXT UNIQUE,
                request_key TEXT UNIQUE, digest TEXT
            );
            CREATE INDEX IF NOT EXISTS rescue_expiry ON rescue(until);
            CREATE TABLE IF NOT EXISTS decision (
                id TEXT PRIMARY KEY, until REAL NOT NULL, result TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS notice (
                id TEXT PRIMARY KEY, until REAL NOT NULL, result TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS inbound (
                session TEXT NOT NULL, message TEXT NOT NULL, tries INTEGER NOT NULL DEFAULT 0,
                due REAL NOT NULL, PRIMARY KEY(session, message)
            );
        """)

    @staticmethod
    def _snapshot(raw: str) -> Snapshot:
        values = json.loads(raw)
        values["highlights"] = tuple(Row(**item) for item in values["highlights"])
        return Snapshot(**values)

    def create(
        self,
        session: str,
        snapshot: Snapshot,
        *,
        inbox: str | None = None,
        key: str | None = None,
        digest: str | None = None,
    ) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO rescue(id, until, snapshot, inbox, request_key, digest) "
                "VALUES(?, ?, ?, ?, ?, ?)",
                (session, time.time() + TTL, json.dumps(asdict(snapshot)), inbox, key, digest),
            )

    def by_key(self, key: str) -> tuple[str, str] | None:
        row = self.db.execute(
            "SELECT id, digest FROM rescue WHERE request_key=? AND until>?",
            (key, time.time()),
        ).fetchone()
        return (row["id"], row["digest"]) if row else None

    def by_inbox(self, inbox: str) -> str | None:
        row = self.db.execute(
            "SELECT id FROM rescue WHERE inbox=? AND until>?",
            (inbox, time.time()),
        ).fetchone()
        return str(row["id"]) if row else None

    def inbox(self, session: str) -> str | None:
        row = self.db.execute(
            "SELECT inbox FROM rescue WHERE id=? AND until>?",
            (session, time.time()),
        ).fetchone()
        return row["inbox"] if row else None

    def save(
        self,
        session: str,
        snapshot: Snapshot,
        result: tuple[Row, ...] | None = None,
        accepted: tuple[str, ...] = (),
    ) -> None:
        data = json.dumps(asdict(snapshot), ensure_ascii=False)
        with self.db:
            if result is None:
                self.db.execute(
                    "UPDATE rescue SET snapshot=?, version=version+1 WHERE id=?",
                    (data, session),
                )
            else:
                self.db.execute(
                    "UPDATE rescue SET snapshot=?, rows=?, version=version+1 WHERE id=?",
                    (
                        data,
                        json.dumps([asdict(item) for item in result], ensure_ascii=False),
                        session,
                    ),
                )

            if accepted:
                self.db.executemany(
                    "INSERT OR REPLACE INTO notice VALUES (?, ?, ?)",
                    [
                        (f"received:{session}:{message}", time.time() + TTL, '{"read":"true"}')
                        for message in accepted
                    ],
                )
                self.db.executemany(
                    "DELETE FROM inbound WHERE session=? AND message=?",
                    [(session, message) for message in accepted],
                )

    def register_inbound(self, session: str, message: str) -> None:
        if self.notice(f"received:{session}:{message}"):
            return
        with self.db:
            self.db.execute(
                "INSERT INTO inbound(session, message, due) VALUES (?, ?, ?) "
                "ON CONFLICT(session, message) DO UPDATE SET due=excluded.due, tries=0",
                (session, message, time.time()),
            )

    def due_inboxes(self) -> list[tuple[str, str, Snapshot]]:
        ready = self.db.execute(
            "SELECT DISTINCT rescue.id, rescue.inbox, rescue.snapshot FROM rescue "
            "JOIN inbound ON rescue.id=inbound.session "
            "WHERE inbound.due<=? AND inbound.tries<10 AND rescue.until>? LIMIT 12",
            (time.time(), time.time()),
        )
        return [(row["id"], row["inbox"], self._snapshot(row["snapshot"])) for row in ready]

    def defer_inbound(self, session: str) -> None:
        with self.db:
            self.db.execute(
                "UPDATE inbound SET tries=tries+1, due=?+min(600,15*(1<<tries)) WHERE session=?",
                (time.time(), session),
            )

    def get(self, session: str) -> tuple[int, Snapshot] | None:
        row = self.db.execute(
            "SELECT version, snapshot FROM rescue WHERE id=? AND until>?",
            (session, time.time()),
        ).fetchone()
        return (row["version"], self._snapshot(row["snapshot"])) if row else None

    def results(self, session: str) -> list[dict[str, str | None]] | None:
        row = self.db.execute(
            "SELECT rows FROM rescue WHERE id=? AND until>?",
            (session, time.time()),
        ).fetchone()
        return json.loads(row["rows"]) if row else None

    def cached(self, key: str) -> Judgment | None:
        row = self.db.execute(
            "SELECT result FROM decision WHERE id=? AND until>?",
            (key, time.time()),
        ).fetchone()
        return Judgment(**json.loads(row["result"])) if row else None

    def remember(self, key: str, judgment: Judgment) -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO decision VALUES (?, ?, ?)",
                (key, time.time() + TTL, json.dumps(asdict(judgment))),
            )

    def notice(self, key: str) -> dict[str, str] | None:
        row = self.db.execute(
            "SELECT result FROM notice WHERE id=? AND until>?",
            (key, time.time()),
        ).fetchone()
        return json.loads(row["result"]) if row else None

    def save_notice(self, key: str, notice: dict[str, str]) -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO notice VALUES (?, ?, ?)",
                (key, time.time() + TTL, json.dumps(notice)),
            )

    def expire(self) -> None:
        now = time.time()
        with self.db:
            self.db.execute("DELETE FROM rescue WHERE until<=?", (now,))
            self.db.execute("DELETE FROM decision WHERE until<=?", (now,))
            self.db.execute("DELETE FROM notice WHERE until<=?", (now,))
            self.db.execute("DELETE FROM inbound WHERE session NOT IN (SELECT id FROM rescue)")
        self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    def recover(self) -> None:
        for row in self.db.execute("SELECT id, snapshot FROM rescue WHERE until>?", (time.time(),)):
            snapshot = self._snapshot(row["snapshot"])
            if snapshot.phase in {"queued", "reading", "model"}:
                self.save(
                    row["id"],
                    replace(
                        snapshot,
                        phase="error",
                        problem="The service restarted. Please try again.",
                    ),
                )
