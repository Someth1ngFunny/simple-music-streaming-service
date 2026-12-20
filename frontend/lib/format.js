export function formatDuration(ms) {
  const seconds = Math.round(ms / 1000);
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

export function artistNames(track) {
  return track.artists.map((a) => a.artist.name).join(", ");
}
