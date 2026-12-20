"use client";

import { useState } from "react";

import { RequireAuth } from "@/components/Guard";
import TrackList from "@/components/TrackList";
import { withQuery } from "@/lib/api";
import { useApi } from "@/lib/useApi";

function Catalog() {
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [genreIds, setGenreIds] = useState([]);
  const [match, setMatch] = useState("any");
  const genres = useApi("/genres");
  const tracks = useApi(
    withQuery("/tracks", { q: query, genre_id: genreIds, genre_match: match, limit: 100 }),
  );

  function toggleGenre(id) {
    setGenreIds((ids) => (ids.includes(id) ? ids.filter((i) => i !== id) : [...ids, id]));
  }

  return (
    <>
      <h1>Tracks</h1>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          setQuery(search);
        }}
      >
        <input
          placeholder="Search tracks"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button>Search</button>
      </form>

      {genres.data?.length > 0 && (
        <div className="row" style={{ margin: "0.75rem 0" }}>
          <div className="chips">
            {genres.data.map((genre) => (
              <label key={genre.id}>
                <input
                  type="checkbox"
                  checked={genreIds.includes(genre.id)}
                  onChange={() => toggleGenre(genre.id)}
                />
                {genre.name}
              </label>
            ))}
          </div>
          {genreIds.length > 1 && (
            <select value={match} onChange={(e) => setMatch(e.target.value)}>
              <option value="any">any of genres</option>
              <option value="all">all genres</option>
            </select>
          )}
        </div>
      )}

      {tracks.error && <p className="error">{tracks.error.message}</p>}
      {tracks.data ? <TrackList tracks={tracks.data} /> : <p className="muted">Loading…</p>}
    </>
  );
}

export default function HomePage() {
  return (
    <RequireAuth>
      <Catalog />
    </RequireAuth>
  );
}
