"use client";

import Link from "next/link";
import { useState } from "react";

import { RequireAuth } from "@/components/Guard";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";

function Playlists() {
  const playlists = useApi("/playlists?limit=100");
  const [name, setName] = useState("");
  const [error, setError] = useState(null);

  async function create(event) {
    event.preventDefault();
    try {
      await api("/playlists", { method: "POST", json: { name } });
      setName("");
      playlists.reload();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <h1>My playlists</h1>
      <form className="row" onSubmit={create}>
        <input placeholder="New playlist" value={name} onChange={(e) => setName(e.target.value)} required />
        <button className="primary">Create</button>
        {error && <span className="error">{error}</span>}
      </form>
      <h2> </h2>
      {playlists.data ? (
        playlists.data.length ? (
          <ul>
            {playlists.data.map((p) => (
              <li key={p.id}>
                <Link href={`/playlists/${p.id}`}>{p.name}</Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className="muted">No playlists yet.</p>
        )
      ) : (
        <p className="muted">Loading…</p>
      )}
    </>
  );
}

export default function PlaylistsPage() {
  return (
    <RequireAuth>
      <Playlists />
    </RequireAuth>
  );
}
