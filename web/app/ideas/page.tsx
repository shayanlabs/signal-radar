import type { Metadata } from "next";
import { IdeasExplorer } from "@/components/IdeasExplorer";
import { getAllIdeas } from "@/lib/data";

export const metadata: Metadata = {
  title: "Ideas",
  description: "Every project idea Signal Radar has generated, with filters for difficulty and hardware.",
};

export default function IdeasPage() {
  const ideas = getAllIdeas();
  return (
    <>
      <h1>
        All <span className="grad">ideas</span>
      </h1>
      <p className="lead">Filter by difficulty, hardware or the 🔥 tiny-AI tag, then pick one and build it.</p>
      {ideas.length === 0 ? (
        <div className="glass empty">No ideas yet. Run <code>signal-radar run</code>.</div>
      ) : (
        <IdeasExplorer ideas={ideas} />
      )}
    </>
  );
}
