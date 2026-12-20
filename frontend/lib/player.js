"use client";

import { createContext, useContext, useState } from "react";

import { api } from "./api";

const PlayerContext = createContext(null);

export function PlayerProvider({ children }) {
  const [state, setState] = useState({ queue: [], index: -1, url: null, error: null });

  async function playAt(queue, index) {
    const track = queue[index];
    if (!track) return;
    try {
      const stream = await api(`/tracks/${track.id}/stream`);
      setState({ queue, index, url: stream.url, error: null });
    } catch (error) {
      setState((s) => ({ ...s, error: error.message }));
    }
  }

  const value = {
    track: state.queue[state.index] ?? null,
    url: state.url,
    error: state.error,
    play: (track, queue = [track]) => playAt(queue, queue.findIndex((t) => t.id === track.id)),
    next: () => playAt(state.queue, state.index + 1),
    previous: () => playAt(state.queue, state.index - 1),
    hasNext: state.index + 1 < state.queue.length,
    hasPrevious: state.index > 0,
    stop: () => setState({ queue: [], index: -1, url: null, error: null }),
  };

  return <PlayerContext value={value}>{children}</PlayerContext>;
}

export function usePlayer() {
  return useContext(PlayerContext);
}
