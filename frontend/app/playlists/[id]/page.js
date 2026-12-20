import { Suspense } from "react";

import PlaylistView from "./PlaylistView";

export default function PlaylistPage() {
  return (
    <Suspense fallback={<p className="muted">Loading…</p>}>
      <PlaylistView />
    </Suspense>
  );
}
