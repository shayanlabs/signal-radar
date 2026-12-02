"use client";

import { useMemo, useState } from "react";
import { TOPICS, type NewsItem, type Topic } from "@/lib/types";
import { NewsList } from "./NewsList";

export function NewsExplorer({ items, initialTopic = "all" }: { items: NewsItem[]; initialTopic?: Topic | "all" }) {
  const [topic, setTopic] = useState<Topic | "all">(initialTopic);
  const [query, setQuery] = useState("");
  const [hotOnly, setHotOnly] = useState(false);

  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return items.filter((item) => {
      if (topic !== "all" && item.topic !== topic) return false;
      if (hotOnly && !item.tags.includes("tiny-ai")) return false;
      if (!q) return true;
      return `${item.title} ${item.source} ${item.summary}`.toLowerCase().includes(q);
    });
  }, [items, topic, query, hotOnly]);

  return (
    <>
      <div className="glass filters">
        <input
          type="search"
          placeholder="Search headlines and sources…"
          aria-label="Search news"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="chips">
          <button type="button" className="chip" aria-pressed={topic === "all"} onClick={() => setTopic("all")}>
            All topics
          </button>
          {TOPICS.map((t) => (
            <button
              key={t.id}
              type="button"
              className="chip"
              aria-pressed={topic === t.id}
              onClick={() => setTopic(t.id)}
            >
              {t.emoji} {t.label}
            </button>
          ))}
          <button type="button" className="chip" aria-pressed={hotOnly} onClick={() => setHotOnly(!hotOnly)}>
            🔥 tiny-AI only
          </button>
        </div>
      </div>
      <p className="muted small" aria-live="polite">
        {shown.length} of {items.length} stories
      </p>
      <NewsList items={shown} />
    </>
  );
}
