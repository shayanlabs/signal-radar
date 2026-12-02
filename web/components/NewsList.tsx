import { TOPICS, type NewsItem } from "@/lib/types";
import { timeAgo } from "@/lib/format";

const EMOJI = Object.fromEntries(TOPICS.map((t) => [t.id, t.emoji]));

export function NewsList({ items }: { items: NewsItem[] }) {
  if (items.length === 0) {
    return <div className="glass empty">Nothing matches. Try clearing a filter.</div>;
  }
  return (
    <ul className="news">
      {items.map((item) => (
        <li key={item.id} className="glass">
          <a className="title" href={item.url} target="_blank" rel="noopener noreferrer">
            {EMOJI[item.topic]} {item.title}
            {item.tags.includes("tiny-ai") && <span className="chip hot" style={{ marginLeft: 8 }}>🔥</span>}
          </a>
          <span className="meta">
            {item.source}
            {item.published ? ` · ${timeAgo(item.published)}` : ""}
          </span>
        </li>
      ))}
    </ul>
  );
}
