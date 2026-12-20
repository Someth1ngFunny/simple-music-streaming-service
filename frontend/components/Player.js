"use client";

import { artistNames } from "@/lib/format";
import { usePlayer } from "@/lib/player";

import Cover from "./Cover";

export default function Player() {
  const player = usePlayer();
  if (!player.track && !player.error) return null;

  const { track } = player;
  return (
    <footer className="player">
      {track && (
        <>
          <Cover url={track.image_url ?? track.album?.image_url} size={40} />
          <div className="player-title">
            <strong>{track.name}</strong>
            <span className="muted">{artistNames(track)}</span>
          </div>
          <button onClick={player.previous} disabled={!player.hasPrevious}>
            ◀◀
          </button>
          <audio
            key={player.url}
            src={player.url}
            controls
            autoPlay
            onEnded={() => player.hasNext && player.next()}
          />
          <button onClick={player.next} disabled={!player.hasNext}>
            ▶▶
          </button>
          <button onClick={player.stop}>✕</button>
        </>
      )}
      {player.error && <span className="error">{player.error}</span>}
    </footer>
  );
}
