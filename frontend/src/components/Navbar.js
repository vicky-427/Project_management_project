"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { getStoredUser } from "../lib/api";

export default function Navbar() {
  const router = useRouter();
  const [user, setUser] = useState(null);

  useEffect(() => {
    setUser(getStoredUser());
  }, []);

  const logout = () => {
    localStorage.removeItem("appzeon_token");
    localStorage.removeItem("appzeon_user");
    router.push("/login");
  };

  if (!user) return null;

  return (
    <nav className="navbar">
      <div className="nav-brand">APPZEON</div>
      <div className="nav-links">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/projects">Projects</Link>
        <Link href="/tasks">Tasks</Link>
        {user.role === "Admin" && <Link href="/users">Users</Link>}
        <Link href="/profile">Profile ({user.role})</Link>
        <button onClick={logout} className="btn-secondary">Logout</button>
      </div>
    </nav>
  );
}
