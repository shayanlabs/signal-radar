import Link from "next/link";

export default function NotFound() {
  return (
    <div className="glass empty">
      <h1>
        <span className="grad">404</span>
      </h1>
      <p>That page is not on the radar.</p>
      <Link className="btn" href="/">
        Back to today →
      </Link>
    </div>
  );
}
