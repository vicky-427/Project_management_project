"use client";
import { useEffect, useState } from "react";
import { apiRequest } from "../../lib/api";

export default function UsersPage() {
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");

  const loadUsers = () => apiRequest("/users").then(setUsers).catch((e) => setError(e.message));

  useEffect(() => {
    loadUsers();
  }, []);

  const changeRole = async (id, role) => {
    try {
      await apiRequest(`/users/${id}/role`, { method: "PATCH", body: JSON.stringify({ role }) });
      loadUsers();
    } catch (e) {
      setError(e.message);
    }
  };

  const removeUser = async (id) => {
    try {
      await apiRequest(`/users/${id}`, { method: "DELETE" });
      loadUsers();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div>
      <h1>User Management (Admin)</h1>
      {error && <div className="error">{error}</div>}
      <div className="card">
        <table>
          <thead>
            <tr><th>Name</th><th>Email</th><th>Role</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{u.full_name}</td>
                <td>{u.email}</td>
                <td>
                  <select value={u.role} onChange={(e) => changeRole(u.id, e.target.value)} style={{ margin: 0 }}>
                    <option value="Admin">Admin</option>
                    <option value="Project Manager">Project Manager</option>
                    <option value="Developer">Developer</option>
                  </select>
                </td>
                <td><button className="btn-danger" onClick={() => removeUser(u.id)}>Delete</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
