import { REPO_URL } from "@/lib/data";
import { NavLinks } from "./NavLinks";

export function Header() {
  return (
    <header className="site-header">
      <div className="wrap">
        <a className="brand" href="/" aria-label="Signal Radar home">
          📡 <span>Signal Radar</span>
        </a>
        <NavLinks />
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="footer">
      <div className="wrap">
        <span>
          📡 Signal Radar · open source, MIT licence · no trackers, no cookies
        </span>
        <span>
          <a href={REPO_URL}>GitHub</a> · <a href="/feed.xml">RSS</a> · <a href="/about">About</a>
        </span>
      </div>
    </footer>
  );
}
