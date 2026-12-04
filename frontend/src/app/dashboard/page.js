"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest, getToken } from "../../lib/api";

export default function DashboardPage() {
  const router = useRouter();
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    apiRequest("/dashboard/stats").then(setStats).catch((e) => setError(e.message));
  }, [router]);

  if (error) return <div className="error">{error}</div>;
  if (!stats) return <p>Loading dashboard analytics...</p>;

  const maxStatus = Math.max(1, ...stats.status_breakdown.map((s) => s.count));
  const maxPriority = Math.max(1, ...stats.priority_breakdown.map((p) => p.count));

  return (
    <div>
      <h1>{stats.role} Dashboard</h1>
      <div className="grid">
        <div className="card"><div>Total Projects</div><div className="stat-value">{stats.total_projects}</div></div>
        <div className="card"><div>Total Tasks</div><div className="stat-value">{stats.total_tasks}</div></div>
        <div className="card"><div>Pending</div><div className="stat-value">{stats.pending_tasks}</div></div>
        <div className="card"><div>In Progress</div><div className="stat-value">{stats.in_progress_tasks}</div></div>
        <div className="card"><div>Completed</div><div className="stat-value">{stats.completed_tasks}</div></div>
        <div className="card"><div>Overdue</div><div className="stat-value" style={{ color: "var(--danger)" }}>{stats.overdue_tasks}</div></div>
        <div className="card"><div>Completion Rate</div><div className="stat-value">{stats.completion_percentage}%</div></div>
      </div>

      <div className="grid">
        <div className="card">
          <h3>Chart 1: Tasks by Status</h3>
          {stats.status_breakdown.map((item) => (
            <div key={item.name} className="bar-row">
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <span>{item.name}</span><span>{item.count}</span>
              </div>
              <div className="bar-track">
                <div className="bar-fill" style={{ width: `${(item.count / maxStatus) * 100}%` }} />
              </div>
            </div>
          ))}
        </div>

        <div className="card">
          <h3>Chart 2: Tasks by Priority</h3>
          {stats.priority_breakdown.map((item) => (
            <div key={item.name} className="bar-row">
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <span>{item.name}</span><span>{item.count}</span>
              </div>
              <div className="bar-track">
                <div className="bar-fill" style={{ width: `${(item.count / maxPriority) * 100}%`, background: "#10b981" }} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
