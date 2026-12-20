"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import Cover from "@/components/Cover";
import { RequireAuth } from "@/components/Guard";
import TrackList from "@/components/TrackList";
import { usePlayer } from "@/lib/player";
import { useApi } from "@/lib/useApi";

function Album({ id }) {
  const album = useApi(`/albums/${id}`);
  const tracks = useApi(`/tracks?album_id=${id}&limit=100`);
  const player = usePlayer();

  if (album.error) return <p className="error">{album.error.message}</p>;
  if (!album.data) return <p className="muted">Loading…</p>;

  return (
    <>
      <div className="header">
        <Cover url={album.data.image_url} size={120} alt={album.data.name} />
        <div>
          <h1>{album.data.name}</h1>
          <Link href={`/artists/${album.data.artist.id}`}>{album.data.artist.name}</Link>
        </div>
        {tracks.data?.length > 0 && (
          <button className="primary" onClick={() => player.play(tracks.data[0], tracks.data)}>
            ▶ Play album
          </button>
        )}
      </div>
      {tracks.data ? <TrackList tracks={tracks.data} /> : <p className="muted">Loading…</p>}
    </>
  );
}

export default function AlbumView() {
  const { id } = useParams();
  return (
    <RequireAuth>
      <Album id={id} />
    </RequireAuth>
  );
}
