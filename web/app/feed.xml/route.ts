import { SITE_URL, getAllIdeas } from "@/lib/data";

export const dynamic = "force-static";

const escape = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

export function GET() {
  const ideas = getAllIdeas().slice(0, 50);
  const items = ideas
    .map((idea) => {
      const link = `${SITE_URL}/ideas/${idea.slug}`;
      return `<item><title>${escape(idea.title)}</title><link>${link}</link><guid>${link}</guid><pubDate>${new Date(
        idea.date,
      ).toUTCString()}</pubDate><description>${escape(idea.pitch)}</description></item>`;
    })
    .join("");
  const xml = `<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Signal Radar</title><link>${SITE_URL}</link><description>Daily buildable project ideas from tech news.</description>${items}</channel></rss>`;
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8" } });
}
