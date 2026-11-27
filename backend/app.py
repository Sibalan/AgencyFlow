
from flask import Flask, jsonify, request, render_template
from database import initialize_database
import models

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

# Initialize database
initialize_database()


@app.route("/")
def home():
    return render_template("index.html")


# ---------------- CLIENT APIs ----------------

@app.route("/api/clients", methods=["GET", "POST"])
def clients():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()

        if not name:
            return jsonify({"error": "Client name is required"}), 400

        client_id = models.create_client(
            name,
            data.get("email", ""),
            data.get("company", "")
        )

        return jsonify({
            "message": "Client created successfully",
            "id": client_id
        }), 201

    return jsonify(models.get_clients())


# ---------------- PROJECT APIs ----------------

@app.route("/api/projects", methods=["GET", "POST"])
def projects():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()
        client_id = data.get("client_id")

        if not name or not client_id:
            return jsonify({
                "error": "Project name and client_id are required"
            }), 400

        try:
            project_id = models.create_project(
                int(client_id),
                name,
                data.get("description", ""),
                data.get("deadline", "")
            )
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid client_id"}), 400
        except Exception:
            return jsonify({
                "error": "Unable to create project. Check that the client exists."
            }), 400

        return jsonify({
            "message": "Project created successfully",
            "id": project_id
        }), 201

    return jsonify(models.get_projects())


@app.route("/api/projects/<int:project_id>/status", methods=["PATCH"])
def project_status(project_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if status not in ["Active", "Completed", "On Hold"]:
        return jsonify({"error": "Invalid project status"}), 400

    if not models.update_project_status(project_id, status):
        return jsonify({"error": "Project not found"}), 404

    return jsonify({"message": "Project status updated"})


# ---------------- TASK APIs ----------------

@app.route("/api/tasks", methods=["GET", "POST"])
def tasks():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}

        title = data.get("title", "").strip()
        project_id = data.get("project_id")

        if not title or not project_id:
            return jsonify({
                "error": "Task title and project_id are required"
            }), 400

        try:
            task_id = models.create_task(
                int(project_id),
                title,
                data.get("description", ""),
                data.get("priority", "Medium"),
                data.get("due_date", "")
            )
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid project_id"}), 400
        except Exception:
            return jsonify({
                "error": "Unable to create task. Check that the project exists."
            }), 400

        return jsonify({
            "message": "Task created successfully",
            "id": task_id
        }), 201

    project_id = request.args.get("project_id", type=int)
    return jsonify(models.get_tasks(project_id))


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def edit_task(task_id):
    data = request.get_json(silent=True) or {}

    allowed = {"title", "status", "priority", "due_date"}
    if not data or not set(data.keys()).issubset(allowed):
        return jsonify({"error": "Invalid task update"}), 400

    if "status" in data and data["status"] not in [
        "Pending", "In Progress", "Completed"
    ]:
        return jsonify({"error": "Invalid task status"}), 400

    if "priority" in data and data["priority"] not in [
        "Low", "Medium", "High"
    ]:
        return jsonify({"error": "Invalid task priority"}), 400

    updated = models.update_task(
        task_id,
        title=data.get("title"),
        status=data.get("status"),
        priority=data.get("priority"),
        due_date=data.get("due_date")
    )

    if not updated:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({"message": "Task updated successfully"})


# ---------------- DASHBOARD STATS ----------------

@app.route("/api/stats")
def stats():
    clients = len(models.get_clients())
    projects = models.get_projects()
    tasks = models.get_tasks()

    return jsonify({
        "total_clients": clients,
        "total_projects": len(projects),
        "active_projects": sum(
            1 for p in projects if p["status"] == "Active"
        ),
        "total_tasks": len(tasks),
        "completed_tasks": sum(
            1 for t in tasks if t["status"] == "Completed"
        ),
        "pending_tasks": sum(
            1 for t in tasks if t["status"] == "Pending"
        )
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
