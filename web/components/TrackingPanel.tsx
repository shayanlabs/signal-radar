"use client";

import Link from "next/link";
import { useTracking } from "@/lib/tracking";
import type { IdeaEntry, TrackStatus } from "@/lib/types";
import { IdeaCard } from "./IdeaCard";

const SECTIONS: { status: TrackStatus; title: string; empty: string }[] = [
  { status: "building", title: "🔨 Building", empty: "Nothing in progress. Open an idea and press “I'm building it”." },
  { status: "saved", title: "⭐ Saved", empty: "No saved ideas yet." },
  { status: "shipped", title: "🚀 Shipped", empty: "Nothing shipped yet. The first one is the hardest." },
];

export function TrackingPanel({ ideas }: { ideas: IdeaEntry[] }) {
  const { tracking } = useTracking();
  const bySlug = new Map(ideas.map((i) => [i.slug, i]));
  const hasAny = Object.keys(tracking).length > 0;

  return (
    <>
      {!hasAny && (
        <div className="glass empty">
          You are not tracking anything yet. <Link href="/ideas">Browse the ideas</Link> and pick one.
        </div>
      )}
      {SECTIONS.map(({ status, title, empty }) => {
        const mine = Object.entries(tracking)
          .filter(([, s]) => s === status)
          .map(([slug]) => bySlug.get(slug))
          .filter((i): i is IdeaEntry => Boolean(i));
        return (
          <section key={status} aria-labelledby={`sec-${status}`}>
            <h2 id={`sec-${status}`}>
              {title} <span className="muted small">({mine.length})</span>
            </h2>
            {mine.length === 0 ? (
              <p className="muted">{empty}</p>
            ) : (
              <div className="grid">
                {mine.map((idea) => (
                  <IdeaCard key={idea.slug} idea={idea} />
                ))}
              </div>
            )}
          </section>
        );
      })}
    </>
  );
}
