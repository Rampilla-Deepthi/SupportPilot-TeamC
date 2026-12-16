import sqlite3
from datetime import datetime

DATABASE_PATH = "supportpilot.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection



def initialize_database():
    connection = get_connection()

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
            ticket_status TEXT DEFAULT 'Open',
            created_at TEXT NOT NULL
        )
    """)

    columns = [
        row["name"]
        for row in connection.execute("PRAGMA table_info(tickets)").fetchall()
    ]

    if "severity" not in columns:
        connection.execute("ALTER TABLE tickets ADD COLUMN severity TEXT")

    if "priority" not in columns:
        connection.execute("ALTER TABLE tickets ADD COLUMN priority TEXT")

    if "ticket_status" not in columns:
        connection.execute(
            "ALTER TABLE tickets ADD COLUMN ticket_status TEXT DEFAULT 'Open'"
        )

    # Customer information columns
    customer_columns = {
        "customer_name": "TEXT",
        "customer_phone": "TEXT",
        "customer_email": "TEXT",
        "service_type": "TEXT",
        "customer_location": "TEXT"
    }

    for column_name, column_type in customer_columns.items():
        if column_name not in columns:
            connection.execute(
                f"ALTER TABLE tickets ADD COLUMN {column_name} {column_type}"
            )

    connection.commit()
    connection.close()


def save_ticket(result, customer_details=None):
    connection = get_connection()

    if customer_details is None:
        customer_details = {}

    cursor = connection.execute("""
        INSERT INTO tickets (
            complaint,
            category,
            confidence,
            status,
            requires_human_review,
            severity,
            priority,
            customer_name,
            customer_phone,
            customer_email,
            service_type,
            customer_location,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        result["complaint"],
        result["category"],
        result["confidence"],
        result["status"],
        int(result["requires_human_review"]),
        result["severity"],
        result["priority"],
        customer_details.get("customer_name"),
        customer_details.get("customer_phone"),
        customer_details.get("customer_email"),
        customer_details.get("service_type"),
        customer_details.get("customer_location"),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    ticket_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return ticket_id


def get_dashboard_stats():
    connection = get_connection()

    total = connection.execute(
        "SELECT COUNT(*) FROM tickets"
    ).fetchone()[0]

    auto_classified = connection.execute("""
        SELECT COUNT(*) FROM tickets
        WHERE requires_human_review = 0
    """).fetchone()[0]

    human_review = connection.execute("""
        SELECT COUNT(*) FROM tickets
        WHERE requires_human_review = 1
    """).fetchone()[0]

    critical_tickets = connection.execute("""
        SELECT COUNT(*) FROM tickets
        WHERE priority = 'P1'
    """).fetchone()[0]

    high_priority_tickets = connection.execute("""
        SELECT COUNT(*) FROM tickets
        WHERE priority = 'P2'
    """).fetchone()[0]


    priority_row = connection.execute("""
        SELECT
            SUM(CASE WHEN priority = 'P1' THEN 1 ELSE 0 END) AS p1_count,
            SUM(CASE WHEN priority = 'P2' THEN 1 ELSE 0 END) AS p2_count,
            SUM(CASE WHEN priority = 'P3' THEN 1 ELSE 0 END) AS p3_count,
            SUM(CASE WHEN priority = 'P4' THEN 1 ELSE 0 END) AS p4_count
        FROM tickets
    """).fetchone()

    priority_counts = [
        {"priority": "P1", "count": priority_row["p1_count"] or 0},
        {"priority": "P2", "count": priority_row["p2_count"] or 0},
        {"priority": "P3", "count": priority_row["p3_count"] or 0},
        {"priority": "P4", "count": priority_row["p4_count"] or 0}
    ]


    category_counts = connection.execute("""
        SELECT category, COUNT(*) AS count
        FROM tickets
        GROUP BY category
        ORDER BY count DESC
    """).fetchall()

    severity_counts = connection.execute("""
        SELECT severity, COUNT(*) AS count
        FROM tickets
        WHERE severity IS NOT NULL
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

        # Daily ticket submission trend (last 7 days)
    ticket_trend = connection.execute("""
        SELECT
            DATE(created_at) AS ticket_date,
            COUNT(*) AS count
        FROM tickets
        WHERE DATE(created_at) >= DATE('now', '-6 days')
        GROUP BY DATE(created_at)
        ORDER BY ticket_date ASC
    """).fetchall()

    recent_tickets = connection.execute("""
    SELECT * FROM tickets
    ORDER BY id DESC
""").fetchall()
    status_cursor = connection.execute("""
            SELECT
                SUM(CASE WHEN ticket_status = 'Open' THEN 1 ELSE 0 END) AS open_count,
                SUM(CASE WHEN ticket_status = 'In Progress' THEN 1 ELSE 0 END) AS progress_count,
                SUM(CASE WHEN ticket_status = 'Resolved' THEN 1 ELSE 0 END) AS resolved_count,
                SUM(CASE WHEN ticket_status = 'Escalated' THEN 1 ELSE 0 END) AS escalated_count
            FROM tickets
        """)

    status_row = status_cursor.fetchone()

    ticket_status_counts = [
            {"status": "Open", "count": status_row["open_count"] or 0},
            {"status": "In Progress", "count": status_row["progress_count"] or 0},
            {"status": "Resolved", "count": status_row["resolved_count"] or 0},
            {"status": "Escalated", "count": status_row["escalated_count"] or 0}
        ]

    connection.close()




    return {
        "total": total,
        "auto_classified": auto_classified,
        "human_review": human_review,
        "critical_tickets": critical_tickets,
        "high_priority_tickets": high_priority_tickets,
        "category_counts": [dict(row) for row in category_counts],
        "severity_counts": [dict(row) for row in severity_counts],
        "priority_counts": priority_counts,
        "recent_tickets": [dict(row) for row in recent_tickets],
        "ticket_status_counts": ticket_status_counts,
        "ticket_trend": [dict(row) for row in ticket_trend],
    }

def get_ticket_by_id(ticket_id):
    connection = get_connection()

    ticket = connection.execute("""
        SELECT *
        FROM tickets
        WHERE id = ?
    """, (ticket_id,)).fetchone()

    connection.close()

    if ticket is None:
        return None

    return dict(ticket)

def update_ticket_status(ticket_id, new_status):
    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved",
        "Escalated"
    ]

    if new_status not in allowed_statuses:
        return False

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE tickets
        SET ticket_status = ?
        WHERE id = ?
    """, (new_status, ticket_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated
