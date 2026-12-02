import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { IdeaEntry, Report, SourceInfo } from "./types";

const DATA_DIR = join(process.cwd(), "data");

export const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://signal-radar.vercel.app";
export const REPO_URL = "https://github.com/shayanlabs/signal-radar";

function readJson<T>(name: string): T | null {
  const path = join(DATA_DIR, name);
  if (!existsSync(path)) return null;
  try {
    return JSON.parse(readFileSync(path, "utf-8")) as T;
  } catch {
    return null;
  }
}

export function getDates(): string[] {
  return readJson<{ dates: string[] }>("index.json")?.dates ?? [];
}

export function getReport(date: string): Report | null {
  return readJson<Report>(`${date}.json`);
}

export function getLatest(): Report | null {
  return readJson<Report>("latest.json");
}

export function getAllReports(): Report[] {
  return getDates()
    .map(getReport)
    .filter((r): r is Report => r !== null);
}

export function ideaSlug(date: string, index: number): string {
  return `${date}-${index + 1}`;
}

export function getAllIdeas(): IdeaEntry[] {
  return getAllReports().flatMap((report) =>
    report.ideas.map((idea, i) => ({ ...idea, date: report.date, slug: ideaSlug(report.date, i) })),
  );
}

export function getIdea(slug: string): IdeaEntry | null {
  return getAllIdeas().find((i) => i.slug === slug) ?? null;
}

export function getSources(): SourceInfo[] {
  return readJson<{ sources: SourceInfo[] }>("sources.json")?.sources ?? [];
}

export function getShipped(): { title: string; url: string; note?: string }[] {
  return readJson<{ shipped: { title: string; url: string; note?: string }[] }>("shipped.json")?.shipped ?? [];
}
