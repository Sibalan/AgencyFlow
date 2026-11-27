
from database import get_db_connection


# ---------------- CLIENT OPERATIONS ----------------

def create_client(name, email="", company=""):
    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO clients (name, email, company)
           VALUES (?, ?, ?)""",
        (name, email, company)
    )
    client_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return client_id


def get_clients():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM clients ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


# ---------------- PROJECT OPERATIONS ----------------

def create_project(client_id, name, description="", deadline=""):
    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO projects
           (client_id, name, description, deadline)
           VALUES (?, ?, ?, ?)""",
        (client_id, name, description, deadline)
    )
    project_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return project_id


def get_projects():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT projects.*, clients.name AS client_name
        FROM projects
        JOIN clients ON projects.client_id = clients.id
        ORDER BY projects.id DESC
    """).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_project_status(project_id, status):
    conn = get_db_connection()
    cursor = conn.execute(
        "UPDATE projects SET status = ? WHERE id = ?",
        (status, project_id)
    )
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


# ---------------- TASK OPERATIONS ----------------

def create_task(project_id, title, description="",
                priority="Medium", due_date=""):
    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO tasks
           (project_id, title, description, priority, due_date)
           VALUES (?, ?, ?, ?, ?)""",
        (project_id, title, description, priority, due_date)
    )
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id


def get_tasks(project_id=None):
    conn = get_db_connection()

    if project_id is not None:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE project_id = ? ORDER BY id DESC",
            (project_id,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def update_task(task_id, title=None, status=None,
                priority=None, due_date=None):
    conn = get_db_connection()

    existing = conn.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()

    if existing is None:
        conn.close()
        return False

    conn.execute("""
        UPDATE tasks
        SET title = ?, status = ?, priority = ?, due_date = ?
        WHERE id = ?
    """, (
        title if title is not None else existing["title"],
        status if status is not None else existing["status"],
        priority if priority is not None else existing["priority"],
        due_date if due_date is not None else existing["due_date"],
        task_id
    ))

    conn.commit()
    conn.close()
    return True
