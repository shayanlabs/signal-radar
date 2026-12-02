import Link from "next/link";
import type { IdeaEntry } from "@/lib/types";

export function Difficulty({ level }: { level: number }) {
  return (
    <span className="dots" role="img" aria-label={`Difficulty ${level} out of 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <span key={n} className={n <= level ? "on" : "off"}>
          ●
        </span>
      ))}
    </span>
  );
}

export function IdeaCard({ idea }: { idea: IdeaEntry }) {
  const hot = idea.tags.includes("tiny-ai");
  return (
    <article className="glass card">
      <div className="chips">
        {hot && <span className="chip hot">🔥 tiny-AI</span>}
        {idea.hardware !== "none" && <span className="chip">🧩 {idea.hardware}</span>}
        {idea.generated_by === "template" && <span className="chip">template</span>}
      </div>
      <h3>
        <Link href={`/ideas/${idea.slug}`}>{idea.title}</Link>
      </h3>
      <p className="muted" style={{ margin: 0 }}>
        {idea.pitch}
      </p>
      <div className="chips">
        {idea.stack.map((s) => (
          <span key={s} className="chip">
            {s}
          </span>
        ))}
      </div>
      <div style={{ marginTop: "auto", display: "flex", justifyContent: "space-between" }}>
        <Difficulty level={idea.difficulty} />
        <Link href={`/ideas/${idea.slug}`} className="small">
          Open →
        </Link>
      </div>
    </article>
  );
}
