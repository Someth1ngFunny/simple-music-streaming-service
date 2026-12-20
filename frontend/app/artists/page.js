"use client";

import Link from "next/link";
import { useState } from "react";

import Cover from "@/components/Cover";
import { RequireAuth } from "@/components/Guard";
import { withQuery } from "@/lib/api";
import { useApi } from "@/lib/useApi";

function Artists() {
  const [search, setSearch] = useState("");
  const artists = useApi(withQuery("/artists", { q: search, limit: 100 }));

  return (
    <>
      <h1>Artists</h1>
      <input placeholder="Search artists" value={search} onChange={(e) => setSearch(e.target.value)} />
      <h2> </h2>
      {artists.data ? (
        <div className="grid">
          {artists.data.map((artist) => (
            <Link key={artist.id} href={`/artists/${artist.id}`} className="tile">
              <Cover url={artist.image_url} size={150} alt={artist.name} />
              {artist.name}
            </Link>
          ))}
        </div>
      ) : (
        <p className="muted">Loading…</p>
      )}
    </>
  );
}

export default function ArtistsPage() {
  return (
    <RequireAuth>
      <Artists />
    </RequireAuth>
  );
}
