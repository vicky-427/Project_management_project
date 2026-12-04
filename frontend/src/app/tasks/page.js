"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { apiRequest, getStoredUser } from "../../lib/api";

export default function TasksPage() {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [projects, setProjects] = useState([]);
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [form, setForm] = useState({
    title: "", description: "", project_id: "", assigned_to: "", priority: "Medium", start_date: "", due_date: ""
  });
  const [error, setError] = useState("");

  const loadTasks = async () => {
    try {
      const q = new URLSearchParams();
      if (search) q.set("search", search);
      if (status) q.set("status", status);
      if (priority) q.set("priority", priority);
      setTasks(await apiRequest(`/tasks?${q.toString()}`));
    } catch (e) {
      setError(e.message);
    }
  };

  useEffect(() => {
    const u = getStoredUser();
    setUser(u);
    loadTasks();
    apiRequest("/projects").then(setProjects).catch(() => {});
    if (u?.role !== "Developer") {
      apiRequest("/users").then(setUsers).catch(() => {});
    }
  }, [search, status, priority]);

  const createTask = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await apiRequest("/tasks", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          project_id: Number(form.project_id),
          assigned_to: form.assigned_to ? Number(form.assigned_to) : null,
        }),
      });
      setForm({ title: "", description: "", project_id: "", assigned_to: "", priority: "Medium", start_date: "", due_date: "" });
      loadTasks();
    } catch (e) {
      setError(e.message);
    }
  };

  const quickStatus = async (taskId, newStatus) => {
    try {
      await apiRequest(`/tasks/${taskId}`, {
        method: "PATCH",
        body: JSON.stringify({ status: newStatus }),
      });
      loadTasks();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div>
      <h1>Tasks</h1>
      {error && <div className="error">{error}</div>}

      <div className="grid">
        <input placeholder="Search task title..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="Pending">Pending</option>
          <option value="In Progress">In Progress</option>
          <option value="In Review">In Review</option>
          <option value="Completed">Completed</option>
        </select>
        <select value={priority} onChange={(e) => setPriority(e.target.value)}>
          <option value="">All Priorities</option>
          <option value="Low">Low</option>
          <option value="Medium">Medium</option>
          <option value="High">High</option>
          <option value="Critical">Critical</option>
        </select>
      </div>

      {(user?.role === "Admin" || user?.role === "Project Manager") && (
        <div className="card" style={{ marginBottom: "1.5rem" }}>
          <h3>Assign New Task</h3>
          <form onSubmit={createTask}>
            <div className="grid">
              <div><label>Title</label><input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></div>
              <div>
                <label>Project</label>
                <select required value={form.project_id} onChange={(e) => setForm({ ...form, project_id: e.target.value })}>
                  <option value="">-- Select Project --</option>
                  {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                </select>
              </div>
              <div>
                <label>Assign Developer</label>
                <select value={form.assigned_to} onChange={(e) => setForm({ ...form, assigned_to: e.target.value })}>
                  <option value="">-- Unassigned --</option>
                  {users.filter((u) => u.role === "Developer").map((d) => <option key={d.id} value={d.id}>{d.full_name}</option>)}
                </select>
              </div>
              <div>
                <label>Priority</label>
                <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                  <option value="Critical">Critical</option>
                </select>
              </div>
              <div><label>Start Date</label><input type="date" required value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} /></div>
              <div><label>Due Date</label><input type="date" required value={form.due_date} onChange={(e) => setForm({ ...form, due_date: e.target.value })} /></div>
            </div>
            <label>Description</label>
            <textarea rows={2} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
            <button className="btn" type="submit">Create Task</button>
          </form>
        </div>
      )}

      <div className="card">
        {tasks.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>No tasks found.</p>
        ) : (
          <table>
            <thead>
              <tr><th>Title</th><th>Assignee</th><th>Priority</th><th>Due Date</th><th>Status</th><th>Details</th></tr>
            </thead>
            <tbody>
              {tasks.map((t) => (
                <tr key={t.id}>
                  <td><strong>{t.title}</strong></td>
                  <td>{t.assignee?.full_name || "Unassigned"}</td>
                  <td><span className="badge">{t.priority}</span></td>
                  <td>
                    {t.due_date}{" "}
                    {t.is_overdue && <span className="badge badge-overdue">Overdue</span>}
                  </td>
                  <td>
                    <select value={t.status} onChange={(e) => quickStatus(t.id, e.target.value)} style={{ margin: 0 }}>
                      <option value="Pending">Pending</option>
                      <option value="In Progress">In Progress</option>
                      <option value="In Review">In Review</option>
                      <option value="Completed">Completed</option>
                    </select>
                  </td>
                  <td><Link href={`/tasks/${t.id}`} style={{ color: "var(--primary)" }}>Open →</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
