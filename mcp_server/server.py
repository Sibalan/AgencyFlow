
import json
import os

import httpx
from mcp.server.fastmcp import FastMCP


# Initialize MCP server
mcp = FastMCP("AgencyFlow")

# Flask application URL
API_BASE_URL = os.getenv(
    "AGENCYFLOW_API_URL",
    "http://127.0.0.1:5000"
)


async def api_request(method, endpoint, payload=None):
    """Communicate with the AgencyFlow Flask API."""

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.request(
            method,
            f"{API_BASE_URL}{endpoint}",
            json=payload
        )

        try:
            data = response.json()
        except ValueError:
            data = {"error": response.text}

        if response.is_error:
            raise ValueError(
                data.get("error", "AgencyFlow API request failed")
            )

        return data


def result(data):
    """Return readable JSON to Claude."""
    return json.dumps(data, indent=2, default=str)


# ==========================================
# TOOL 1: CREATE CLIENT
# ==========================================

@mcp.tool()
async def create_client(
    name: str,
    email: str = "",
    company: str = ""
) -> str:
    """Create a new client in AgencyFlow."""

    if not name.strip():
        raise ValueError("Client name is required.")

    data = await api_request(
        "POST",
        "/api/clients",
        {
            "name": name,
            "email": email,
            "company": company
        }
    )

    return result(data)


# ==========================================
# TOOL 2: LIST CLIENTS
# ==========================================

@mcp.tool()
async def list_clients() -> str:
    """Retrieve all registered AgencyFlow clients."""

    data = await api_request("GET", "/api/clients")

    return result(data)


# ==========================================
# TOOL 3: CREATE PROJECT
# ==========================================

@mcp.tool()
async def create_project(
    client_id: int,
    name: str,
    description: str = "",
    deadline: str = ""
) -> str:
    """Create a project for an existing client."""

    if client_id <= 0:
        raise ValueError("A valid client ID is required.")

    if not name.strip():
        raise ValueError("Project name is required.")

    data = await api_request(
        "POST",
        "/api/projects",
        {
            "client_id": client_id,
            "name": name,
            "description": description,
            "deadline": deadline
        }
    )

    return result(data)


# ==========================================
# TOOL 4: LIST PROJECTS
# ==========================================

@mcp.tool()
async def list_projects() -> str:
    """Retrieve all AgencyFlow projects."""

    data = await api_request("GET", "/api/projects")

    return result(data)


# ==========================================
# TOOL 5: ADD TASK
# ==========================================

@mcp.tool()
async def add_task(
    project_id: int,
    title: str,
    description: str = "",
    priority: str = "Medium",
    due_date: str = ""
) -> str:
    """Create a task inside an existing project."""

    if project_id <= 0:
        raise ValueError("A valid project ID is required.")

    if not title.strip():
        raise ValueError("Task title is required.")

    if priority not in ["Low", "Medium", "High"]:
        raise ValueError("Priority must be Low, Medium or High.")

    data = await api_request(
        "POST",
        "/api/tasks",
        {
            "project_id": project_id,
            "title": title,
            "description": description,
            "priority": priority,
            "due_date": due_date
        }
    )

    return result(data)


# ==========================================
# TOOL 6: UPDATE TASK
# ==========================================

@mcp.tool()
async def update_task(
    task_id: int,
    title: str = None,
    status: str = None,
    priority: str = None,
    due_date: str = None
) -> str:
    """Update a task's title, status, priority or due date."""

    if task_id <= 0:
        raise ValueError("A valid task ID is required.")

    payload = {}

    if title is not None:
        payload["title"] = title

    if status is not None:
        if status not in ["Pending", "In Progress", "Completed"]:
            raise ValueError("Invalid task status.")
        payload["status"] = status

    if priority is not None:
        if priority not in ["Low", "Medium", "High"]:
            raise ValueError("Invalid task priority.")
        payload["priority"] = priority

    if due_date is not None:
        payload["due_date"] = due_date

    if not payload:
        raise ValueError("Provide at least one field to update.")

    data = await api_request(
        "PATCH",
        f"/api/tasks/{task_id}",
        payload
    )

    return result(data)


# ==========================================
# TOOL 7: UPDATE PROJECT
# ==========================================

@mcp.tool()
async def update_project(
    project_id: int,
    status: str
) -> str:
    """Update project status to Active, Completed or On Hold."""

    if project_id <= 0:
        raise ValueError("A valid project ID is required.")

    if status not in ["Active", "Completed", "On Hold"]:
        raise ValueError("Invalid project status.")

    data = await api_request(
        "PATCH",
        f"/api/projects/{project_id}/status",
        {"status": status}
    )

    return result(data)


# ==========================================
# TOOL 8: GET PROJECT DETAILS
# ==========================================

@mcp.tool()
async def get_project_details(
    project_id: int
) -> str:
    """Retrieve a project and all its associated tasks."""

    if project_id <= 0:
        raise ValueError("A valid project ID is required.")

    projects = await api_request("GET", "/api/projects")

    project = next(
        (
            p for p in projects
            if p["id"] == project_id
        ),
        None
    )

    if project is None:
        raise ValueError("Project not found.")

    tasks = await api_request(
        "GET",
        f"/api/tasks?project_id={project_id}"
    )

    return result({
        "project": project,
        "tasks": tasks
    })


# ==========================================
# START MCP SERVER
# ==========================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
