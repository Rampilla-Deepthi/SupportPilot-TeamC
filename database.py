import sqlite3
from datetime import datetime, timedelta
from contextlib import contextmanager


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

DB_NAME = "supportpilot.db"


# =========================================================
# SLA CONFIGURATION (MINUTES)
# =========================================================

SLA_CONFIG = {
    "Critical": {
        "response": 15,
        "resolution": 60
    },
    "High": {
        "response": 30,
        "resolution": 240
    },
    "Medium": {
        "response": 120,
        "resolution": 480
    },
    "Low": {
        "response": 240,
        "resolution": 1440
    }
}


# =========================================================
# DATABASE CONNECTION
# =========================================================

@contextmanager
def get_connection():

    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# =========================================================
# DATETIME HELPER
# =========================================================

def current_timestamp():

    return datetime.now().isoformat(timespec="seconds")


def parse_datetime(value):

    if not value:
        return None

    try:
        return datetime.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


# =========================================================
# SLA DEADLINE GENERATION
# =========================================================

def get_sla_deadlines(priority, created_at=None):

    created = parse_datetime(created_at) or datetime.now()

    priority = str(priority or "Medium").title()

    config = SLA_CONFIG.get(
        priority,
        SLA_CONFIG["Medium"]
    )

    response_deadline = created + timedelta(
        minutes=config["response"]
    )

    resolution_deadline = created + timedelta(
        minutes=config["resolution"]
    )

    return {
        "first_response_due_at": response_deadline.isoformat(
            timespec="seconds"
        ),
        "resolution_due_at": resolution_deadline.isoformat(
            timespec="seconds"
        )
    }


# =========================================================
# SLA STATUS CALCULATION
# =========================================================

def calculate_sla_status(ticket, now=None):

    now = now or datetime.now()

    response_status = "Pending"
    resolution_status = "Pending"

    response_deadline = parse_datetime(
        ticket.get("first_response_due_at")
    )

    resolution_deadline = parse_datetime(
        ticket.get("resolution_due_at")
    )

    first_response = parse_datetime(
        ticket.get("first_response_at")
    )

    resolved_at = parse_datetime(
        ticket.get("resolved_at")
    )

    # FIRST RESPONSE SLA

    if first_response:

        if response_deadline:
            response_status = (
                "SLA Met"
                if first_response <= response_deadline
                else "SLA Breached"
            )
        else:
            response_status = "SLA Met"

    elif response_deadline:

        response_status = (
            "SLA Breached"
            if now > response_deadline
            else "Active"
        )

    # RESOLUTION SLA

    if resolved_at:

        if resolution_deadline:

            resolution_status = (
                "SLA Met"
                if resolved_at <= resolution_deadline
                else "SLA Breached"
            )

        else:
            resolution_status = "SLA Met"

    elif resolution_deadline:

        resolution_status = (
            "SLA Breached"
            if now > resolution_deadline
            else "Active"
        )

    # OVERALL SLA

    if (
        response_status == "SLA Breached"
        or resolution_status == "SLA Breached"
    ):
        overall_status = "SLA Breached"

    elif (
        response_status == "SLA Met"
        and resolution_status == "SLA Met"
    ):
        overall_status = "SLA Met"

    else:
        overall_status = "Active"

    return {
        "sla_status": overall_status,
        "sla_response_status": response_status,
        "sla_resolution_status": resolution_status
    }


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def initialize_database():

    with get_connection() as conn:

        # ---------------------------------------------
        # TICKETS TABLE
        # ---------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                complaint TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT 'General',
                priority TEXT NOT NULL DEFAULT 'Medium',
                confidence REAL DEFAULT 0,

                status TEXT DEFAULT 'Open',
                resolution TEXT,

                created_at TEXT NOT NULL,
                resolved_at TEXT,

                ai_resolved INTEGER DEFAULT 0,
                resolution_success INTEGER DEFAULT 0,

                customer_requested_human INTEGER DEFAULT 0,
                escalation_reason TEXT,

                attempts INTEGER DEFAULT 0,

                classification_correct INTEGER,
                kb_matched INTEGER,

                satisfaction_score REAL,

                response_time_seconds REAL,
                resolution_seconds REAL,

                first_response_due_at TEXT,
                resolution_due_at TEXT,
                first_response_at TEXT,

                sla_status TEXT DEFAULT 'Active',
                sla_response_status TEXT DEFAULT 'Active',
                sla_resolution_status TEXT DEFAULT 'Active'

            )
        """)

        # ---------------------------------------------
        # TICKET TABLE MIGRATION
        # ---------------------------------------------

        existing_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(tickets)"
            ).fetchall()
        }

        columns = {

            "complaint": "TEXT DEFAULT ''",
            "category": "TEXT DEFAULT 'General'",
            "priority": "TEXT DEFAULT 'Medium'",
            "confidence": "REAL DEFAULT 0",

            "status": "TEXT DEFAULT 'Open'",
            "resolution": "TEXT",

            "created_at": "TEXT",
            "resolved_at": "TEXT",

            "ai_resolved": "INTEGER DEFAULT 0",
            "resolution_success": "INTEGER DEFAULT 0",

            "customer_requested_human": "INTEGER DEFAULT 0",
            "escalation_reason": "TEXT",

            "attempts": "INTEGER DEFAULT 0",

            "classification_correct": "INTEGER",
            "kb_matched": "INTEGER",

            "satisfaction_score": "REAL",

            "response_time_seconds": "REAL",
            "resolution_seconds": "REAL",

            "first_response_due_at": "TEXT",
            "resolution_due_at": "TEXT",
            "first_response_at": "TEXT",

            "sla_status": "TEXT DEFAULT 'Active'",
            "sla_response_status": "TEXT DEFAULT 'Active'",
            "sla_resolution_status": "TEXT DEFAULT 'Active'"
        }

        for column, definition in columns.items():

            if column not in existing_columns:

                conn.execute(
                    f"ALTER TABLE tickets ADD COLUMN {column} {definition}"
                )

        # ---------------------------------------------
        # UPDATE OLD TICKET DATES
        # ---------------------------------------------

        now = current_timestamp()

        conn.execute("""
            UPDATE tickets
            SET created_at = ?
            WHERE created_at IS NULL
               OR created_at = ''
        """, (now,))

        # ---------------------------------------------
        # GENERATE OLD TICKET SLA DEADLINES
        # ---------------------------------------------

        rows = conn.execute("""
            SELECT *
            FROM tickets
            WHERE first_response_due_at IS NULL
               OR resolution_due_at IS NULL
        """).fetchall()

        for row in rows:

            deadlines = get_sla_deadlines(
                row["priority"],
                row["created_at"]
            )

            conn.execute("""
                UPDATE tickets

                SET first_response_due_at = COALESCE(
                    first_response_due_at, ?
                ),

                resolution_due_at = COALESCE(
                    resolution_due_at, ?
                )

                WHERE id = ?
            """, (
                deadlines["first_response_due_at"],
                deadlines["resolution_due_at"],
                row["id"]
            ))

        # ---------------------------------------------
        # USERS TABLE
        # ---------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                full_name TEXT NOT NULL,

                email TEXT NOT NULL COLLATE NOCASE UNIQUE,

                password_hash TEXT NOT NULL,

                role TEXT NOT NULL DEFAULT 'agent',

                created_at TEXT NOT NULL

            )
        """)

        # ---------------------------------------------
        # INDEXES
        # ---------------------------------------------

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_created_at
            ON tickets(created_at)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_status
            ON tickets(status)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_sla
            ON tickets(sla_status)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_email
            ON users(email)
        """)


# =========================================================
# SAVE TICKET
# =========================================================

def save_ticket(ticket_data, *args, **kwargs):

    if isinstance(ticket_data, dict):

        data = dict(ticket_data)

    else:

        data = {
            "complaint": ticket_data,
            "category": args[0] if len(args) > 0 else "General",
            "priority": args[1] if len(args) > 1 else "Medium",
            "confidence": args[2] if len(args) > 2 else 0
        }

    created_at = data.get("created_at") or current_timestamp()

    priority = str(
        data.get("priority", "Medium")
    ).title()

    deadlines = get_sla_deadlines(
        priority,
        created_at
    )

    fields = [

        "complaint",
        "category",
        "priority",
        "confidence",
        "status",
        "resolution",
        "created_at",
        "resolved_at",

        "ai_resolved",
        "resolution_success",
        "customer_requested_human",
        "escalation_reason",

        "attempts",

        "classification_correct",
        "kb_matched",
        "satisfaction_score",

        "response_time_seconds",
        "resolution_seconds",

        "first_response_due_at",
        "resolution_due_at",
        "first_response_at",

        "sla_status",
        "sla_response_status",
        "sla_resolution_status"
    ]

    values = [

        data.get("complaint", ""),
        data.get("category", "General"),
        priority,
        float(data.get("confidence", 0) or 0),
        data.get("status", "Open"),
        data.get("resolution"),
        created_at,
        data.get("resolved_at"),

        int(bool(data.get("ai_resolved", False))),
        int(bool(data.get("resolution_success", False))),
        int(bool(data.get("customer_requested_human", False))),
        data.get("escalation_reason"),

        int(data.get("attempts", 0) or 0),

        data.get("classification_correct"),
        data.get("kb_matched"),
        data.get("satisfaction_score"),

        data.get("response_time_seconds"),
        data.get("resolution_seconds"),

        deadlines["first_response_due_at"],
        deadlines["resolution_due_at"],
        data.get("first_response_at"),

        "Active",
        "Active",
        "Active"
    ]

    with get_connection() as conn:

        cursor = conn.execute(
            f"""
            INSERT INTO tickets ({','.join(fields)})
            VALUES ({','.join(['?'] * len(fields))})
            """,
            values
        )

        return cursor.lastrowid


# =========================================================
# REFRESH SLA STATUSES
# =========================================================

def refresh_sla_statuses():

    now = datetime.now()

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT *
            FROM tickets
        """).fetchall()

        for row in rows:

            ticket = dict(row)

            statuses = calculate_sla_status(
                ticket,
                now
            )

            conn.execute("""
                UPDATE tickets

                SET sla_status = ?,
                    sla_response_status = ?,
                    sla_resolution_status = ?

                WHERE id = ?
            """, (
                statuses["sla_status"],
                statuses["sla_response_status"],
                statuses["sla_resolution_status"],
                ticket["id"]
            ))


# =========================================================
# MARK FIRST RESPONSE
# =========================================================

def mark_first_response(ticket_id):

    now = current_timestamp()

    with get_connection() as conn:

        conn.execute("""
            UPDATE tickets

            SET first_response_at = COALESCE(
                first_response_at, ?
            )

            WHERE id = ?
        """, (now, ticket_id))

    refresh_sla_statuses()


# =========================================================
# SLA MONITORING DATA
# =========================================================

def get_sla_monitoring_data():

    refresh_sla_statuses()

    now = datetime.now()

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT *
            FROM tickets
            ORDER BY id DESC
        """).fetchall()

    tickets = []

    for row in rows:

        ticket = dict(row)

        ticket.update(
            calculate_sla_status(ticket, now)
        )

        ticket["response_remaining_seconds"] = None
        ticket["resolution_remaining_seconds"] = None

        response_deadline = parse_datetime(
            ticket.get("first_response_due_at")
        )

        resolution_deadline = parse_datetime(
            ticket.get("resolution_due_at")
        )

        if (
            response_deadline
            and not ticket.get("first_response_at")
        ):

            ticket["response_remaining_seconds"] = int(
                (response_deadline - now).total_seconds()
            )

        if (
            resolution_deadline
            and not ticket.get("resolved_at")
        ):

            ticket["resolution_remaining_seconds"] = int(
                (resolution_deadline - now).total_seconds()
            )

        tickets.append(ticket)

    return tickets


# =========================================================
# SLA STATISTICS
# =========================================================

def get_sla_stats():

    tickets = get_sla_monitoring_data()

    total = len(tickets)

    breached = sum(
        1 for ticket in tickets
        if ticket["sla_status"] == "SLA Breached"
    )

    met = sum(
        1 for ticket in tickets
        if ticket["sla_status"] == "SLA Met"
    )

    active = sum(
        1 for ticket in tickets
        if ticket["sla_status"] == "Active"
    )

    nearing_deadline = sum(
        1 for ticket in tickets
        if (
            ticket.get("resolution_remaining_seconds") is not None
            and 0 <= ticket["resolution_remaining_seconds"] <= 1800
        )
        or (
            ticket.get("response_remaining_seconds") is not None
            and 0 <= ticket["response_remaining_seconds"] <= 900
        )
    )

    return {

        "total_sla_tickets": total,
        "sla_met": met,
        "sla_breached": breached,
        "sla_active": active,
        "sla_nearing_deadline": nearing_deadline,

        "sla_compliance_rate": round(
            met * 100 / (met + breached), 1
        ) if (met + breached) else None
    }


# =========================================================
# GET ALL TICKETS
# =========================================================

def get_all_tickets():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT *
            FROM tickets
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


# =========================================================
# GET TICKET BY ID
# =========================================================

def get_ticket_by_id(ticket_id):

    with get_connection() as conn:

        row = conn.execute("""
            SELECT *
            FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

    return dict(row) if row else None


# =========================================================
# GET TICKET QUEUE
# =========================================================

def get_ticket_queue(period="all"):

    query = "SELECT * FROM tickets"
    params = []

    if period in ("24h", "48h", "7d"):

        hours = {
            "24h": 24,
            "48h": 48,
            "7d": 168
        }[period]

        cutoff = (
            datetime.now() - timedelta(hours=hours)
        ).isoformat(timespec="seconds")

        query += " WHERE created_at >= ?"

        params.append(cutoff)

    query += " ORDER BY id DESC"

    with get_connection() as conn:

        rows = conn.execute(
            query,
            params
        ).fetchall()

    return [dict(row) for row in rows]


# =========================================================
# AVERAGE HELPER
# =========================================================

def calculate_average(values):

    values = [
        float(value)
        for value in values
        if value is not None
    ]

    if not values:
        return None

    return round(
        sum(values) / len(values),
        2
    )


# =========================================================
# DASHBOARD STATISTICS
# =========================================================

def get_dashboard_stats():

    tickets = get_all_tickets()

    total = len(tickets)

    today = datetime.now().date().isoformat()

    total_today = sum(
        1 for ticket in tickets
        if str(ticket.get("created_at", ""))[:10] == today
    )

    ai_resolved = sum(
        1 for ticket in tickets
        if ticket.get("ai_resolved")
    )

    escalated = sum(
        1 for ticket in tickets
        if (
            str(ticket.get("status", "")).lower() == "escalated"
            or ticket.get("customer_requested_human")
            or ticket.get("escalation_reason")
        )
    )

    satisfaction = calculate_average([
        ticket.get("satisfaction_score")
        for ticket in tickets
    ])

    average_seconds = calculate_average([
        ticket.get("resolution_seconds")
        for ticket in tickets
    ])

    classification_values = [
        100 if ticket.get("classification_correct") else 0
        for ticket in tickets
        if ticket.get("classification_correct") is not None
    ]

    classification_accuracy = calculate_average(
        classification_values
    )

    successful = sum(
        1 for ticket in tickets
        if ticket.get("resolution_success")
    )

    resolution_attempts = sum(
        1 for ticket in tickets
        if (
            ticket.get("ai_resolved")
            or ticket.get("resolution_success")
        )
    )

    resolution_success_rate = (
        round(successful * 100 / resolution_attempts, 1)
        if resolution_attempts else None
    )

    kb_values = [
        100 if ticket.get("kb_matched") else 0
        for ticket in tickets
        if ticket.get("kb_matched") is not None
    ]

    kb_coverage = calculate_average(kb_values)

    response_time = calculate_average([
        ticket.get("response_time_seconds")
        for ticket in tickets
    ])

    return {

        "total_tickets": total,
        "total_tickets_today": total_today,
        "ai_resolved": ai_resolved,

        "ai_resolution_rate": round(
            ai_resolved * 100 / total, 1
        ) if total else 0,

        "escalated_tickets": escalated,

        "average_resolution_time": (
            f"{round(average_seconds / 3600, 1)}h"
            if average_seconds is not None
            else "N/A"
        ),

        "customer_satisfaction": satisfaction,

        "customer_satisfaction_display": (
            f"{satisfaction:.0f}%"
            if satisfaction is not None
            else "N/A"
        ),

        "classification_accuracy": classification_accuracy,
        "resolution_success_rate": resolution_success_rate,
        "knowledge_base_coverage": kb_coverage,
        "average_response_time": response_time
    }


# =========================================================
# ANALYTICS STATISTICS
# =========================================================

def get_analytics_stats():

    return get_dashboard_stats()


# =========================================================
# ESCALATED TICKETS
# =========================================================

def get_escalated_tickets():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT *
            FROM tickets

            WHERE LOWER(status) = 'escalated'
               OR customer_requested_human = 1
               OR (
                    escalation_reason IS NOT NULL
                    AND escalation_reason != ''
               )

            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


# =========================================================
# UPDATE TICKET STATUS
# =========================================================

def update_ticket_status(ticket_id, status):

    now = current_timestamp()

    with get_connection() as conn:

        if str(status).lower() == "resolved":

            conn.execute("""
                UPDATE tickets

                SET status = ?,
                    resolved_at = COALESCE(resolved_at, ?)

                WHERE id = ?
            """, (status, now, ticket_id))

        else:

            conn.execute("""
                UPDATE tickets

                SET status = ?,
                    resolved_at = NULL

                WHERE id = ?
            """, (status, ticket_id))

    refresh_sla_statuses()


# =========================================================
# UPDATE RESOLUTION DETAILS
# =========================================================

def update_resolution_details(
    ticket_id,
    resolution,
    success=True,
    response_time_seconds=None
):

    now = current_timestamp()

    with get_connection() as conn:

        row = conn.execute("""
            SELECT created_at, first_response_at
            FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

        seconds = None

        if row and row["created_at"]:

            created = parse_datetime(row["created_at"])
            current = parse_datetime(now)

            if created and current:

                seconds = max(
                    0,
                    (current - created).total_seconds()
                )

        conn.execute("""
            UPDATE tickets

            SET resolution = ?,
                ai_resolved = 1,
                resolution_success = ?,
                status = ?,

                resolved_at = CASE
                    WHEN ? = 1 THEN ?
                    ELSE NULL
                END,

                first_response_at = COALESCE(
                    first_response_at, ?
                ),

                response_time_seconds =
                    COALESCE(?, response_time_seconds),

                resolution_seconds =
                    CASE
                        WHEN ? = 1 THEN
                            COALESCE(?, resolution_seconds)
                        ELSE resolution_seconds
                    END

            WHERE id = ?
        """, (

            str(resolution),
            int(bool(success)),
            "Resolved" if success else "Escalated",

            int(bool(success)),
            now,

            now,

            response_time_seconds,

            int(bool(success)),
            seconds,

            ticket_id
        ))

    refresh_sla_statuses()


# =========================================================
# UPDATE ESCALATION DETAILS
# =========================================================

def update_escalation_details(
    ticket_id,
    reason,
    customer_requested_human=False
):

    with get_connection() as conn:

        conn.execute("""
            UPDATE tickets

            SET status = 'Escalated',
                escalation_reason = ?,
                customer_requested_human = ?

            WHERE id = ?
        """, (
            reason,
            int(bool(customer_requested_human)),
            ticket_id
        ))

    refresh_sla_statuses()


# =========================================================
# UPDATE ADDITIONAL TICKET METRICS
# =========================================================

def update_ticket_metrics(ticket_id, **metrics):

    allowed = {

        "classification_correct",
        "kb_matched",
        "satisfaction_score",
        "response_time_seconds",
        "attempts",
        "customer_requested_human",
        "resolution_success",
        "ai_resolved",
        "confidence",
        "priority",
        "category"
    }

    values = {
        key: value
        for key, value in metrics.items()
        if key in allowed
    }

    if not values:
        return

    assignments = ", ".join(
        f"{key} = ?"
        for key in values
    )

    with get_connection() as conn:

        conn.execute(
            f"""
            UPDATE tickets
            SET {assignments}
            WHERE id = ?
            """,
            list(values.values()) + [ticket_id]
        )

    refresh_sla_statuses()


# =========================================================
# AUTHENTICATION - CREATE USER
# =========================================================

def create_user(full_name, email, password_hash):

    full_name = str(full_name).strip()
    email = str(email).strip().lower()

    if not full_name or not email or not password_hash:
        raise ValueError("Name, email and password are required.")

    created_at = current_timestamp()

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO users (
                full_name,
                email,
                password_hash,
                role,
                created_at
            )

            VALUES (?, ?, ?, ?, ?)
        """, (
            full_name,
            email,
            password_hash,
            "agent",
            created_at
        ))

        return cursor.lastrowid


# =========================================================
# AUTHENTICATION - GET USER BY EMAIL
# =========================================================

def get_user_by_email(email):

    if not email:
        return None

    with get_connection() as conn:

        row = conn.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (
            str(email).strip().lower(),
        )).fetchone()

    return dict(row) if row else None


# =========================================================
# AUTHENTICATION - GET USER BY ID
# =========================================================

def get_user_by_id(user_id):

    if not user_id:
        return None

    with get_connection() as conn:

        row = conn.execute("""
            SELECT
                id,
                full_name,
                email,
                role,
                created_at

            FROM users
            WHERE id = ?
        """, (
            user_id,
        )).fetchone()

    return dict(row) if row else None


# =========================================================
# AUTHENTICATION - GET ALL USERS
# =========================================================

def get_all_users():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                id,
                full_name,
                email,
                role,
                created_at

            FROM users
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


# =========================================================
# AUTHENTICATION - UPDATE USER ROLE
# =========================================================

def update_user_role(user_id, role):

    allowed_roles = ["agent", "admin"]

    role = str(role).lower().strip()

    if role not in allowed_roles:
        raise ValueError("Invalid user role.")

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET role = ?
            WHERE id = ?
        """, (role, user_id))

        return cursor.rowcount > 0


# =========================================================
# AUTHENTICATION - DELETE USER
# =========================================================

def delete_user(user_id):

    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM users
            WHERE id = ?
        """, (user_id,))

        return cursor.rowcount > 0


# =========================================================
# APPLICATION INITIALIZATION
# =========================================================

if __name__ == "__main__":

    initialize_database()

    print("SupportPilot database initialized successfully.")