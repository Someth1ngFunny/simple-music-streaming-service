"use client";

import Link from "next/link";
import { useState } from "react";

import { api } from "@/lib/api";
import { formatDuration } from "@/lib/format";
import { usePlayer } from "@/lib/player";
import { useApi } from "@/lib/useApi";

import Cover from "./Cover";

export default function TrackList({ tracks, onRemove, removeLabel = "Remove" }) {
  const player = usePlayer();
  const playlists = useApi("/playlists?limit=100");
  const [message, setMessage] = useState(null);

  async function addToPlaylist(track, playlistId) {
    if (!playlistId) return;
    try {
      await api(`/playlists/${playlistId}/tracks`, { method: "POST", json: { track_id: track.id } });
      setMessage(`Added “${track.name}”`);
    } catch (error) {
      setMessage(error.message);
    }
  }

  if (tracks.length === 0) return <p className="muted">No tracks.</p>;

  return (
    <>
      {message && <p className="muted">{message}</p>}
      <table className="tracks">
        <tbody>
          {tracks.map((track) => (
            <tr key={track.id} className={player.track?.id === track.id ? "playing" : undefined}>
              <td>
                <button onClick={() => player.play(track, tracks)} title="Play">
                  ▶
                </button>
              </td>
              <td>
                <Cover url={track.image_url ?? track.album?.image_url} size={36} />
              </td>
              <td>
                <strong>{track.name}</strong>
                <div className="muted">
                  {track.artists.map((a, i) => (
                    <span key={a.artist.id}>
                      {i > 0 && ", "}
                      <Link href={`/artists/${a.artist.id}`}>{a.artist.name}</Link>
                      {a.role === "featured" && " (feat.)"}
                    </span>
                  ))}
                </div>
              </td>
              <td className="muted">
                {track.album && <Link href={`/albums/${track.album.id}`}>{track.album.name}</Link>}
              </td>
              <td className="muted">{track.genres.map((g) => g.name).join(", ")}</td>
              <td className="muted">{formatDuration(track.duration_ms)}</td>
              <td>
                {onRemove ? (
                  <button onClick={() => onRemove(track)}>{removeLabel}</button>
                ) : (
                  <select value="" onChange={(e) => addToPlaylist(track, e.target.value)}>
                    <option value="">+ Playlist</option>
                    {playlists.data?.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name}
                      </option>
                    ))}
                  </select>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
