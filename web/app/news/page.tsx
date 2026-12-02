import type { Metadata } from "next";
import { NewsExplorer } from "@/components/NewsExplorer";
import { getLatest } from "@/lib/data";
import { formatDate } from "@/lib/format";
import { TOPICS, type Topic } from "@/lib/types";

export const metadata: Metadata = {
  title: "News",
  description: "The latest ranked tech, AI, tiny-AI, space and world stories from 50+ sources.",
};

export default async function NewsPage({ searchParams }: { searchParams: Promise<{ topic?: string }> }) {
  const report = getLatest();
  const { topic } = await searchParams;
  const initialTopic = TOPICS.some((t) => t.id === topic) ? (topic as Topic) : "all";
  return (
    <>
      <h1>
        The <span className="grad">news</span>
      </h1>
      <p className="lead">
        {report ? `Ranked stories from ${formatDate(report.date)}. ` : ""}
        Filter by topic or search across every headline.
      </p>
      {report ? (
        <NewsExplorer items={report.items} initialTopic={initialTopic} />
      ) : (
        <div className="glass empty">No stories yet. Run <code>signal-radar run</code>.</div>
      )}
    </>
  );
}
