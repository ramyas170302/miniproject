
import sqlite3
from pathlib import Path


# ==========================================
# 1. DATABASE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "complaints.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# 3. INITIALIZE DATABASE
# ==========================================

def initialize_database():

    connection = get_connection()

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        statements = [
            statement.strip()
            for statement in schema.split(";")
            if statement.strip()
        ]

        # Create tables first.
        # Indexes are created after database migration.
        index_statements = []

        for statement in statements:

            if statement.lstrip().upper().startswith("CREATE INDEX") or \
               statement.lstrip().upper().startswith("CREATE UNIQUE INDEX"):

                index_statements.append(statement)

            else:
                connection.execute(statement)

        # Check existing complaint table columns
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(complaints)"
            ).fetchall()
        }

        # Add new columns without deleting old complaint records
        migrations = {
            "user_id": """
                ALTER TABLE complaints
                ADD COLUMN user_id INTEGER REFERENCES users(id)
            """,

            "priority": """
                ALTER TABLE complaints
                ADD COLUMN priority TEXT DEFAULT 'Medium'
            """,

            "priority_reason": """
                ALTER TABLE complaints
                ADD COLUMN priority_reason TEXT
            """,

            "updated_at": """
                ALTER TABLE complaints
                ADD COLUMN updated_at TIMESTAMP
            """
        }

        for column, sql in migrations.items():

            if column not in existing_columns:
                connection.execute(sql)

        # Fill updated_at for existing complaints
        connection.execute("""
            UPDATE complaints
            SET updated_at = created_at
            WHERE updated_at IS NULL
        """)

        # Create indexes after all required columns exist
        for statement in index_statements:
            connection.execute(statement)

        connection.commit()

        print("Database initialized successfully!")
        print("Database migration completed successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==========================================
# 4. INSERT SAMPLE DEPARTMENTS
# ==========================================

def insert_departments():

    departments = [
        (
            "Garbage Department",
            "Garbage",
            "garbage@example.com",
            "Garbage collection"
        ),
        (
            "Water Department",
            "Water",
            "water@example.com",
            "Water supply"
        ),
        (
            "Electricity Department",
            "Electricity",
            "electricity@example.com",
            "Electricity issues"
        ),
        (
            "Road Department",
            "Road",
            "roads@example.com",
            "Road maintenance"
        ),
        (
            "Streetlight Department",
            "Streetlight",
            "streetlight@example.com",
            "Streetlight problems"
        ),
        (
            "Drainage Department",
            "Drainage",
            "drainage@example.com",
            "Drainage problems"
        )
    ]

    connection = get_connection()

    try:

        for department in departments:

            existing = connection.execute(
                "SELECT id FROM departments WHERE category = ?",
                (department[1],)
            ).fetchone()

            if not existing:

                connection.execute("""
                    INSERT INTO departments
                    (name, category, email, description)
                    VALUES (?, ?, ?, ?)
                """, department)

        connection.commit()

        print("Department records checked successfully!")

    finally:
        connection.close()


# ==========================================
# 5. GET DEPARTMENT BY CATEGORY
# ==========================================

def get_department_by_category(category):

    connection = get_connection()

    try:

        result = connection.execute("""
            SELECT *
            FROM departments
            WHERE category = ?
        """, (category,)).fetchone()

        return dict(result) if result else None

    finally:
        connection.close()


# ==========================================
# 6. CREATE USER
# ==========================================

def create_user(name, email, password_hash, role="citizen"):

    if role not in ["citizen", "manager"]:
        raise ValueError("Invalid user role.")

    connection = get_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO users
            (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, password_hash, role))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==========================================
# 7. GET USER BY EMAIL
# ==========================================

def get_user_by_email(email):

    connection = get_connection()

    try:

        result = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        return dict(result) if result else None

    finally:
        connection.close()


# ==========================================
# 8. REGISTER A COMPLAINT
# ==========================================

def create_complaint(
    user_id,
    citizen_name,
    citizen_email,
    category,
    description,
    department_id=None,
    priority="Medium",
    priority_reason=None
):

    if priority not in ["High", "Medium", "Low"]:
        raise ValueError("Invalid complaint priority.")

    connection = get_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO complaints (
                user_id,
                citizen_name,
                citizen_email,
                category,
                description,
                department_id,
                priority,
                priority_reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            citizen_name,
            citizen_email,
            category,
            description,
            department_id,
            priority,
            priority_reason
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==========================================
# 9. GET CITIZEN COMPLAINTS
# ==========================================

def get_user_complaints(user_id):

    connection = get_connection()

    try:

        results = connection.execute("""
            SELECT
                complaints.*,
                departments.name AS department_name
            FROM complaints
            LEFT JOIN departments
                ON complaints.department_id = departments.id
            WHERE complaints.user_id = ?
            ORDER BY complaints.created_at DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


# ==========================================
# 10. GET ALL COMPLAINTS FOR MANAGER
# ==========================================

def get_all_complaints():

    connection = get_connection()

    try:

        results = connection.execute("""
            SELECT
                complaints.*,
                departments.name AS department_name
            FROM complaints
            LEFT JOIN departments
                ON complaints.department_id = departments.id

            ORDER BY
                CASE complaints.priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END,
                complaints.created_at DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


# ==========================================
# 11. UPDATE COMPLAINT STATUS AND PRIORITY
# ==========================================

def update_complaint(
    complaint_id,
    status=None,
    priority=None
):

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    allowed_priorities = [
        "High",
        "Medium",
        "Low"
    ]

    if status is not None and status not in allowed_statuses:
        raise ValueError("Invalid complaint status.")

    if priority is not None and priority not in allowed_priorities:
        raise ValueError("Invalid complaint priority.")

    connection = get_connection()

    try:

        updates = []
        values = []

        if status is not None:
            updates.append("status = ?")
            values.append(status)

        if priority is not None:
            updates.append("priority = ?")
            values.append(priority)

        if not updates:
            return False

        updates.append("updated_at = CURRENT_TIMESTAMP")

        values.append(complaint_id)

        sql = f"""
            UPDATE complaints
            SET {", ".join(updates)}
            WHERE id = ?
        """

        cursor = connection.execute(sql, values)

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ==========================================
# 12. RUN DATABASE INITIALIZATION
# ==========================================

if __name__ == "__main__":

    initialize_database()

    insert_departments()
