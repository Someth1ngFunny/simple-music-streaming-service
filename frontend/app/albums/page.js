"use client";

import Link from "next/link";
import { useState } from "react";

import Cover from "@/components/Cover";
import { RequireAuth } from "@/components/Guard";
import { withQuery } from "@/lib/api";
import { useApi } from "@/lib/useApi";

function Albums() {
  const [search, setSearch] = useState("");
  const albums = useApi(withQuery("/albums", { q: search, limit: 100 }));

  return (
    <>
      <h1>Albums</h1>
      <input placeholder="Search albums" value={search} onChange={(e) => setSearch(e.target.value)} />
      <h2> </h2>
      {albums.data ? (
        <div className="grid">
          {albums.data.map((album) => (
            <Link key={album.id} href={`/albums/${album.id}`} className="tile">
              <Cover url={album.image_url} size={150} alt={album.name} />
              <span>
                {album.name}
                <br />
                <span className="muted">{album.artist.name}</span>
              </span>
            </Link>
          ))}
        </div>
      ) : (
        <p className="muted">Loading…</p>
      )}
    </>
  );
}

export default function AlbumsPage() {
  return (
    <RequireAuth>
      <Albums />
    </RequireAuth>
  );
}
