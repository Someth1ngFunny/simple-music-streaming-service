import "./globals.css";

import Nav from "@/components/Nav";
import Player from "@/components/Player";
import Providers from "@/components/Providers";

export const metadata = {
  title: "Music",
  description: "Simple music streaming service",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <Nav />
          <main className="container">{children}</main>
          <Player />
        </Providers>
      </body>
    </html>
  );
}
