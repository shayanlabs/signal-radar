import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import { Footer, Header } from "@/components/Chrome";
import { SITE_URL } from "@/lib/data";
import "./globals.css";

const description =
  "Tech, AI, tiny-AI and space news from 50+ sources, turned into buildable GitHub project ideas every day.";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "Signal Radar: news in, project ideas out", template: "%s · Signal Radar" },
  description,
  openGraph: {
    title: "Signal Radar",
    description,
    type: "website",
    siteName: "Signal Radar",
  },
  twitter: { card: "summary", title: "Signal Radar", description },
  alternates: { types: { "application/rss+xml": "/feed.xml" } },
};

export const viewport: Viewport = {
  themeColor: "#070b1d",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a className="skip" href="#main">
          Skip to content
        </a>
        <Header />
        <main id="main" className="wrap">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  );
}
