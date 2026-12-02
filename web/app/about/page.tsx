import type { Metadata } from "next";
import { REPO_URL } from "@/lib/data";

export const metadata: Metadata = {
  title: "About",
  description: "What Signal Radar is, how it works, and how to join in.",
};

export default function AboutPage() {
  return (
    <>
      <h1>
        About <span className="grad">Signal Radar</span>
      </h1>
      <p className="lead">
        Everyone is building something with AI right now. The hard part is knowing what is worth building next.
        Signal Radar watches the news, ignores the noise and hands you five ideas a day.
      </p>

      <h2>How it works</h2>
      <div className="grid">
        <div className="glass card">
          <h3>1. Collect</h3>
          <p className="muted">A Python pipeline reads 50+ feeds and APIs politely, with caching and timeouts.</p>
        </div>
        <div className="glass card">
          <h3>2. Rank</h3>
          <p className="muted">Stories are scored by source quality, freshness, popularity and topic. Tiny-AI wins extra.</p>
        </div>
        <div className="glass card">
          <h3>3. Invent</h3>
          <p className="muted">A language model, local by default, turns the top stories into validated project ideas.</p>
        </div>
        <div className="glass card">
          <h3>4. Publish</h3>
          <p className="muted">The results become static JSON and this site, rebuilt every day.</p>
        </div>
      </div>

      <h2>Privacy</h2>
      <p className="muted">
        No analytics, no cookies, no accounts. Your saved ideas live in your own browser and never leave it.
      </p>

      <h2>Join in</h2>
      <p>
        Signal Radar is open source (MIT). Suggest a source, improve a prompt or ship one of the ideas and add it to the
        public log.
      </p>
      <p>
        <a className="btn" href={REPO_URL} target="_blank" rel="noopener noreferrer">
          View on GitHub →
        </a>
      </p>
    </>
  );
}
