import Link from "next/link";
import { IdeaCard } from "@/components/IdeaCard";
import { NewsList } from "@/components/NewsList";
import { getLatest, getShipped, ideaSlug } from "@/lib/data";
import { formatDate } from "@/lib/format";
import { TOPICS } from "@/lib/types";

export default function HomePage() {
  const report = getLatest();

  if (!report) {
    return (
      <>
        <h1>
          <span className="grad">Signal Radar</span>
        </h1>
        <div className="glass empty">
          <h3>No data yet</h3>
          <p>
            Run the pipeline once to fill this page: <code>signal-radar run</code>, then rebuild the site.
          </p>
        </div>
      </>
    );
  }

  const ideas = report.ideas.map((idea, i) => ({
    ...idea,
    date: report.date,
    slug: ideaSlug(report.date, i),
  }));
  const topNews = report.items.slice(0, 12);
  const sourcesOk = report.sources.filter((s) => s.ok).length;
  const shipped = getShipped();

  return (
    <>
      <p className="chips" style={{ marginBottom: 12 }}>
        <span className="chip">📅 {formatDate(report.date)}</span>
        <span className="chip">🤖 {report.model === "none" ? "template ideas" : report.model}</span>
      </p>
      <h1>
        The world’s tech news in.
        <br />
        <span className="grad">Project ideas worth building out.</span>
      </h1>
      <p className="lead">
        Five buildable GitHub ideas every day, each one linked to the news that inspired it. From weekend hacks
        to running a language model on an $8 chip.
      </p>
      <div className="stats">
        <div className="glass stat">
          <b>{ideas.length}</b>
          <span>ideas today</span>
        </div>
        <div className="glass stat">
          <b>{report.items.length}</b>
          <span>stories ranked</span>
        </div>
        <div className="glass stat">
          <b>
            {sourcesOk}/{report.sources.length}
          </b>
          <span>sources answered</span>
        </div>
      </div>

      <h2>💡 Today’s 5 ideas</h2>
      <div className="grid">
        {ideas.map((idea) => (
          <IdeaCard key={idea.slug} idea={idea} />
        ))}
      </div>
      <p style={{ marginTop: 20 }}>
        <Link className="btn ghost" href="/ideas">
          Browse every idea →
        </Link>
      </p>

      <h2>📰 Top stories right now</h2>
      <div className="chips" style={{ marginBottom: 14 }}>
        {TOPICS.map((t) => (
          <Link key={t.id} className="chip" href={`/news?topic=${t.id}`}>
            {t.emoji} {t.label}
          </Link>
        ))}
      </div>
      <NewsList items={topNews} />
      <p style={{ marginTop: 20 }}>
        <Link className="btn ghost" href="/news">
          All stories →
        </Link>
      </p>

      {shipped.length > 0 && (
        <>
          <h2>🚀 Shipped by builders</h2>
          <ul className="news">
            {shipped.map((s) => (
              <li key={s.url} className="glass">
                <a className="title" href={s.url} target="_blank" rel="noopener noreferrer">
                  {s.title}
                </a>
                {s.note && <span className="meta">{s.note}</span>}
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}
