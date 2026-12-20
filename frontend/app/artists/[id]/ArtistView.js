"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import Cover from "@/components/Cover";
import { RequireAuth } from "@/components/Guard";
import TrackList from "@/components/TrackList";
import { useApi } from "@/lib/useApi";

function Artist({ id }) {
  const artist = useApi(`/artists/${id}`);
  const albums = useApi(`/albums?artist_id=${id}&limit=100`);
  const tracks = useApi(`/tracks?artist_id=${id}&limit=100`);

  if (artist.error) return <p className="error">{artist.error.message}</p>;
  if (!artist.data) return <p className="muted">Loading…</p>;

  return (
    <>
      <div className="header">
        <Cover url={artist.data.image_url} size={120} alt={artist.data.name} />
        <h1>{artist.data.name}</h1>
      </div>

      <h2>Albums</h2>
      {albums.data?.length ? (
        <div className="grid">
          {albums.data.map((album) => (
            <Link key={album.id} href={`/albums/${album.id}`} className="tile">
              <Cover url={album.image_url} size={150} alt={album.name} />
              {album.name}
            </Link>
          ))}
        </div>
      ) : (
        <p className="muted">No albums.</p>
      )}

      <h2>Tracks</h2>
      {tracks.data ? <TrackList tracks={tracks.data} /> : <p className="muted">Loading…</p>}
    </>
  );
}

export default function ArtistView() {
  const { id } = useParams();
  return (
    <RequireAuth>
      <Artist id={id} />
    </RequireAuth>
  );
}
