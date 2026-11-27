
async function api(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

async function loadDashboard() {
    try {
        const [stats, clients, projects, tasks] = await Promise.all([
            api("/api/stats"),
            api("/api/clients"),
            api("/api/projects"),
            api("/api/tasks")
        ]);

        document.getElementById("totalClients").textContent = stats.total_clients;
        document.getElementById("totalProjects").textContent = stats.total_projects;
        document.getElementById("activeProjects").textContent = stats.active_projects;
        document.getElementById("completedTasks").textContent = stats.completed_tasks;

        renderClients(clients);
        renderProjects(projects);
        renderTasks(tasks, projects);
        populateSelects(clients, projects);

    } catch (error) {
        console.error(error);
        alert(error.message);
    }
}

function renderClients(clients) {
    const list = document.getElementById("clientList");

    list.innerHTML = clients.length
        ? clients.map(c => `
            <div class="client-item">
                <strong>${escapeHTML(c.name)}</strong>
                <small>${escapeHTML(c.company || c.email || "Client")}</small>
            </div>
        `).join("")
        : "<p>No clients yet.</p>";
}

function renderProjects(projects) {
    const list = document.getElementById("projectList");

    list.innerHTML = projects.length
        ? projects.map(p => `
            <div class="project-item">
                <strong>${escapeHTML(p.name)}</strong>
                <small>${escapeHTML(p.client_name)} · ${escapeHTML(p.deadline || "No deadline")}</small>
                <span class="status">${escapeHTML(p.status)}</span>
            </div>
        `).join("")
        : "<p>No projects yet.</p>";
}

function renderTasks(tasks, projects) {
    const list = document.getElementById("taskList");

    list.innerHTML = tasks.length
        ? tasks.map(t => {
            const project = projects.find(p => p.id === t.project_id);

            return `
                <tr>
                    <td>${escapeHTML(t.title)}</td>
                    <td>${escapeHTML(project?.name || "Unknown")}</td>
                    <td>${escapeHTML(t.priority)}</td>
                    <td>
                        <select onchange="updateTaskStatus(${t.id}, this.value)">
                            ${["Pending", "In Progress", "Completed"].map(s =>
                                `<option value="${s}" ${t.status === s ? "selected" : ""}>${s}</option>`
                            ).join("")}
                        </select>
                    </td>
                    <td>
                        <button class="secondary-btn"
                            onclick="updateTaskStatus(${t.id}, 'Completed')">
                            Complete
                        </button>
                    </td>
                </tr>
            `;
        }).join("")
        : "<tr><td colspan='5'>No tasks yet.</td></tr>";
}

function populateSelects(clients, projects) {
    document.getElementById("projectClient").innerHTML =
        clients.map(c => `
            <option value="${c.id}">${escapeHTML(c.name)}</option>
        `).join("");

    document.getElementById("taskProject").innerHTML =
        projects.map(p => `
            <option value="${p.id}">${escapeHTML(p.name)}</option>
        `).join("");
}

function openClientModal() {
    document.getElementById("clientModal").style.display = "flex";
}

function openProjectModal() {
    document.getElementById("projectModal").style.display = "flex";
}

function openTaskModal() {
    document.getElementById("taskModal").style.display = "flex";
}

function closeModals() {
    document.querySelectorAll(".modal").forEach(modal => {
        modal.style.display = "none";
    });
}

async function saveClient() {
    try {
        await api("/api/clients", {
            method: "POST",
            body: JSON.stringify({
                name: document.getElementById("clientName").value,
                email: document.getElementById("clientEmail").value,
                company: document.getElementById("clientCompany").value
            })
        });

        closeModals();
        await loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function saveProject() {
    try {
        await api("/api/projects", {
            method: "POST",
            body: JSON.stringify({
                name: document.getElementById("projectName").value,
                client_id: Number(document.getElementById("projectClient").value),
                description: document.getElementById("projectDescription").value,
                deadline: document.getElementById("projectDeadline").value
            })
        });

        closeModals();
        await loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function saveTask() {
    try {
        await api("/api/tasks", {
            method: "POST",
            body: JSON.stringify({
                project_id: Number(document.getElementById("taskProject").value),
                title: document.getElementById("taskTitle").value,
                due_date: document.getElementById("taskDate").value,
                priority: document.getElementById("taskPriority").value
            })
        });

        closeModals();
        await loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function updateTaskStatus(id, status) {
    try {
        await api(`/api/tasks/${id}`, {
            method: "PATCH",
            body: JSON.stringify({status})
        });

        await loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

loadDashboard();
