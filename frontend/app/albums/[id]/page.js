import { Suspense } from "react";

import AlbumView from "./AlbumView";

export default function AlbumPage() {
  return (
    <Suspense fallback={<p className="muted">Loading…</p>}>
      <AlbumView />
    </Suspense>
  );
}
