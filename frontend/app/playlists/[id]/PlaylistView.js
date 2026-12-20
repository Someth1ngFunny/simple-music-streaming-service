"use client";

import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

import { RequireAuth } from "@/components/Guard";
import TrackList from "@/components/TrackList";
import { api } from "@/lib/api";
import { usePlayer } from "@/lib/player";
import { useApi } from "@/lib/useApi";

function Playlist({ id }) {
  const playlist = useApi(`/playlists/${id}`);
  const player = usePlayer();
  const router = useRouter();
  const [error, setError] = useState(null);

  if (playlist.error) return <p className="error">{playlist.error.message}</p>;
  if (!playlist.data) return <p className="muted">Loading…</p>;
  const tracks = playlist.data.tracks.map((entry) => entry.track);

  async function run(action) {
    try {
      await action();
      playlist.reload();
    } catch (e) {
      setError(e.message);
    }
  }

  function rename() {
    const name = prompt("New name", playlist.data.name);
    if (name) run(() => api(`/playlists/${id}`, { method: "PATCH", json: { name } }));
  }

  async function remove() {
    if (!confirm(`Delete playlist “${playlist.data.name}”?`)) return;
    await api(`/playlists/${id}`, { method: "DELETE" });
    router.push("/playlists");
  }

  return (
    <>
      <div className="header">
        <h1>{playlist.data.name}</h1>
        {tracks.length > 0 && (
          <button className="primary" onClick={() => player.play(tracks[0], tracks)}>
            ▶ Play
          </button>
        )}
        <button onClick={rename}>Rename</button>
        <button className="danger" onClick={remove}>
          Delete
        </button>
      </div>
      {error && <p className="error">{error}</p>}
      <TrackList
        tracks={tracks}
        onRemove={(track) =>
          run(() => api(`/playlists/${id}/tracks/${track.id}`, { method: "DELETE" }))
        }
      />
    </>
  );
}

export default function PlaylistView() {
  const { id } = useParams();
  return (
    <RequireAuth>
      <Playlist id={id} />
    </RequireAuth>
  );
}
