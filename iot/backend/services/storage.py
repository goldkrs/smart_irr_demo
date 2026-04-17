import sqlite3
from datetime import datetime, timezone


class StorageService:
    def __init__(self, db_path):
        self.db_path = db_path
        self._initialize_database()

    def _get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_database(self):
        with self._get_connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sensor_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    soil REAL NOT NULL,
                    temperature REAL NOT NULL,
                    humidity REAL NOT NULL,
                    irrigation INTEGER NOT NULL,
                    pump_status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS system_state (
                    state_key TEXT PRIMARY KEY,
                    state_value TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    source TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT OR IGNORE INTO system_state (state_key, state_value, updated_at, source)
                VALUES ('pump_status', 'OFF', ?, 'system')
                """,
                (self._timestamp(),),
            )
            connection.execute(
                """
                INSERT OR IGNORE INTO system_state (state_key, state_value, updated_at, source)
                VALUES ('auto_irrigation', '1', ?, 'system')
                """,
                (self._timestamp(),),
            )

    def _timestamp(self):
        return datetime.now(timezone.utc).isoformat()

    def add_sensor_record(self, soil, temperature, humidity, irrigation, pump_status):
        created_at = self._timestamp()
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO sensor_records (soil, temperature, humidity, irrigation, pump_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (soil, temperature, humidity, irrigation, pump_status, created_at),
            )
            record_id = cursor.lastrowid

        return {
            "id": record_id,
            "soil": soil,
            "temperature": temperature,
            "humidity": humidity,
            "irrigation": irrigation,
            "pump_status": pump_status,
            "created_at": created_at,
        }

    def set_pump_state(self, state, source="manual"):
        with self._get_connection() as connection:
            connection.execute(
                """
                UPDATE system_state
                SET state_value = ?, updated_at = ?, source = ?
                WHERE state_key = 'pump_status'
                """,
                (state, self._timestamp(), source),
            )

    def get_pump_state(self):
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT state_value
                FROM system_state
                WHERE state_key = 'pump_status'
                """
            ).fetchone()

        return row["state_value"] if row else "OFF"

    def set_auto_irrigation(self, enabled):
        value = "1" if enabled else "0"
        with self._get_connection() as connection:
            connection.execute(
                """
                UPDATE system_state
                SET state_value = ?, updated_at = ?, source = 'manual'
                WHERE state_key = 'auto_irrigation'
                """,
                (value, self._timestamp()),
            )

    def get_auto_irrigation(self):
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT state_value
                FROM system_state
                WHERE state_key = 'auto_irrigation'
                """
            ).fetchone()

        return row["state_value"] == "1" if row else True

    def get_latest_record(self):
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, soil, temperature, humidity, irrigation, pump_status, created_at
                FROM sensor_records
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()

        return self._row_to_dict(row) if row else None

    def get_recent_records(self, limit=50):
        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, soil, temperature, humidity, irrigation, pump_status, created_at
                FROM sensor_records
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [self._row_to_dict(row) for row in rows]

    def _row_to_dict(self, row):
        if row is None:
            return None

        return {
            "id": row["id"],
            "soil": row["soil"],
            "temperature": row["temperature"],
            "humidity": row["humidity"],
            "irrigation": row["irrigation"],
            "pump_status": row["pump_status"],
            "created_at": row["created_at"],
        }
