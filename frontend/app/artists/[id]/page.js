import { Suspense } from "react";

import ArtistView from "./ArtistView";

export default function ArtistPage() {
  return (
    <Suspense fallback={<p className="muted">Loading…</p>}>
      <ArtistView />
    </Suspense>
  );
}
