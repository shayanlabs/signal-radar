import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Difficulty } from "@/components/IdeaCard";
import { TrackButtons } from "@/components/TrackButtons";
import { getAllIdeas, getIdea, getReport } from "@/lib/data";
import { formatDate } from "@/lib/format";

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return getAllIdeas().map((idea) => ({ slug: idea.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const idea = getIdea(slug);
  if (!idea) return { title: "Idea not found" };
  return { title: idea.title, description: idea.pitch, openGraph: { title: idea.title, description: idea.pitch } };
}

export default async function IdeaPage({ params }: Props) {
  const { slug } = await params;
  const idea = getIdea(slug);
  if (!idea) notFound();

  const report = getReport(idea.date);
  const inspiredBy = idea.evidence.map((url) => ({
    url,
    title: report?.items.find((i) => i.url === url)?.title ?? url,
  }));
  const starterPrompt = `Help me build this project step by step. I will write the code myself, so explain each step.\n\nProject: ${idea.title}\n${idea.pitch}\nStack: ${idea.stack.join(", ")}\nFirst step: ${idea.first_step}`;

  return (
    <article>
      <p>
        <Link href="/ideas">← All ideas</Link>
      </p>
      <p className="chips" style={{ marginBottom: 12 }}>
        <span className="chip">📅 {formatDate(idea.date)}</span>
        {idea.tags.includes("tiny-ai") && <span className="chip hot">🔥 tiny-AI</span>}
        {idea.hardware !== "none" && <span className="chip">🧩 {idea.hardware}</span>}
        {idea.generated_by === "template" && <span className="chip">template idea</span>}
      </p>
      <h1>{idea.title}</h1>
      <p className="lead">{idea.pitch}</p>

      <div className="grid" style={{ marginBottom: 24 }}>
        <div className="glass kv">
          <b>Difficulty</b>
          <Difficulty level={idea.difficulty} />
        </div>
        <div className="glass kv">
          <b>Stack</b>
          <span>{idea.stack.join(" · ")}</span>
        </div>
        <div className="glass kv">
          <b>Hardware</b>
          <span>{idea.hardware === "none" ? "Just your computer" : idea.hardware}</span>
        </div>
      </div>

      <div className="glass kv" style={{ marginBottom: 24 }}>
        <b>⏱️ Your first step (under an hour)</b>
        <span>{idea.first_step}</span>
      </div>

      <h2>Track it</h2>
      <TrackButtons slug={idea.slug} />
      <p className="muted small">Saved in this browser only. Nothing is sent anywhere.</p>

      {inspiredBy.length > 0 && (
        <>
          <h2>📰 Why it’s hot: the news behind it</h2>
          <ul className="news">
            {inspiredBy.map((n) => (
              <li key={n.url} className="glass">
                <a className="title" href={n.url} target="_blank" rel="noopener noreferrer">
                  {n.title}
                </a>
              </li>
            ))}
          </ul>
        </>
      )}

      <h2>🤖 Starter prompt</h2>
      <p className="muted small">Paste this into any AI tutor to get started.</p>
      <pre className="glass" style={{ padding: 18, whiteSpace: "pre-wrap", overflowX: "auto" }}>
        {starterPrompt}
      </pre>
    </article>
  );
}
