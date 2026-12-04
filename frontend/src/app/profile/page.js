"use client";
import { useEffect, useState } from "react";
import { apiRequest } from "../../lib/api";

export default function ProfilePage() {
  const [user, setUser] = useState(null);

  useEffect(() => {
    apiRequest("/auth/me").then(setUser).catch(() => {});
  }, []);

  if (!user) return <p>Loading profile...</p>;

  return (
    <div className="card" style={{ maxWidth: 520 }}>
      <h2>User Profile</h2>
      <p style={{ marginTop: "1rem" }}><strong>Name:</strong> {user.full_name}</p>
      <p style={{ marginTop: "0.5rem" }}><strong>Email:</strong> {user.email}</p>
      <p style={{ marginTop: "0.5rem" }}><strong>Role:</strong> <span className="badge">{user.role}</span></p>
      <p style={{ marginTop: "0.5rem" }}><strong>Joined:</strong> {new Date(user.created_at).toLocaleDateString()}</p>
    </div>
  );
}
