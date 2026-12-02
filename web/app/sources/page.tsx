import type { Metadata } from "next";
import { getLatest, getSources } from "@/lib/data";
import { TOPICS } from "@/lib/types";

export const metadata: Metadata = {
  title: "Sources",
  description: "Every feed and API Signal Radar reads, by topic, and how each one answered.",
};

export default function SourcesPage() {
  const sources = getSources();
  const health = new Map(getLatest()?.sources.map((s) => [s.source_id, s]) ?? []);

  return (
    <>
      <h1>
        <span className="grad">Sources</span>
      </h1>
      <p className="lead">
        Everything Signal Radar reads, in the open. A source goes live only after it answers a health check.
        Headlines link to the original sites: we never copy their articles.
      </p>
      {sources.length === 0 ? (
        <div className="glass empty">Source list not published yet.</div>
      ) : (
        TOPICS.map((topic) => {
          const rows = sources.filter((s) => s.topic === topic.id);
          if (rows.length === 0) return null;
          return (
            <section key={topic.id}>
              <h2>
                {topic.emoji} {topic.label} <span className="muted small">({rows.length})</span>
              </h2>
              <div className="glass table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Source</th>
                      <th>Type</th>
                      <th>Last run</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((s) => {
                      const h = health.get(s.id);
                      return (
                        <tr key={s.id}>
                          <td>
                            <a href={s.url} target="_blank" rel="noopener noreferrer">
                              {s.name}
                            </a>
                          </td>
                          <td className="muted">{s.type}</td>
                          <td>{h ? (h.ok ? `✅ ${h.items} stories` : "❌ failed") : "—"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          );
        })
      )}
    </>
  );
}
