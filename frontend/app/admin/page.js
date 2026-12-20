"use client";

import { useState } from "react";

import { RequireAuth } from "@/components/Guard";
import { api } from "@/lib/api";
import { formatDuration } from "@/lib/format";
import { useApi } from "@/lib/useApi";

function withoutEmpty(form) {
  const data = new FormData();
  for (const [key, value] of form.entries()) {
    if (value instanceof File ? value.size > 0 : value !== "") data.append(key, value);
  }
  return data;
}

function imageForm(file) {
  const data = new FormData();
  data.append("file", file);
  return data;
}

function Section({ title, onSubmit, children, submit }) {
  const [message, setMessage] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handle(event) {
    event.preventDefault();
    const form = event.currentTarget;
    setBusy(true);
    try {
      setMessage({ ok: true, text: await onSubmit(new FormData(form)) });
      form.reset();
    } catch (e) {
      setMessage({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="form card" onSubmit={handle}>
      <h2>{title}</h2>
      {children}
      {message && <p className={message.ok ? "muted" : "error"}>{message.text}</p>}
      <button className="primary" disabled={busy}>
        {busy ? "Working…" : submit}
      </button>
    </form>
  );
}

function Admin() {
  const artists = useApi("/artists?limit=100");
  const albums = useApi("/albums?limit=100");
  const genres = useApi("/genres");
  const tracks = useApi("/tracks?limit=100");

  function reloadAll() {
    artists.reload();
    albums.reload();
    genres.reload();
    tracks.reload();
  }

  async function uploadTrack(form) {
    const track = await api("/tracks", { method: "POST", form: withoutEmpty(form) });
    reloadAll();
    return `Uploaded “${track.name}” (${formatDuration(track.duration_ms)})`;
  }

  async function createArtist(form) {
    const artist = await api("/artists", { method: "POST", json: { name: form.get("name") } });
    if (form.get("image").size) {
      await api(`/artists/${artist.id}/image`, { method: "PUT", form: imageForm(form.get("image")) });
    }
    reloadAll();
    return `Created artist “${artist.name}”`;
  }

  async function createAlbum(form) {
    const album = await api("/albums", {
      method: "POST",
      json: { name: form.get("name"), artist_id: Number(form.get("artist_id")) },
    });
    if (form.get("image").size) {
      await api(`/albums/${album.id}/image`, { method: "PUT", form: imageForm(form.get("image")) });
    }
    reloadAll();
    return `Created album “${album.name}”`;
  }

  async function createGenre(form) {
    const genre = await api("/genres", { method: "POST", json: { name: form.get("name") } });
    reloadAll();
    return `Created genre “${genre.name}”`;
  }

  async function setImage(form) {
    const [kind, id] = form.get("target").split(":");
    await api(`/${kind}/${id}/image`, { method: "PUT", form: imageForm(form.get("image")) });
    reloadAll();
    return "Image updated";
  }

  async function deleteTrack(track) {
    if (!confirm(`Delete “${track.name}”?`)) return;
    await api(`/tracks/${track.id}`, { method: "DELETE" });
    tracks.reload();
  }

  return (
    <>
      <h1>Admin</h1>

      <Section title="Upload track" onSubmit={uploadTrack} submit="Upload">
        <label>
          Audio file (mp3, flac, ogg, wav)
          <input name="file" type="file" accept="audio/*" required />
        </label>
        <label>
          Name
          <input name="name" required maxLength={200} />
        </label>
        <label>
          Description
          <textarea name="description" rows={2} />
        </label>
        <label>
          Album
          <select name="album_id">
            <option value="">— none —</option>
            {albums.data?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name} ({a.artist.name})
              </option>
            ))}
          </select>
        </label>
        <label>
          Main artists (Ctrl+click for several)
          <select name="main_artist_ids" multiple required size={4}>
            {artists.data?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Featured artists
          <select name="featured_artist_ids" multiple size={4}>
            {artists.data?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </label>
        <div className="chips">
          {genres.data?.map((g) => (
            <label key={g.id}>
              <input type="checkbox" name="genre_ids" value={g.id} />
              {g.name}
            </label>
          ))}
        </div>
      </Section>

      <Section title="New artist" onSubmit={createArtist} submit="Create artist">
        <label>
          Name
          <input name="name" required maxLength={200} />
        </label>
        <label>
          Photo (optional)
          <input name="image" type="file" accept="image/jpeg,image/png,image/webp" />
        </label>
      </Section>

      <Section title="New album" onSubmit={createAlbum} submit="Create album">
        <label>
          Artist
          <select name="artist_id" required>
            {artists.data?.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Name
          <input name="name" required maxLength={200} />
        </label>
        <label>
          Cover (optional)
          <input name="image" type="file" accept="image/jpeg,image/png,image/webp" />
        </label>
      </Section>

      <Section title="New genre" onSubmit={createGenre} submit="Create genre">
        <label>
          Name
          <input name="name" required maxLength={50} />
        </label>
      </Section>

      <Section title="Change image" onSubmit={setImage} submit="Upload image">
        <label>
          For
          <select name="target" required>
            {artists.data?.map((a) => (
              <option key={`a${a.id}`} value={`artists:${a.id}`}>
                Artist: {a.name}
              </option>
            ))}
            {albums.data?.map((a) => (
              <option key={`b${a.id}`} value={`albums:${a.id}`}>
                Album: {a.name}
              </option>
            ))}
            {tracks.data?.map((t) => (
              <option key={`t${t.id}`} value={`tracks:${t.id}`}>
                Track: {t.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Image
          <input name="image" type="file" accept="image/jpeg,image/png,image/webp" required />
        </label>
      </Section>

      <div className="card">
        <h2>Tracks</h2>
        {tracks.data?.map((t) => (
          <div key={t.id} className="row" style={{ marginBottom: "0.4rem" }}>
            <span>
              {t.name} <span className="muted">({t.status})</span>
            </span>
            <button className="danger" onClick={() => deleteTrack(t)}>
              Delete
            </button>
          </div>
        ))}
      </div>
    </>
  );
}

export default function AdminPage() {
  return (
    <RequireAuth admin>
      <Admin />
    </RequireAuth>
  );
}
