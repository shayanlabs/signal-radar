import type { MetadataRoute } from "next";
import { SITE_URL, getAllIdeas } from "@/lib/data";

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["", "/ideas", "/news", "/tracking", "/sources", "/about"].map((path) => ({
    url: `${SITE_URL}${path}`,
    changeFrequency: "daily" as const,
  }));
  const ideas = getAllIdeas().map((idea) => ({
    url: `${SITE_URL}/ideas/${idea.slug}`,
    lastModified: new Date(idea.date),
  }));
  return [...pages, ...ideas];
}
