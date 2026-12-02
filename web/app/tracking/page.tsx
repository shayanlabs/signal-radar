import type { Metadata } from "next";
import { TrackingPanel } from "@/components/TrackingPanel";
import { getAllIdeas } from "@/lib/data";

export const metadata: Metadata = {
  title: "My builds",
  description: "Ideas you saved, started and shipped. Stored only in your browser.",
};

export default function TrackingPage() {
  return (
    <>
      <h1>
        My <span className="grad">builds</span>
      </h1>
      <p className="lead">
        Saved, in progress and shipped ideas. They live in this browser only: no account, no tracking.
      </p>
      <TrackingPanel ideas={getAllIdeas()} />
    </>
  );
}
