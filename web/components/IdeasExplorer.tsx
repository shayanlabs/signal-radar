"use client";

import { useMemo, useState } from "react";
import type { IdeaEntry } from "@/lib/types";
import { IdeaCard } from "./IdeaCard";

const LEVELS = [
  { id: "all", label: "Any difficulty" },
  { id: "easy", label: "Easy (1–2)" },
  { id: "mid", label: "Medium (3)" },
  { id: "hard", label: "Hard (4–5)" },
];

export function IdeasExplorer({ ideas }: { ideas: IdeaEntry[] }) {
  const [query, setQuery] = useState("");
  const [level, setLevel] = useState("all");
  const [hotOnly, setHotOnly] = useState(false);
  const [hardwareOnly, setHardwareOnly] = useState(false);

  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return ideas.filter((idea) => {
      if (hotOnly && !idea.tags.includes("tiny-ai")) return false;
      if (hardwareOnly && idea.hardware === "none") return false;
      if (level === "easy" && idea.difficulty > 2) return false;
      if (level === "mid" && idea.difficulty !== 3) return false;
      if (level === "hard" && idea.difficulty < 4) return false;
      if (!q) return true;
      return `${idea.title} ${idea.pitch} ${idea.stack.join(" ")}`.toLowerCase().includes(q);
    });
  }, [ideas, query, level, hotOnly, hardwareOnly]);

  return (
    <>
      <div className="glass filters">
        <input
          type="search"
          placeholder="Search ideas, stacks, hardware…"
          aria-label="Search ideas"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="chips">
          {LEVELS.map((l) => (
            <button
              key={l.id}
              type="button"
              className="chip"
              aria-pressed={level === l.id}
              onClick={() => setLevel(l.id)}
            >
              {l.label}
            </button>
          ))}
          <button type="button" className="chip" aria-pressed={hotOnly} onClick={() => setHotOnly(!hotOnly)}>
            🔥 tiny-AI only
          </button>
          <button
            type="button"
            className="chip"
            aria-pressed={hardwareOnly}
            onClick={() => setHardwareOnly(!hardwareOnly)}
          >
            🧩 needs hardware
          </button>
        </div>
      </div>
      <p className="muted small" aria-live="polite">
        {shown.length} of {ideas.length} ideas
      </p>
      {shown.length === 0 ? (
        <div className="glass empty">No ideas match these filters.</div>
      ) : (
        <div className="grid">
          {shown.map((idea) => (
            <IdeaCard key={idea.slug} idea={idea} />
          ))}
        </div>
      )}
    </>
  );
}
