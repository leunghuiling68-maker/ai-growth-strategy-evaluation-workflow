"""
User memory layer: CSV profiles -> text memories in SQLite with time-decay strength.
"""

from __future__ import annotations

import math
import sqlite3
from pathlib import Path

import pandas as pd

DB_NAME = "ai_workflow.db"
TABLE_NAME = "user_memory"
CSV_NAME = "user_personalized_features.csv"

MEMORY_FIELDS = [
    "User_ID",
    "Age",
    "Income",
    "Last_Login_Days_Ago",
    "Purchase_Frequency",
    "Average_Order_Value",
    "Total_Spending",
    "Product_Category_Preference",
]

DEFAULT_HALF_LIFE_DAYS = 30.0


def project_root() -> Path:
    return Path(__file__).resolve().parent


def db_path(root: Path | None = None) -> Path:
    return (root or project_root()) / DB_NAME


def csv_path(root: Path | None = None) -> Path:
    return (root or project_root()) / CSV_NAME


def compute_memory_strength(
    last_login_days_ago: float,
    half_life_days: float = DEFAULT_HALF_LIFE_DAYS,
) -> float:
    """
    Time-decay strength from recency of last login.

    Uses exponential decay: strength halves every ``half_life_days``.
    Recent logins (0 days) -> 1.0; older logins approach 0.
    """
    days = max(0.0, float(last_login_days_ago))
    if half_life_days <= 0:
        return 0.0
    decay = math.exp(-math.log(2) * days / half_life_days)
    return round(min(1.0, max(0.0, decay)), 4)


def build_memory_text(row: pd.Series) -> str:
    """Convert one CSV user row into a compact natural-language memory snippet."""
    user_id = row["User_ID"]
    return (
        f"User {user_id}: age {int(row['Age'])}, income {int(row['Income'])}, "
        f"last login {int(row['Last_Login_Days_Ago'])} days ago, "
        f"purchase frequency {int(row['Purchase_Frequency'])}, "
        f"average order value {int(row['Average_Order_Value'])}, "
        f"total spending {int(row['Total_Spending'])}, "
        f"prefers {row['Product_Category_Preference']} category."
    )


def init_db(connection: sqlite3.Connection) -> None:
    """Create the user_memory table if it does not exist."""
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            user_id TEXT PRIMARY KEY,
            memory_text TEXT NOT NULL,
            memory_strength REAL NOT NULL,
            last_login_days_ago INTEGER NOT NULL
        )
        """
    )
    connection.commit()


def upsert_user_memory(
    connection: sqlite3.Connection,
    user_id: str,
    memory_text: str,
    memory_strength: float,
    last_login_days_ago: int,
) -> None:
    """Insert or replace one user memory record."""
    connection.execute(
        f"""
        INSERT INTO {TABLE_NAME} (
            user_id, memory_text, memory_strength, last_login_days_ago
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            memory_text = excluded.memory_text,
            memory_strength = excluded.memory_strength,
            last_login_days_ago = excluded.last_login_days_ago
        """,
        (user_id, memory_text, memory_strength, last_login_days_ago),
    )


def load_user_memories_from_csv(
    csv_file: Path | str | None = None,
    database: Path | str | None = None,
) -> int:
    """
    Read user_personalized_features.csv and persist all rows into SQLite.

    Returns the number of users written.
    """
    path = Path(csv_file) if csv_file else csv_path()
    db = Path(database) if database else db_path()

    df = pd.read_csv(path)
    missing = [col for col in MEMORY_FIELDS if col not in df.columns]
    if missing:
        raise ValueError(f"CSV missing required columns: {missing}")

    df = df[MEMORY_FIELDS].drop_duplicates(subset=["User_ID"], keep="last")

    with sqlite3.connect(db) as conn:
        init_db(conn)
        for _, row in df.iterrows():
            last_login = int(row["Last_Login_Days_Ago"])
            upsert_user_memory(
                conn,
                str(row["User_ID"]),
                build_memory_text(row),
                compute_memory_strength(last_login),
                last_login,
            )
        conn.commit()

    return len(df)


def fetch_user_memory_row(
    user_id: str,
    database: Path | str | None = None,
) -> tuple[str, float, int] | None:
    """Return (memory_text, memory_strength, last_login_days_ago) or None."""
    db = Path(database) if database else db_path()
    with sqlite3.connect(db) as conn:
        init_db(conn)
        row = conn.execute(
            f"""
            SELECT memory_text, memory_strength, last_login_days_ago
            FROM {TABLE_NAME}
            WHERE user_id = ?
            """,
            (str(user_id),),
        ).fetchone()
    if row is None:
        return None
    return row[0], float(row[1]), int(row[2])


def format_user_memory_block(
    user_id: str,
    memory_text: str,
    memory_strength: float,
    last_login_days_ago: int,
) -> str:
    """Wrap memory fields in the required <User_Memory> output tags."""
    return (
        "<User_Memory>\n"
        f"User_ID: {user_id}\n"
        f"Memory_Strength: {memory_strength}\n"
        f"Last_Login_Days_Ago: {last_login_days_ago}\n"
        f"{memory_text}\n"
        "</User_Memory>"
    )


def get_user_memory(
    user_id: str,
    database: Path | str | None = None,
) -> str | None:
    """
    Load memory for one user and return tagged text for LLM / workflow injection.

    Returns None if the user_id is not found.
    """
    record = fetch_user_memory_row(user_id, database=database)
    if record is None:
        return None
    memory_text, strength, last_login = record
    return format_user_memory_block(user_id, memory_text, strength, last_login)


def _run_self_test() -> None:
    root = project_root()
    path = csv_path(root)
    db = db_path(root)

    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")

    count = load_user_memories_from_csv(path, db)
    print(f"Loaded {count} user memories into {db.name}")

    sample_id = "#1"
    block = get_user_memory(sample_id, database=db)
    if block is None:
        raise RuntimeError(f"No memory found for {sample_id}")

    print("\n--- Sample retrieval ---")
    print(block)

    missing = get_user_memory("__nonexistent__", database=db)
    print(f"\nMissing user lookup: {missing!r}")


if __name__ == "__main__":
    _run_self_test()
