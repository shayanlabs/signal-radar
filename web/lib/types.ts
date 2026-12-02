export type Topic = "ai" | "tiny" | "space" | "tech" | "world" | "build";

export const TOPICS: { id: Topic; label: string; emoji: string }[] = [
  { id: "ai", label: "AI & ML", emoji: "🤖" },
  { id: "tiny", label: "Tiny & edge AI", emoji: "🔬" },
  { id: "space", label: "Space", emoji: "🚀" },
  { id: "tech", label: "Tech", emoji: "💻" },
  { id: "world", label: "World", emoji: "🌍" },
  { id: "build", label: "Builders", emoji: "🛠️" },
];

export type NewsItem = {
  id: string;
  title: string;
  url: string;
  source_id: string;
  source: string;
  topic: Topic;
  published: string | null;
  summary: string;
  points: number | null;
  score: number;
  tags: string[];
};

export type Idea = {
  title: string;
  pitch: string;
  difficulty: number;
  stack: string[];
  first_step: string;
  hardware: string;
  tags: string[];
  evidence: string[];
  generated_by: "llm" | "template";
};

export type SourceResult = {
  source_id: string;
  name: string;
  ok: boolean;
  items: number;
  error: string;
  ms: number;
};

export type Report = {
  date: string;
  generated_at: string;
  model: string;
  items: NewsItem[];
  ideas: Idea[];
  sources: SourceResult[];
};

export type SourceInfo = {
  id: string;
  name: string;
  topic: Topic;
  type: string;
  url: string;
  enabled: boolean;
  terms: string;
};

/** An idea with the date it was generated and a stable URL slug. */
export type IdeaEntry = Idea & { date: string; slug: string };

export type TrackStatus = "saved" | "building" | "shipped";
