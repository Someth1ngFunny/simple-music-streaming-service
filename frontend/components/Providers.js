"use client";

import { AuthProvider } from "@/lib/auth";
import { PlayerProvider } from "@/lib/player";

export default function Providers({ children }) {
  return (
    <AuthProvider>
      <PlayerProvider>{children}</PlayerProvider>
    </AuthProvider>
  );
}
