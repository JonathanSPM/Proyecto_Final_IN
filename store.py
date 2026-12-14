
import sqlite3
import csv
import math

from datetime import datetime, timedelta
from pathlib import Path


class Store:

    def __init__(self, path=None):

        self.db = sqlite3.connect(
            path or Path(__file__).with_name(
                "parking.db"
            )
        )

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS visits(
                id INTEGER PRIMARY KEY,
                plate TEXT NOT NULL,
                entered TEXT NOT NULL,
                exited TEXT,
                amount REAL NOT NULL DEFAULT 0,
                UNIQUE(plate, entered)
            )
        """)

        self.db.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            active_plate ON visits(plate)
            WHERE exited IS NULL
        """)

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS settings(
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS birmingham(
                measured TEXT PRIMARY KEY,
                occupied INTEGER,
                capacity INTEGER
            )
        """)

        self.db.executemany(
            "INSERT OR IGNORE INTO settings VALUES(?,?)",
            [
                ("capacity", "50"),
                ("rate", "15")
            ]
        )

        self.db.commit()

    def import_birmingham(self, path):

        records = []

        with open(
            path,
            encoding="utf-8-sig",
            newline=""
        ) as f:

            for r in csv.DictReader(f):

                if r["SystemCodeNumber"] != "BHMBCCMKT01":
                    continue

                t = datetime.fromisoformat(
                    r["LastUpdated"]
                )

                cap = int(r["Capacity"])
                n = int(r["Occupancy"])

                if cap > 0 and 0 <= n <= cap:

                    records.append(
                        (t.isoformat(), n, cap)
                    )

        if not records:
            raise ValueError(
                "No hay mediciones válidas."
            )

        with self.db:

            before = self.db.total_changes

            self.db.executemany("""
                INSERT OR IGNORE INTO birmingham
                VALUES(?,?,?)
            """, records)

            return self.db.total_changes - before

    def reference_samples(self):

        return [
            (
                datetime.fromisoformat(t),
                n,
                level(n, c)
            )
            for t, n, c in self.db.execute("""
                SELECT measured, occupied, capacity
                FROM birmingham
                ORDER BY measured
            """)
        ]

    def setting(self, key):

        return float(
            self.db.execute(
                "SELECT value FROM settings WHERE key=?",
                (key,)
            ).fetchone()[0]
        )

    def rows(self):

        return self.db.execute("""
            SELECT plate, entered, exited, amount
            FROM visits
            ORDER BY entered DESC
        """).fetchall()

    def active(self):

        return self.db.execute("""
            SELECT COUNT(*)
            FROM visits
            WHERE exited IS NULL
        """).fetchone()[0]

    def enter(self, plate):

        plate = plate.strip().upper()

        if not plate:
            raise ValueError(
                "Escribe una placa o identificador."
            )

        if self.active() >= self.setting("capacity"):
            raise ValueError(
                "Estacionamiento lleno."
            )

        with self.db:

            self.db.execute("""
                INSERT INTO visits(plate, entered)
                VALUES(?,?)
            """, (
                plate,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            ))

    def exit(self, plate):

        plate = plate.strip().upper()

        row = self.db.execute("""
            SELECT id, entered
            FROM visits
            WHERE plate=? AND exited IS NULL
        """, (plate,)).fetchone()

        if not row:

            raise ValueError(
                "No existe una entrada activa para esa placa."
            )

        now = datetime.now()

        hours = (
            now - datetime.fromisoformat(row[1])
        ).total_seconds() / 3600

        amount = max(
            1,
            math.ceil(hours)
        ) * self.setting("rate")

        with self.db:

            self.db.execute("""
                UPDATE visits
                SET exited=?, amount=?
                WHERE id=?
            """, (
                now.isoformat(timespec="seconds"),
                amount,
                row[0]
            ))

        return amount

    def configure(self, capacity, rate):

        capacity = int(capacity)
        rate = float(rate)

        if (
            capacity < max(1, self.active())
            or not math.isfinite(rate)
            or rate <= 0
        ):

            raise ValueError(
                "Capacidad o tarifa inválida."
            )

        with self.db:

            self.db.executemany("""
                UPDATE settings
                SET value=?
                WHERE key=?
            """, [
                (str(capacity), "capacity"),
                (str(rate), "rate")
            ])

    def import_csv(self, path):

        count = 0

        with open(
            path,
            encoding="utf-8-sig",
            newline=""
        ) as f, self.db:

            for r in csv.DictReader(f):

                plate = r["placa"].strip().upper()

                start = datetime.fromisoformat(
                    r["entrada"]
                )

                end = datetime.fromisoformat(
                    r["salida"]
                )

                amount = float(r["importe"])

                if (
                    not plate
                    or start.tzinfo
                    or end.tzinfo
                    or end < start
                    or end > datetime.now()
                    or not math.isfinite(amount)
                    or amount < 0
                ):

                    raise ValueError(
                        "Registro histórico inválido."
                    )

                cur = self.db.execute("""
                    INSERT OR IGNORE INTO visits(
                        plate,
                        entered,
                        exited,
                        amount
                    )
                    VALUES(?,?,?,?)
                """, (
                    plate,
                    start.isoformat(timespec="seconds"),
                    end.isoformat(timespec="seconds"),
                    amount
                ))

                count += cur.rowcount

        return count

    def samples(self):

        rows = self.rows()

        if not rows:
            return []

        now = datetime.now()

        first = min(
            datetime.fromisoformat(r[1])
            for r in rows
        ).replace(
            minute=0,
            second=0,
            microsecond=0
        )

        first = max(
            first,
            now - timedelta(days=90)
        )

        first = first.replace(
            minute=0,
            second=0,
            microsecond=0
        )

        intervals = [
            (
                datetime.fromisoformat(r[1]),
                datetime.fromisoformat(r[2])
                if r[2] else now
            )
            for r in rows
        ]

        out = []

        t = first + timedelta(hours=1)

        cap = self.setting("capacity")

        while t <= now:

            n = sum(
                a <= t < b
                for a, b in intervals
            )

            out.append(
                (t, n, level(n, cap))
            )

            t += timedelta(hours=1)

        return out


def level(n, cap):

    percentage = n / cap

    if percentage < 0.4:
        return "Baja"

    if percentage < 0.8:
        return "Media"

    return "Alta"
