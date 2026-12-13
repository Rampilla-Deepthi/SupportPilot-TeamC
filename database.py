from datetime import datetime
from pathlib import Path
import sqlite3

DATABASE_PATH = Path(__file__).resolve().parent / "supportpilot.db"

STATUS_MAP = {
    "open": "Open",
    "in progress": "In Progress",
    "in_progress": "In Progress",
    "resolved": "Resolved",
    "escalated": "Escalated",
}

ALLOWED_STATUSES = set(STATUS_MAP.values())


def get_connection(db_path: Path = DATABASE_PATH) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path, timeout=10.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 5000")
    return connection


def initialize_database(db_path: Path = DATABASE_PATH) -> None:
    db_path = Path(db_path)
    if db_path.parent and str(db_path.parent) != ".":
        db_path.parent.mkdir(parents=True, exist_ok=True)

    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL,
                confidence REAL NOT NULL,
                status TEXT NOT NULL,
                requires_human_review INTEGER NOT NULL,
                severity TEXT,
                priority TEXT,
                ticket_status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL,
                workflow_confidence REAL,
                workflow_status TEXT,
                diagnosis TEXT,
                knowledge_article TEXT,
                resolution_steps TEXT,
                jira_key TEXT,
                jira_url TEXT,
                jira_message TEXT,
                email_status TEXT,
                email_message TEXT
            )
        """)

        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(tickets)").fetchall()
        }

        if "severity" not in columns:
            connection.execute("ALTER TABLE tickets ADD COLUMN severity TEXT")

        if "priority" not in columns:
            connection.execute("ALTER TABLE tickets ADD COLUMN priority TEXT")

        if "ticket_status" not in columns:
            connection.execute(
                "ALTER TABLE tickets ADD COLUMN ticket_status TEXT NOT NULL DEFAULT 'Open'"
            )

        milestone_columns = {
            "workflow_confidence": "REAL", "workflow_status": "TEXT",
            "diagnosis": "TEXT", "knowledge_article": "TEXT",
            "resolution_steps": "TEXT", "jira_key": "TEXT", "jira_url": "TEXT",
            "jira_message": "TEXT", "email_status": "TEXT", "email_message": "TEXT"
        }
        for column, data_type in milestone_columns.items():
            if column not in columns:
                connection.execute(f"ALTER TABLE tickets ADD COLUMN {column} {data_type}")


def save_ticket(result: dict, db_path: Path = DATABASE_PATH) -> int:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    initial_ticket_status = normalize_status(result.get("ticket_status", "Open")) or "Open"

    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            INSERT INTO tickets (
                complaint,
                category,
                confidence,
                status,
                requires_human_review,
                severity,
                priority,
                ticket_status,
                created_at,
                workflow_confidence,
                workflow_status,
                diagnosis,
                knowledge_article,
                resolution_steps,
                jira_key,
                jira_url,
                jira_message,
                email_status,
                email_message
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            result["complaint"],
            result["category"],
            float(result["confidence"]),
            result["status"],
            int(bool(result["requires_human_review"])),
            result.get("severity"),
            result.get("priority"),
            initial_ticket_status,
            created_at,
            result.get("workflow_confidence"),
            result.get("workflow_status"),
            result.get("diagnosis"),
            result.get("knowledge_article"),
            result.get("resolution_steps"),
            result.get("jira_key"),
            result.get("jira_url"),
            result.get("jira_message"),
            result.get("email_status"),
            result.get("email_message"),
        ))
        return int(cursor.lastrowid)


def normalize_status(status: str | None) -> str | None:
    if not isinstance(status, str):
        return None
    cleaned = status.strip().lower()
    return STATUS_MAP.get(cleaned)


def get_dashboard_stats(db_path: Path = DATABASE_PATH) -> dict:
    with get_connection(db_path) as connection:
        summary_row = connection.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN requires_human_review = 0 THEN 1 ELSE 0 END), 0) AS auto_classified,
                COALESCE(SUM(CASE WHEN requires_human_review = 1 THEN 1 ELSE 0 END), 0) AS human_review,
                COALESCE(SUM(CASE WHEN priority = 'P1' THEN 1 ELSE 0 END), 0) AS critical_tickets,
                COALESCE(SUM(CASE WHEN priority = 'P2' THEN 1 ELSE 0 END), 0) AS high_priority_tickets,
                COALESCE(SUM(CASE WHEN ticket_status = 'Open' THEN 1 ELSE 0 END), 0) AS open_count,
                COALESCE(SUM(CASE WHEN ticket_status = 'In Progress' THEN 1 ELSE 0 END), 0) AS progress_count,
                COALESCE(SUM(CASE WHEN ticket_status = 'Resolved' THEN 1 ELSE 0 END), 0) AS resolved_count,
                COALESCE(SUM(CASE WHEN ticket_status = 'Escalated' THEN 1 ELSE 0 END), 0) AS escalated_count
            FROM tickets
        """).fetchone()

        category_counts = connection.execute("""
            SELECT category, COUNT(*) AS count
            FROM tickets
            GROUP BY category
            ORDER BY count DESC, category ASC
        """).fetchall()

        severity_counts = connection.execute("""
            SELECT severity, COUNT(*) AS count
            FROM tickets
            WHERE severity IS NOT NULL AND TRIM(severity) != ''
            GROUP BY severity
            ORDER BY
                CASE severity
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                    ELSE 5
                END
        """).fetchall()

        recent_tickets = connection.execute("""
            SELECT *
            FROM tickets
            ORDER BY id DESC
        """).fetchall()

    ticket_status_counts = [
        {"status": "Open", "count": int(summary_row["open_count"])},
        {"status": "In Progress", "count": int(summary_row["progress_count"])},
        {"status": "Resolved", "count": int(summary_row["resolved_count"])},
        {"status": "Escalated", "count": int(summary_row["escalated_count"])},
    ]

    return {
        "total": int(summary_row["total"]),
        "auto_classified": int(summary_row["auto_classified"]),
        "human_review": int(summary_row["human_review"]),
        "critical_tickets": int(summary_row["critical_tickets"]),
        "high_priority_tickets": int(summary_row["high_priority_tickets"]),
        "category_counts": [dict(row) for row in category_counts],
        "severity_counts": [dict(row) for row in severity_counts],
        "recent_tickets": [dict(row) for row in recent_tickets],
        "ticket_status_counts": ticket_status_counts,
    }


def get_ticket_by_id(ticket_id: int, db_path: Path = DATABASE_PATH) -> dict | None:
    with get_connection(db_path) as connection:
        ticket = connection.execute("""
            SELECT *
            FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

    return dict(ticket) if ticket is not None else None


def update_ticket_status(ticket_id: int, new_status: str, db_path: Path = DATABASE_PATH) -> bool:
    canonical_status = normalize_status(new_status)
    if canonical_status is None:
        return False

    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            UPDATE tickets
            SET ticket_status = ?
            WHERE id = ?
        """, (canonical_status, ticket_id))
        return cursor.rowcount > 0