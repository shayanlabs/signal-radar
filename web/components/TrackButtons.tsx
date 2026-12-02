"use client";

import { useTracking } from "@/lib/tracking";
import type { TrackStatus } from "@/lib/types";

const OPTIONS: { status: TrackStatus; label: string }[] = [
  { status: "saved", label: "⭐ Save" },
  { status: "building", label: "🔨 I'm building it" },
  { status: "shipped", label: "🚀 Shipped" },
];

export function TrackButtons({ slug }: { slug: string }) {
  const { tracking, setStatus } = useTracking();
  const current = tracking[slug];
  return (
    <div className="chips" role="group" aria-label="Track this idea">
      {OPTIONS.map(({ status, label }) => (
        <button
          key={status}
          type="button"
          className="btn ghost"
          aria-pressed={current === status}
          onClick={() => setStatus(slug, current === status ? null : status)}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
