"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

import { useAuth } from "@/lib/auth";

export default function Nav() {
  const { user, logout } = useAuth();
  const router = useRouter();

  async function handleLogout() {
    await logout();
    router.push("/login");
  }

  return (
    <header className="nav">
      <Link href="/" className="brand">
        Music
      </Link>
      {user && (
        <nav>
          <Link href="/">Tracks</Link>
          <Link href="/artists">Artists</Link>
          <Link href="/albums">Albums</Link>
          <Link href="/playlists">Playlists</Link>
          {user.role === "admin" && <Link href="/admin">Admin</Link>}
        </nav>
      )}
      <div className="nav-user">
        {user ? (
          <>
            <Link href="/account">{user.username}</Link>
            <button onClick={handleLogout}>Log out</button>
          </>
        ) : (
          <>
            <Link href="/login">Log in</Link>
            <Link href="/register">Register</Link>
          </>
        )}
      </div>
    </header>
  );
}
