"use client";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return (
    <div className="glass empty" role="alert">
      <h1>Something broke</h1>
      <p>The page hit an unexpected error. Trying again usually helps.</p>
      <button type="button" className="btn" onClick={reset}>
        Try again
      </button>
    </div>
  );
}
