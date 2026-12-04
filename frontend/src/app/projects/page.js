"use client";
import { useEffect, useState } from "react";
import { apiRequest, getStoredUser } from "../../lib/api";

export default function ProjectsPage() {
  const [user, setUser] = useState(null);
  const [projects, setProjects] = useState([]);
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [form, setForm] = useState({ name: "", description: "", start_date: "", end_date: "", manager_id: "" });
  const [error, setError] = useState("");

  const loadData = async () => {
    try {
      const q = new URLSearchParams();
      if (search) q.set("search", search);
      if (status) q.set("status", status);
      const list = await apiRequest(`/projects?${q.toString()}`);
      setProjects(list);
    } catch (e) {
      setError(e.message);
    }
  };

  useEffect(() => {
    const u = getStoredUser();
    setUser(u);
    loadData();
    if (u?.role === "Admin") {
      apiRequest("/users").then(setUsers).catch(() => {});
    }
  }, [search, status]);

  const createProject = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await apiRequest("/projects", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          manager_id: form.manager_id ? Number(form.manager_id) : null,
        }),
      });
      setForm({ name: "", description: "", start_date: "", end_date: "", manager_id: "" });
      loadData();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div>
      <h1>Projects</h1>
      {error && <div className="error">{error}</div>}

      <div className="grid">
        <input placeholder="Search projects by name..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="Planning">Planning</option>
          <option value="Active">Active</option>
          <option value="On Hold">On Hold</option>
          <option value="Completed">Completed</option>
        </select>
      </div>

      {user?.role === "Admin" && (
        <div className="card" style={{ marginBottom: "1.5rem" }}>
          <h3>Create New Project</h3>
          <form onSubmit={createProject}>
            <div className="grid">
              <div><label>Project Name</label><input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div>
                <label>Project Manager</label>
                <select value={form.manager_id} onChange={(e) => setForm({ ...form, manager_id: e.target.value })}>
                  <option value="">-- Select PM --</option>
                  {users.filter((u) => u.role === "Project Manager").map((pm) => (
                    <option key={pm.id} value={pm.id}>{pm.full_name}</option>
                  ))}
                </select>
              </div>
              <div><label>Start Date</label><input type="date" required value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} /></div>
              <div><label>End Date</label><input type="date" required value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} /></div>
            </div>
            <label>Description</label>
            <textarea rows={2} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
            <button className="btn" type="submit">Create Project</button>
          </form>
        </div>
      )}

      <div className="card">
        {projects.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>No projects found.</p>
        ) : (
          <table>
            <thead>
              <tr><th>Name</th><th>Manager</th><th>Timeline</th><th>Status</th></tr>
            </thead>
            <tbody>
              {projects.map((p) => (
                <tr key={p.id}>
                  <td><strong>{p.name}</strong><div style={{ fontSize: "0.85rem", color: "var(--muted)" }}>{p.description}</div></td>
                  <td>{p.manager?.full_name || "Unassigned"}</td>
                  <td>{p.start_date} → {p.end_date}</td>
                  <td><span className="badge">{p.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
